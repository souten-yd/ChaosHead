"""v2 enemy fortresses: a painted source -> 144x80 hull and motion strips, the same way the allied hulls are made.

    python3 tools/added/fortress_v2/build.py              # every faction that has v2/<faction>/source.png
    python3 tools/added/fortress_v2/build.py --standin    # pipeline check on stand-in sources (allied atlas cells)

Steps (allied pipeline in tools/build_fortresses.py: big painting -> crop -> NEAREST to 134x66 -> 144x80, ground at y=75):
 1. cut the subject off its flat background (flood fill from the border), crop to the subject, face left
 2. LANCZOS to ~3x the target, then NEAREST to fit 134x66 (keeps the allied hulls' crisp texture)
 3. tone: pull brightness/contrast/saturation towards the allied hulls (assets/fortresses/*/hull.png)
 4. parts from parts.json (track band, turret box, vents, muzzle, core) drive the motion strips:
    idle 4 / move 4 / fire 4 / hit 2 / destroyed 6, each 144x80 PNG strip + RGB565 (0xf81f key)
 5. destruction differs per faction ("collapse" for tracked hulls, "implode" for void-core hulls)
Writes assets/added/enemy-fortresses/v2/<faction>/ and v2/manifest.json (author claude-added).
v1 (assets/added/enemy-fortresses/<faction>/) is never touched.
"""
import argparse, colorsys, hashlib, json, math, random, struct
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[3]
V2 = ROOT / 'assets/added/enemy-fortresses/v2'
PARTS = json.loads(Path(__file__).with_name('parts.json').read_text())
W, H, GROUND = 144, 80, 75
STRIPS = {'idle': 4, 'move': 4, 'fire': 4, 'hit': 2, 'destroyed': 6}


# ---------- 1-3: painting -> hull ----------
def cut_background(img, tol=26):
    """Remove the flat studio backdrop: smooth (low local variance) pixels close to the backdrop colour.
    Regions touching the border, or big enclosed ones (seen through a crane lattice or a ring), go;
    small smooth spots on the armour stay.  The soft floor shadow (smooth, neutral, a bit darker, near
    the bottom) goes when it touches the backdrop."""
    rgb = img.convert('RGB'); w, h = rgb.size; px = list(rgb.getdata())
    g = [(r + gg + b) // 3 for r, gg, b in px]
    # local standard deviation over a 5x5 box with integral images
    S = [0] * ((w + 1) * (h + 1)); Q = [0] * ((w + 1) * (h + 1))
    for y in range(h):
        rs = rq = 0; row = y * w
        for x in range(w):
            v = g[row + x]; rs += v; rq += v * v
            S[(y + 1) * (w + 1) + x + 1] = S[y * (w + 1) + x + 1] + rs; Q[(y + 1) * (w + 1) + x + 1] = Q[y * (w + 1) + x + 1] + rq
    def std(x, y, r=2):
        x0, y0, x1, y1 = max(0, x - r), max(0, y - r), min(w, x + r + 1), min(h, y + r + 1); n = (x1 - x0) * (y1 - y0)
        s_ = S[y1 * (w + 1) + x1] - S[y0 * (w + 1) + x1] - S[y1 * (w + 1) + x0] + S[y0 * (w + 1) + x0]
        q_ = Q[y1 * (w + 1) + x1] - Q[y0 * (w + 1) + x1] - Q[y1 * (w + 1) + x0] + Q[y0 * (w + 1) + x0]
        return max(0, q_ / n - (s_ / n) ** 2) ** .5
    border = [px[i] for i in list(range(0, w, 7)) + list(range((h - 1) * w, h * w, 7))]
    ref = tuple(sorted(c[i] for c in border)[len(border) // 2] for i in range(3)); lum = sum(ref) / 3
    cand = bytearray(w * h)
    for i, c in enumerate(px):
        if max(abs(c[k] - ref[k]) for k in range(3)) <= tol and std(i % w, i // w) < 3.0:
            cand[i] = 1
    bg = bytearray(w * h); seen = bytearray(w * h)
    for start in range(w * h):
        if not cand[start] or seen[start]:
            continue
        comp = []; stack = [start]; seen[start] = 1; edge = False
        while stack:
            i = stack.pop(); comp.append(i); x, y = i % w, i // w
            edge |= x in (0, w - 1) or y in (0, h - 1)
            for j in (i - 1 if x else -1, i + 1 if x < w - 1 else -1, i - w if y else -1, i + w if y < h - 1 else -1):
                if j >= 0 and cand[j] and not seen[j]:
                    seen[j] = 1; stack.append(j)
        if edge or len(comp) >= 300:
            for i in comp:
                bg[i] = 1
    # floor shadow, grown from the backdrop in the bottom quarter
    stack = [i for i in range(int(h * .75) * w, w * h) if bg[i]]
    while stack:
        i = stack.pop(); x, y = i % w, i // w
        for j in (i - 1 if x else -1, i + 1 if x < w - 1 else -1, i - w if y > h * .75 else -1, i + w if y < h - 1 else -1):
            if j >= 0 and not bg[j]:
                c = px[j]
                if max(c) - min(c) <= 14 and lum - 75 <= sum(c) / 3 <= lum + 12 and std(j % w, j // w) < 6:
                    bg[j] = 1; stack.append(j)
    alpha = Image.new('L', (w, h)); alpha.putdata([0 if b else 255 for b in bg])
    alpha = alpha.filter(ImageFilter.MinFilter(3))  # drop the 1-px halo of backdrop colour
    out = rgb.convert('RGBA'); out.putalpha(alpha)
    return out


def largest_island_bbox(rgba):
    small = rgba.getchannel('A').resize((rgba.width // 4, rgba.height // 4))
    box = small.point(lambda v: 255 if v > 128 else 0).getbbox()
    return tuple(v * 4 for v in box) if box else rgba.getbbox()


def ally_stats():
    lum, sat = [], []
    for hull in sorted((ROOT / 'assets/fortresses').glob('*/hull.png')):
        for r, g, b, a in Image.open(hull).convert('RGBA').getdata():
            if a >= 200:
                h_, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255); lum.append(l); sat.append(s)
    m = sum(lum) / len(lum)
    return dict(mean=m, std=(sum((v - m) ** 2 for v in lum) / len(lum)) ** .5, sat=sum(sat) / len(sat))


def tone(hull, target, keep_sat=1.0):
    px = [(r, g, b) for r, g, b, a in hull.getdata() if a >= 200]
    lum = [colorsys.rgb_to_hls(r / 255, g / 255, b / 255)[1] for r, g, b in px]
    sat = [colorsys.rgb_to_hls(r / 255, g / 255, b / 255)[2] for r, g, b in px]
    m = sum(lum) / len(lum); s = (sum((v - m) ** 2 for v in lum) / len(lum)) ** .5
    k = 0.6  # pull 60 % of the way: the faction keeps its own character
    gain = 1 + k * ((target['std'] / max(s, 1e-3)) - 1); shift = k * (target['mean'] - m)
    sat_gain = keep_sat * (1 + k * ((target['sat'] / max(sum(sat) / len(sat), 1e-3)) - 1))
    out = []
    for r, g, b, a in hull.getdata():
        if a < 200:
            out.append((0, 0, 0, 0)); continue
        h_, l, s_ = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        l = min(1, max(0, (l - m) * gain + m + shift)); s_ = min(1, s_ * sat_gain)
        rr, gg, bb = colorsys.hls_to_rgb(h_, l, s_)
        out.append((round(rr * 255), round(gg * 255), round(bb * 255), 255))
    img = Image.new('RGBA', hull.size); img.putdata(out)
    return img


def drop_floor_line(img):
    """After reduction a 1-2 px trace of the floor shadow can survive under the hull: thin, neutral
    grey rows at the very bottom.  Remove bottom rows that are mostly neutral and thin, and any
    island that does not touch the main body."""
    img = img.copy(); px = img.load(); w, h = img.size
    for _ in range(4):
        box = img.getchannel('A').getbbox()
        if not box:
            break
        y = box[3] - 1; row = [px[x, y] for x in range(w) if px[x, y][3]]
        neutral = sum(1 for r, g, b, a in row if max(r, g, b) - min(r, g, b) <= 18)
        if row and neutral / len(row) > .6:
            for x in range(w):
                c = px[x, y]
                if c[3] and max(c[:3]) - min(c[:3]) <= 18:
                    px[x, y] = (0, 0, 0, 0)
        else:
            break
    # keep only islands of real size
    seen = set(); keep = set(); comps = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] and (x, y) not in seen:
                comp = []; st = [(x, y)]; seen.add((x, y))
                while st:
                    u, v = st.pop(); comp.append((u, v))
                    for du in (-1, 0, 1):
                        for dv in (-1, 0, 1):
                            q = (u + du, v + dv)
                            if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and px[q][3]:
                                seen.add(q); st.append(q)
                comps.append(comp)
    big = max((len(c) for c in comps), default=0)
    for c in comps:
        if len(c) < max(6, big * .01):
            for q in c:
                px[q] = (0, 0, 0, 0)
    return img


def painting_to_hull(source, cfg, stats):
    img = Image.open(source)
    rgba = cut_background(img) if img.mode != 'RGBA' or img.getchannel('A').getextrema()[0] == 255 else img.convert('RGBA')
    rgba = rgba.crop(largest_island_bbox(rgba))
    if cfg.get('faces') == 'right':
        rgba = ImageOps.mirror(rgba)
    fit = min(134 / rgba.width, (66 - cfg.get('hover_gap', 0)) / rgba.height)
    mid = rgba.resize((max(1, round(rgba.width * fit * 3)), max(1, round(rgba.height * fit * 3))), Image.LANCZOS)
    small = mid.resize((max(1, round(rgba.width * fit)), max(1, round(rgba.height * fit))), Image.NEAREST)
    small.putalpha(small.getchannel('A').point(lambda v: 255 if v >= 200 else 0))
    small = drop_floor_line(small)
    hull = Image.new('RGBA', (W, H)); hull.alpha_composite(small, ((W - small.width) // 2, GROUND - cfg.get('hover_gap', 0) - small.height))
    return tone(hull, stats, cfg.get('keep_saturation', 1.0))


# ---------- 4: motion ----------
def box(cfg, key, hull):
    """parts.json boxes are fractions of the opaque bounds."""
    x0, y0, x1, y1 = hull.getbbox(); f = cfg[key]
    return (round(x0 + f[0] * (x1 - x0)), round(y0 + f[1] * (y1 - y0)), round(x0 + f[2] * (x1 - x0)), round(y0 + f[3] * (y1 - y0)))


def point(cfg, key, hull):
    x0, y0, x1, y1 = hull.getbbox(); f = cfg[key]
    return (round(x0 + f[0] * (x1 - x0)), round(y0 + f[1] * (y1 - y0)))


def layer(hull, rect):
    piece = Image.new('RGBA', hull.size); piece.paste(hull.crop(rect), rect[:2])
    rest = hull.copy(); ImageDraw.Draw(rest).rectangle([rect[0], rect[1], rect[2] - 1, rect[3] - 1], fill=(0, 0, 0, 0))
    return piece, rest


def shifted(img, dx, dy):
    out = Image.new('RGBA', img.size); out.alpha_composite(img, (dx, dy)) if dx >= 0 and dy >= 0 else out.paste(img, (dx, dy), img)
    return out


def tint(img, color, amount):
    flat = Image.new('RGBA', img.size, color + (255,)); mixed = Image.blend(img, flat, amount); mixed.putalpha(img.getchannel('A'))
    return mixed


def glow(img, pts, color, r, strength):
    over = Image.new('RGBA', img.size); d = ImageDraw.Draw(over)
    for x, y in pts:
        for k in range(r, 0, -1):
            d.ellipse([x - k, y - k, x + k, y + k], fill=color + (int(strength * 255 * (1 - k / (r + 1))),))
    out = img.copy(); out.alpha_composite(over)
    return out


def hot_pixels(hull, hue, min_sat=.35, min_l=.35):
    """Pixels of the accent colour (furnace orange, magenta rings) that pulse with the motion."""
    out = []
    for i, (r, g, b, a) in enumerate(hull.getdata()):
        if a < 200:
            continue
        h_, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if s >= min_sat and l >= min_l and min(abs(h_ * 360 - hue), 360 - abs(h_ * 360 - hue)) < 28:
            out.append((i % W, i // W))
    return out


def pulse(hull, pts, amount):
    img = hull.copy(); px = img.load()
    for x, y in pts:
        r, g, b, a = px[x, y]; px[x, y] = (min(255, int(r + (255 - r) * amount)), min(255, int(g + (255 - g) * amount * .6)), min(255, int(b + (255 - b) * amount * .5)), a)
    return img


def scroll_band(hull, rect, dx):
    band = hull.crop(rect); w = band.width; dx %= w
    rolled = Image.new('RGBA', band.size); rolled.paste(band.crop((w - dx, 0, w, band.height)), (0, 0)); rolled.paste(band.crop((0, 0, w - dx, band.height)), (dx, 0))
    out = hull.copy(); out.paste(rolled, rect[:2])
    return out


def strips(faction, hull, cfg):
    rnd = random.Random(faction)
    hot = hot_pixels(hull, cfg['accent_hue'])
    frames = {k: [] for k in STRIPS}
    for i in range(4):  # idle: accent breathing, hover bob
        f = pulse(hull, hot, .15 + .15 * math.sin(i * math.pi / 2))
        frames['idle'].append(shifted(f, 0, -1 if cfg['mobility'] == 'hover' and i in (1, 2) else 0))
    for i in range(4):  # move: tracks roll (tracked) or the hull rides the anti-gravity field (hover)
        if cfg['mobility'] == 'tracks':
            f = scroll_band(hull, box(cfg, 'track', hull), -2 * i)
            f = shifted(f, 0, -1 if i % 2 else 0)
        elif cfg['mobility'] == 'legs':  # heavy stride: the body dips on each footfall
            f = shifted(hull, 0, [0, 1, 0, 1][i])
        else:
            f = shifted(pulse(hull, hot, .3 + .2 * math.sin(i * math.pi / 2)), 0, [0, -1, -2, -1][i])
        frames['move'].append(f)
    turret = box(cfg, 'turret', hull); muzzle = point(cfg, 'muzzle', hull)
    piece, rest = layer(hull, turret)
    for i, recoil in enumerate([0, 3, 2, 1]):  # fire: turret recoils backwards (to the right), muzzle flash, vents flare
        f = rest.copy(); f.alpha_composite(shifted(piece, recoil, 0))
        f = pulse(f, hot, [.2, .7, .45, .3][i])
        if i in (1, 2):
            f = glow(f, [(muzzle[0] + recoil - (2 if i == 1 else 0), muzzle[1])], tuple(cfg['flash']), 5 if i == 1 else 3, .9)
        frames['fire'].append(f)
    frames['hit'] = [shifted(tint(hull, (255, 255, 255), .55), 1, 0), shifted(tint(hull, (255, 120, 80), .18), -1, 0)]
    frames['destroyed'] = (collapse if cfg['destroy'] == 'collapse' else implode)(hull, cfg, rnd, hot)
    return frames


def smoke(img, rnd, origin, n, rise, color=(60, 58, 56)):
    over = Image.new('RGBA', img.size); d = ImageDraw.Draw(over)
    for k in range(n):
        x = origin[0] + rnd.randint(-6, 6); y = origin[1] - rnd.randint(0, rise); r = rnd.randint(2, 4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=color + (rnd.randint(140, 210),))
    out = img.copy(); out.alpha_composite(over)
    return out


def fireball(img, x, y, r, phase, colors=None):
    """phase 0..1: white core -> orange -> dark red; after that the smoke takes over."""
    if phase >= .75:
        return img
    over = Image.new('RGBA', img.size); d = ImageDraw.Draw(over)
    rings = list(zip([tuple(c) for c in colors], (.35, .6, .85, 1.0))) if colors else [((255, 250, 220), .35), ((255, 190, 90), .6), ((230, 100, 40), .85), ((90, 40, 30), 1.0)]
    for color, k in reversed(rings):
        rr = r * k * (0.6 + 0.6 * phase)
        if phase > .6 and color[0] > 200:
            continue
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=color + (int(255 * (1 - phase * .7)),))
    out = img.copy(); out.alpha_composite(over)
    return out


def collapse(hull, cfg, rnd, hot):
    """Tracked foundry hulls: blasts run along the deck, the superstructure (stacks, crane, cannon) breaks
    into chunks that topple and fall, the deck sags onto the tracks and the wreck burns and smokes."""
    x0, y0, x1, y1 = hull.getbbox(); deck = round(y0 + cfg.get('deck', .45) * (y1 - y0))
    upper = hull.crop((0, 0, W, deck)); base = hull.copy(); ImageDraw.Draw(base).rectangle([0, 0, W, deck - 1], fill=(0, 0, 0, 0))
    cuts = [x0 + (x1 - x0) * k // 3 for k in range(4)]
    chunks = [(upper.crop((cuts[k], 0, cuts[k + 1], deck)), cuts[k]) for k in range(3)]
    spots = [(rnd.randint(x0 + 8, x1 - 8), deck + rnd.randint(-6, 2)) for _ in range(6)]
    out = []
    for i in range(6):
        f = tint(base, (25, 18, 14), min(.6, .1 * i))
        if i >= 3:
            sag = min(3, i - 2); f = shifted(f, 0, sag)
        for k, (chunk, cx_) in enumerate(chunks):
            fall = [0, 0, 2, 6, 12, 18][i] * (1 + k % 2 * .5); ang = [0, 0, 6, 14, 24, 30][i] * (1 if k % 2 else -1)
            piece = tint(chunk, (25, 18, 14), min(.6, .12 * i)).rotate(ang, center=(chunk.width / 2, deck), resample=Image.NEAREST, expand=False)
            if i < 5:
                f.alpha_composite(piece, (cx_ + (k - 1) * [0, 0, 1, 3, 5, 7][i], int(min(fall, 12))))
        for n, (sx, sy) in enumerate(spots):
            start = n * .6
            if i >= start:
                ph = min(1, (i - start) / 3)
                f = fireball(f, sx, sy, [5, 8, 9, 8, 7, 6][i], ph, cfg.get('fire_colors'))
        if i >= 2:
            f = smoke(f, rnd, (spots[0][0], deck - 4), 4 + 3 * i, 6 + 6 * i)
            f = smoke(f, rnd, (spots[3][0], deck - 2), 3 + 2 * i, 4 + 5 * i)
        out.append(f)
    return out


def implode(hull, cfg, rnd, hot):
    """Void-core hulls: the core flares, the crescent armour splits away from it, the core collapses
    to a point and the dead hull drops out of its anti-gravity field."""
    cx, cy = point(cfg, 'core', hull)
    left = hull.crop((0, 0, cx, H)); right = hull.crop((cx, 0, W, H))
    out = []
    for i in range(6):
        f = Image.new('RGBA', (W, H)); gap = [0, 1, 4, 7, 9, 10][i]; fall = [0, 0, 1, 3, 6, 9][i]
        lp = left.rotate([0, 0, 3, 6, 10, 14][i], center=(cx, cy), resample=Image.NEAREST)
        rp = right.rotate(-[0, 0, 3, 6, 10, 14][i], center=(0, cy), resample=Image.NEAREST)
        f.alpha_composite(lp, (-gap, 0)); f.alpha_composite(rp, (cx + gap, 0))
        f = shifted(f, 0, min(fall, GROUND - f.getbbox()[3]) if f.getbbox() else 0)
        f = tint(f, (30, 20, 36), min(.5, .1 * i))
        if i < 4:
            f = glow(f, [(cx, cy)], tuple(cfg.get('ring_color', [255, 120, 220])), [5, 8, 6, 3][i], [.8, 1, .9, .7][i])
        over = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(over)
        if i in (1, 2, 3):  # the magenta ring bursts outwards
            r = [0, 10, 18, 26][i]; d.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2], outline=tuple(cfg.get('ring_color', [255, 110, 210])) + ([0, 230, 160, 90][i],), width=1)
        if i >= 3:  # what is left of the core: a black point
            d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(5, 0, 10, 255))
        for k in range(10 if 1 <= i <= 4 else 0):
            a = rnd.random() * math.tau; r = 4 + i * 5 + rnd.random() * 6
            d.point((cx + math.cos(a) * r, cy + math.sin(a) * r * .6), fill=tuple(cfg.get('ring_color', [255, 160, 230])) + (220,))
        f.alpha_composite(over); out.append(f)
    return out


# ---------- output ----------
def rgb565(img):
    raw = bytearray()
    for r, g, b, a in img.getdata():
        v = ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3) if a >= 128 else 0xf81f
        if a >= 128 and v == 0xf81f:
            v = 0xf81e
        raw.extend(struct.pack('<H', v))
    return bytes(raw)


def write(faction, hull, frames, cfg, source):
    folder = V2 / faction; folder.mkdir(parents=True, exist_ok=True)
    hull.save(folder / 'hull.png'); (folder / 'hull.rgb').write_bytes(rgb565(hull))
    entry = dict(key=faction, name=cfg['name'], author='claude-added', version=2, mobility=cfg['mobility'], destroy=cfg['destroy'],
                 source=str(source.relative_to(ROOT)), method=cfg.get('method', 'FLUX.2 klein 4B painted on this machine (diffusers, ROCm bf16; weights already local, Apache-2.0; tools/added/fortress_v2/paint_local.py), cut out and reduced like tools/build_fortresses.py'),
                 width=W, height=H, ground=GROUND, hull='v2/%s/hull.png' % faction, hull_sha256=hashlib.sha256(rgb565(hull)).hexdigest(),
                 muzzle=list(point(cfg, 'muzzle', hull)), turret=list(box(cfg, 'turret', hull)), strips={})
    for name, imgs in frames.items():
        sheet = Image.new('RGBA', (W * len(imgs), H))
        for k, img in enumerate(imgs):
            sheet.alpha_composite(img, (k * W, 0))
        sheet.save(folder / f'{name}.png'); raw = b''.join(rgb565(i) for i in imgs); (folder / f'{name}.rgb').write_bytes(raw)
        entry['strips'][name] = dict(frames=len(imgs), png=f'v2/{faction}/{name}.png', rgb=f'v2/{faction}/{name}.rgb', sha256=hashlib.sha256(raw).hexdigest())
    return entry


def main():
    p = argparse.ArgumentParser(); p.add_argument('--standin', action='store_true', help='use allied atlas cells as stand-in paintings'); a = p.parse_args()
    stats = ally_stats(); entries = []
    for faction, cfg in PARTS['factions'].items():
        source = V2 / faction / 'source.png'
        if a.standin:
            source = V2 / faction / 'standin.png'; standin(cfg['standin'], source)
        if not source.exists():
            print('skip', faction, '(no source.png yet)'); continue
        hull = painting_to_hull(source, dict(cfg, faces='right') if a.standin else cfg, stats)
        entries.append(write(faction, hull, strips(faction, hull, cfg), dict(cfg, method='STAND-IN: allied atlas cell %s, pipeline check only (not v2 art)' % cfg['standin']) if a.standin else cfg, source))
        print('built', faction)
    (V2 / 'manifest.json').write_text(json.dumps(dict(version=2, author='claude-added', note='v2: painted sources (local Media Forge), reduced like the allied hulls. v1 stays in ../<faction>/.', fortresses=entries), ensure_ascii=False, indent=2) + '\n')


def standin(key, path):
    """Pipeline check only: an allied atlas cell (big, before reduction), on grey, as if it were a painting."""
    atlas = Image.open(ROOT / 'assets/fortresses/atlas.png').convert('RGBA')
    keys = [e['key'] for e in json.loads((ROOT / 'assets/fortresses/catalog.json').read_text())]
    i = keys.index(key); col, row = i % 5, i // 5
    cell = atlas.crop((col * atlas.width // 5, row * atlas.height // 2, (col + 1) * atlas.width // 5, (row + 1) * atlas.height // 2))
    canvas = Image.new('RGBA', cell.size, (128, 128, 128, 255)); canvas.alpha_composite(cell)
    path.parent.mkdir(parents=True, exist_ok=True); canvas.convert('RGB').save(path)


if __name__ == '__main__':
    main()
