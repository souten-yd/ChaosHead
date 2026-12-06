#!/usr/bin/env python3
"""刷新案の見本をすべて作り直す: python3 design/redesign/tools/build.py

出力は design/redesign/ の下だけ。既存の assets/・runtime/ は読むだけで書き換えない。
"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from px import FRAMES, to_rgb565, W, H
from factions import FACTIONS, BY_KEY
import kit, alt

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BG = (28, 40, 56, 255)


def strip(frames):
    im = Image.new('RGBA', (W * len(frames), H), (0, 0, 0, 0))
    for i, f in enumerate(frames): im.alpha_composite(f, (i * W, 0))
    return im


def now_frames(key):
    u = alt.CATALOG[key]
    out = []
    for f in (0, 2, 4, 6):
        im = alt.source_frame(key, f)
        out.append(im.transpose(Image.FLIP_LEFT_RIGHT) if u['side'] == 'enemy' else im)
    return out


def c_frames(unit):
    f = BY_KEY[unit[1]]
    return [kit.draw(unit, i).render(f['pal'], flip=f['side'] == 'enemy') for i in range(4)]


def sheet(rows, scale=4, cols=8, frames=(0, 3)):
    """一覧: 1 体につき frames のコマを縦に並べる。"""
    n = len(rows); r = (n + cols - 1) // cols
    im = Image.new('RGBA', (cols * W, r * H * len(frames)), BG)
    for i, fr in enumerate(rows):
        for j, k in enumerate(frames):
            im.alpha_composite(fr[k], ((i % cols) * W, ((i // cols) * len(frames) + j) * H))
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def silhouette(rows, cols=11):
    n = len(rows); r = (n + cols - 1) // cols
    im = Image.new('RGBA', (cols * W, r * H), (232, 236, 240, 255))
    for i, fr in enumerate(rows):
        a = fr[0].split()[3].point(lambda v: 255 if v >= 110 else 0)
        im.paste((20, 24, 32, 255), ((i % cols) * W, (i // cols) * H), a)
    return im.resize((im.width * 2, im.height * 2), Image.NEAREST)


def rle_bytes(im):
    """ゲームの .chr と同じ数え方（1 連 = 4 バイト）で、絵のある範囲の 1 コマを見積もる。"""
    box = im.split()[3].point(lambda v: 255 if v >= 128 else 0).getbbox()
    if not box: return 0, 0, 0
    raw = to_rgb565(im.crop(box)); runs = 0; prev = None
    for i in range(0, len(raw), 2):
        v = raw[i:i + 2]
        if v != prev: runs += 1; prev = v
    px = sum(1 for p in im.getdata() if p[3] >= 128)
    cols = len({p[:3] for p in im.getdata() if p[3] >= 128})
    return runs * 4, px, cols


def stats(rows):
    b = [rle_bytes(fr[0]) for fr in rows]
    n = len(b)
    return dict(units=n, rle_bytes_per_frame=round(sum(x[0] for x in b) / n), opaque_px=round(sum(x[1] for x in b) / n),
                colors=round(sum(x[2] for x in b) / n), colors_max=max(x[2] for x in b))


# ---------- 320x240 の戦闘画面の見本（ChaosHead/Renderer.h と同じ配置） ----------
def c565(v):
    return ((v >> 11) * 255 // 31, ((v >> 5) & 63) * 255 // 63, (v & 31) * 255 // 31, 255)


def battle(placed, title):
    """placed: [(x, RGBA 48x48, 右端の機体か)]。x は機体の中心。地面 y=155、機体の上端は 110。"""
    im = Image.new('RGBA', (320, 240), (6, 12, 20, 255)); d = ImageDraw.Draw(im)
    d.rectangle((0, 25, 319, 156), fill=(15, 29, 46, 255))
    for i, x in enumerate(range(-30, 650, 65)):
        x -= 40
        d.rectangle((x, 25 + 20 + i % 3 * 12, x + 48, 156), fill=(24, 43, 61, 255))
        d.rectangle((x + 9, 25 + 53, x + 13, 25 + 90), fill=(35, 60, 76, 255))
    d.rectangle((0, 155, 319, 164), fill=c565(0x2104)); d.line((0, 155, 319, 155), fill=c565(0x4b8e))
    hull = Image.open(os.path.join(alt.ROOT, 'assets', 'fortresses', 'bastion', 'hull.png')).convert('RGBA')
    im.alpha_composite(hull, (-78, 154 - 74))
    for x, sp in sorted(placed, key=lambda p: p[0]):
        im.alpha_composite(sp, (x - 24, 110))
    d = ImageDraw.Draw(im)
    # HUD（配置の目安。文字は実機と同じではない）
    d.rectangle((0, 0, 319, 24), fill=(8, 16, 26, 255))
    d.rectangle((6, 9, 126, 13), fill=(20, 36, 48, 255)); d.rectangle((6, 9, 112, 13), fill=(46, 196, 214, 255))
    d.rectangle((194, 9, 314, 13), fill=(40, 22, 26, 255)); d.rectangle((228, 9, 314, 13), fill=(214, 70, 60, 255))
    d.text((146, 6), 'E 180', fill=(210, 220, 228, 255))
    d.rectangle((0, 165, 319, 239), fill=(8, 16, 26, 255))
    for i in range(5):
        x = 6 + i * 63
        d.rectangle((x, 172, x + 56, 232), outline=(40, 70, 90, 255), fill=(12, 24, 36, 255))
        d.text((x + 4, 220), f'E {40 + i * 9}', fill=(150, 170, 186, 255))
    d.text((4, 27), title, fill=(120, 140, 160, 255))
    return im


def export_cores3():
    """実機の「刷新トライ」画面用: ゲームの元絵と同じ形式（48x48・8 コマ・RGB565 LE・透過 0xf81f・36864 バイト）。"""
    import hashlib
    from px import FRAMES8, FRAME8_NAMES
    fam = lambda k: alt.FAMILY_NAME[alt.CATALOG[k]['family']]
    tier = lambda k: ('量産', '精鋭', '指揮官')[alt.tier_of(alt.CATALOG[k]['variant'])]
    plans = [
        ('c', '案 C 部品帳（推奨）', [(u[0], u[4], u[1], u[2], u[3], None, [kit.draw(u, t).render(BY_KEY[u[1]]['pal'], flip=BY_KEY[u[1]]['side'] == 'enemy') for t in FRAMES8]) for u in kit.UNITS]),
        ('a', '案 A 塗り替え', [(k, alt.CATALOG[k]['name'], alt.CATALOG[k]['faction'], fam(k), tier(k), k, [alt.render(k, 'A', t) for t in FRAMES8]) for k in alt.SAMPLES]),
        ('b', '案 B 改修キット', [(k, alt.CATALOG[k]['name'], alt.CATALOG[k]['faction'], fam(k), tier(k), k, [alt.render(k, 'B', t) for t in FRAMES8]) for k in alt.SAMPLES]),
        ('x', '拡張の仕上げ直し', [(k, alt.CATALOG[k]['name'], alt.CATALOG[k]['faction'], alt.CATALOG[k]['locomotion'], '', k, [alt.snap(k, f) for f in range(8)]) for k in alt.EXP_SAMPLES]),
        ('now', '今の機体（比較用の写し）', [(k, alt.CATALOG[k]['name'], alt.CATALOG[k]['faction'], fam(k), tier(k), k, None) for k in alt.SAMPLES]),
    ]
    items = []
    for plan, title, units in plans:
        os.makedirs(os.path.join(OUT, 'cores3', plan), exist_ok=True)
        for n, (uid, name, faction, cls, tr, src, frames) in enumerate(units):
            if frames is None:   # 今の絵はゲームと同じ変換（アルファ 128 未満を透過）でそのまま写す
                u = alt.CATALOG[uid]; sheet = Image.open(os.path.normpath(os.path.join(alt.ROOT, 'runtime', u['sheet']))).convert('RGBA')
                frames = [sheet.crop((48 * i, 0, 48 * i + 48, 48)) for i in range(8)]
                names = ['元の 8 コマ（全体の移動と上下）'] * 8
            elif plan == 'x':
                names = ['元の 8 コマを仕上げ直し'] * 8
            else:
                names = FRAME8_NAMES
            raw = b''.join(to_rgb565(f) for f in frames)
            assert len(raw) == 36864
            rel = f'cores3/{plan}/{n:02d}.rgb'
            open(os.path.join(OUT, rel), 'wb').write(raw)
            f = BY_KEY[faction]
            items.append(dict(plan=plan, planName=title, index=n, file=rel, id=uid, name=name, faction=faction, factionId=f['id'], factionName=f['name'],
                              side=f['side'], cls=cls, tier=tr, source=src, frames=names, sha256=hashlib.sha256(raw).hexdigest()))
    man = dict(version=1, format=dict(width=48, height=48, frames=8, pixel='RGB565 little endian', transparent='0xf81f', bytes=36864,
                                      clips=dict(idle=[0, 4], attack=[4, 4]), facing='味方は右向き・敵は左向き（今の絵と同じ）'),
               plans=[dict(key=p, name=t, count=len(u)) for p, t, u in plans], units=items)
    json.dump(man, open(os.path.join(OUT, 'cores3', 'manifest.json'), 'w'), ensure_ascii=False, indent=1)


def main():
    for d in ('now', 'a', 'b', 'c'):
        os.makedirs(os.path.join(OUT, 'sprites', d), exist_ok=True)
    data = dict(plans={}, factions=[dict(id=f['id'], key=f['key'], name=f['name'], side=f['side'], shape=f['shape'], mark=f['mark'], glow=f['glow'],
                                         colors={k: v for k, v in f['pal'].base.items()}) for f in FACTIONS])
    now = {k: now_frames(k) for k in alt.SAMPLES}
    pa = {k: [alt.render(k, 'A', i) for i in range(4)] for k in alt.SAMPLES}
    pb = {k: [alt.render(k, 'B', i) for i in range(4)] for k in alt.SAMPLES}
    pc = {u[0]: c_frames(u) for u in kit.UNITS}
    xnow = {k: now_frames(k) for k in alt.EXP_SAMPLES}
    xs = {k: [alt.snap(k, f) for f in (0, 2, 4, 6)] for k in alt.EXP_SAMPLES}
    os.makedirs(os.path.join(OUT, 'sprites', 'x'), exist_ok=True)
    for k in alt.EXP_SAMPLES:
        strip(xnow[k]).save(os.path.join(OUT, 'sprites', 'now', k + '.png')); strip(xs[k]).save(os.path.join(OUT, 'sprites', 'x', k + '.png'))
    both = Image.new('RGBA', (len(alt.EXP_SAMPLES) * W, 2 * H), BG)
    for i, k in enumerate(alt.EXP_SAMPLES):
        both.alpha_composite(xnow[k][0], (i * W, 0)); both.alpha_composite(xs[k][0], (i * W, H))
    both.resize((both.width * 3, both.height * 3), Image.NEAREST).save(os.path.join(OUT, 'sheet-x.png'))
    data['plans']['x_now'] = stats(list(xnow.values())); data['plans']['x'] = stats(list(xs.values()))
    data['exp_samples'] = [dict(id=k, name=alt.CATALOG[k]['name']) for k in alt.EXP_SAMPLES]
    for name, rows in (('now', now), ('a', pa), ('b', pb), ('c', pc)):
        for k, fr in rows.items(): strip(fr).save(os.path.join(OUT, 'sprites', name, k + '.png'))
        sheet(list(rows.values())).save(os.path.join(OUT, f'sheet-{name}.png'))
        data['plans'][name] = stats(list(rows.values()))
    # 今の 200 体すべて（人類）と拡張 300 体の統計・シルエット
    allnow = [u['key'] for u in alt.CATALOG.values()]
    data['plans']['now_all500'] = stats([[alt.source_frame(k, 0)] for k in allnow])
    silhouette([[alt.source_frame(f'ally-{i:02d}', 0)] for i in range(20, 30)] + [[alt.source_frame(f'ally-{i:02d}', 0)] for i in range(70, 80)], cols=10).save(os.path.join(OUT, 'silhouette-now.png'))
    silhouette([pc[u[0]] for u in kit.UNITS], cols=11).save(os.path.join(OUT, 'silhouette-c.png'))
    # 案 C の見本を RGB565 にして、透過色と重ならないこと・往復で色が変わらないことを確かめる
    for k, fr in pc.items():
        for f in fr:
            raw = to_rgb565(f)
            for i, (r, g, b, a) in enumerate(f.getdata()):
                v = raw[2 * i] | raw[2 * i + 1] << 8
                assert (v == 0xf81f) == (a < 128), k
                if a >= 128: assert ((v >> 11) * 255 // 31, ((v >> 5) & 63) * 255 // 63, (v & 31) * 255 // 31) == (r, g, b), k
    data['rgb565_ok'] = True
    # 戦闘画面
    human_scene = [(46, 'ally-44', 0), (72, 'ally-79', 0), (96, 'ally-12', 1), (116, 'ally-25', 0), (134, 'ally-20', 3), (152, 'ally-29', 0), (172, 'ally-00', 1),
                   (200, 'enemy-20', 3), (220, 'enemy-14', 0), (240, 'enemy-25', 1), (260, 'enemy-29', 0), (282, 'enemy-44', 3), (304, 'enemy-79', 0)]
    c_scene = [(46, 'c-ua-tank', 0), (72, 'c-ua-siege', 0), (98, 'c-ua-t1', 1), (116, 'c-ua-t0', 0), (134, 'c-ua-t0', 3), (152, 'c-ua-t2', 0), (172, 'c-ua-scout', 1), (126, 'c-ua-air', 0),
               (200, 'c-ue-t0', 3), (218, 'c-ue-t0', 0), (238, 'c-ue-t1', 1), (258, 'c-ue-t2', 0), (280, 'c-ue-spider', 3), (304, 'c-ue-brute', 0)]
    mix_scene = [(62, 'c-vd', 0), (90, 'c-pr', 1), (116, 'c-or', 3), (140, 'c-hy', 0), (162, 'c-ua-t0', 3),
                 (192, 'c-wl', 3), (214, 'c-sw', 0), (236, 'c-cr', 1), (258, 'c-ab', 0), (282, 'c-ir', 3), (306, 'c-nu', 0)]
    shots = {'now': battle([(x, now[k][f]) for x, k, f in human_scene], 'NOW'),
             'a': battle([(x, pa[k][f]) for x, k, f in human_scene], 'PLAN A'),
             'b': battle([(x, pb[k][f]) for x, k, f in human_scene], 'PLAN B'),
             'c': battle([(x, pc[k][f]) for x, k, f in c_scene], 'PLAN C'),
             'c-mix': battle([(x, pc[k][f]) for x, k, f in mix_scene], 'PLAN C / 12 FACTIONS')}
    for k, im in shots.items(): im.convert('RGB').save(os.path.join(OUT, f'battle-{k}.png'))
    data['samples'] = dict(now=alt.SAMPLES, c=[dict(id=u[0], faction=u[1], cls=u[2], tier=u[3], name=u[4]) for u in kit.UNITS],
                           ab=[dict(id=k, name=alt.CATALOG[k]['name'], family=alt.FAMILY_NAME[alt.CATALOG[k]['family']], tier=('量産', '精鋭', '指揮官')[alt.tier_of(alt.CATALOG[k]['variant'])]) for k in alt.SAMPLES])
    export_cores3()
    json.dump(data, open(os.path.join(OUT, 'stats.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(data['plans'], ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
