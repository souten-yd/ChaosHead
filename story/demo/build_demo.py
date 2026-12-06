#!/usr/bin/env python3
"""CoreS3 20 分デモ（とブラウザのデモ）の表と SD の素材を組む。

    python3 story/demo/build_demo.py [--audio .runtime/demo-audio] [--sd .runtime/demo-sd]

入力:
- story/demo/script.json        抜粋の台詞（story/demo/extract.py が新しい版から写す）
- story/demo/portraits/<id>.rgb expansion の人物の立ち絵（RGB565・160x160）
- <audio>/bgm・sfx・voice/*.wav  tools/demo/ が書き出した音（16kHz モノラル 16bit）。無い物は鳴らさない（無音で進む）
出力:
- runtime/demo/StoryData.h・StoryPortraits.h・StoryRelease.h  デモの版の物語の表（形は本編の生成物と同じ。CHAOS_DEMO のビルドだけが読む）
- runtime/demo/DemoData.h       デモの流れ（作戦・曲・大型機と終わりの時刻・声の表・デッキ）
- <sd>/ChaosHead/demo/...、<sd>/ChaosHead/story/expansion/<id>/front.rgb   SD へ足す物（本編の素材は触らない・消さない）
"""
import argparse, json, re, subprocess, sys, tempfile, wave, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'runtime/demo'
TRIGGERS = ['before', 'start', 'important', 'boss', 'victory', 'defeat', 'after', 'retreat']
EXPRESSIONS = ['neutral', 'anger', 'sad', 'smile', 'shock', 'hurt']
POSES = ['normal', 'salute', 'command', 'crossed', 'comms', 'hurt']
TEXT_MS = 35  # 文字送りの既定（runtime/Dialogue.h の initialSave の textSpeed）
# 戦闘の曲: 作戦の bgmFaction → v2 の曲（無ければ次の候補）。大型機は系統ごとのボス曲
BATTLE = {'human-enemy': ['battle_human-enemy', 'battle_human_enemy', 'battle_humanarmy'], 'wildlife': ['battle_wildlife'],
          'enemy-iron': ['battle_enemy-iron', 'battle_iron'], 'enemy-crystal': ['battle_enemy-crystal', 'battle_crystal'],
          'enemy-abyss': ['battle_enemy-abyss', 'battle_abyss'], 'enemy-swarm': ['battle_enemy-swarm', 'battle_swarm'],
          'enemy-null': ['battle_enemy-null', 'battle_null']}
BOSS = {'human-enemy': 'boss_human', 'wildlife': 'boss_beast', 'enemy-iron': 'boss_machine', 'enemy-crystal': 'boss_crystal',
        'enemy-abyss': 'boss_deep', 'enemy-swarm': 'boss_swarm', 'enemy-null': 'boss_machine'}
ALLY_FACTIONS = ['human-ally', 'ally-prism', 'ally-orbit', 'ally-verdant', 'hybrid']


def cstr(s):
    return json.dumps(s if s is not None else '', ensure_ascii=False)


def wav_info(path):
    with wave.open(str(path)) as w:
        if w.getnchannels() != 1 or w.getframerate() != 16000 or w.getsampwidth() != 2:
            raise SystemExit(f'{path}: 16kHz モノラル 16bit ではない')
        return path.stat().st_size, int(w.getnframes() * 1000 / 16000)


ADPCM_BLOCK = 256                 # バイト。1 ブロック = 505 標本（約 32ms）
ADPCM_SPB = (ADPCM_BLOCK - 4) * 2 + 1


def to_adpcm(src, dst):
    """16bit PCM の WAV を IMA ADPCM（4bit、1/4 の大きさ）にして SD の木へ。長さはブロックの倍数に切り詰める
    （端数のブロックを無音で埋めるとループの継ぎ目に穴ができるため、最大 32ms 短くする）。"""
    with wave.open(str(src)) as w:
        frames = w.readframes(w.getnframes())
    n = len(frames) // 2 // ADPCM_SPB * ADPCM_SPB
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix='.wav') as tmp:
        with wave.open(tmp.name, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(frames[:n * 2])
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', tmp.name, '-c:a', 'adpcm_ima_wav', '-block_size', str(ADPCM_BLOCK),
                        '-ar', '16000', '-ac', '1', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', str(dst)], check=True)
    return dst.stat().st_size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--audio', default=str(ROOT / '.runtime/demo-audio'))
    ap.add_argument('--sd', default=str(ROOT / '.runtime/demo-sd'))
    a = ap.parse_args()
    audio, sd = Path(a.audio), Path(a.sd)
    script = json.loads((HERE / 'script.json').read_text())
    sys.path.insert(0, str(ROOT / 'story'))
    from cg_catalog import records as cg_records  # noqa: E402
    cgids = {r['path']: r['id'] for r in cg_records(ROOT / 'story') if r['format'] == 'rgb-png'}
    cgcount = len(re.findall(r'^\{"/ChaosHead/story/cg/', (ROOT / 'runtime/StoryCG.h').read_text(), re.M))
    stages = {s['id']: s for s in json.loads((ROOT / 'runtime/stages.json').read_text())['stages']}
    catalog = json.loads((ROOT / 'runtime/catalog.json').read_text())['units']
    # 本編の立ち絵の表（パス・CRC）。デモの人物の番号へ並べ替える
    base_portraits = re.findall(r'\{"(/ChaosHead/story/portraits/([^/]+)/front\.rgb)",(\d+),(\d+)u\}', (ROOT / 'runtime/StoryPortraits.h').read_text())
    base_portraits = {cid: (path, int(b), int(c)) for path, cid, b, c in base_portraits}
    variants = re.findall(r'\{(\d+),(\d+),\{"([^"]+)",(\d+),(\d+)u\}\}', (ROOT / 'runtime/StoryPortraits.h').read_text())
    base_ids = re.search(r'characterIds\[\]=\{([^}]*)\}', (ROOT / 'runtime/StoryData.h').read_text()).group(1)
    base_ids = json.loads('[' + base_ids + ']')
    release_src = (ROOT / 'runtime/StoryRelease.h').read_text()
    planets = {int(n): p for n, p in re.findall(r'\{(\d+),"[^"]*","([^"]*)",\d+,\d+,ChapterStatus', release_src)}

    cast = script['cast']
    index = {c['id']: i for i, c in enumerate(cast)}
    sfx_dir = audio / 'sfx'
    voice_dir = audio / 'voice'
    bgm_dir = audio / 'bgm'
    sd_demo = sd / 'ChaosHead/demo'
    (sd_demo / 'voice').mkdir(parents=True, exist_ok=True)
    (sd_demo / 'bgm').mkdir(parents=True, exist_ok=True)
    (sd_demo / 'sfx').mkdir(parents=True, exist_ok=True)

    def copy(src, dst):
        dst.parent.mkdir(parents=True, exist_ok=True)
        data = src.read_bytes()
        if not dst.exists() or dst.read_bytes() != data:
            dst.write_bytes(data)
        return data

    # 曲: SD の /ChaosHead/demo/bgm/<name>.wav。無い曲は空（鳴らさない）
    bgm_used = {}

    def bgm(*names):
        for n in names:
            if not n:
                continue
            if n.startswith('v1:'):  # v2 の曲がまだ無いときの代わり: 本編の SD にある v1 の曲（16kHz の PCM・そのまま流せる）
                bgm_used[n] = {'v1': True}
                return f'/ChaosHead/audio/bgm/{n[3:]}.wav'
            src = bgm_dir / f'{n}.wav'
            if src.exists():
                size, ms = wav_info(src)
                size = to_adpcm(src, sd_demo / 'bgm' / f'{n}.wav')
                bgm_used[n] = {'bytes': size, 'ms': ms}
                return f'/ChaosHead/demo/bgm/{n}.wav'
        return ''

    voices = []
    missing_voice = []

    def line_rows(rows, scene_id):
        out = []
        slots = [None, None]
        previous = 1
        for i, l in enumerate(rows):
            sp = l['speaker']
            slot = slots.index(sp) if sp in slots else 1 - previous
            slots[slot] = sp
            previous = slot
            text = l['text']
            cg = cgids.get(l.get('cg'), 255) if l.get('cg') else 255
            if cg != 255 and cg >= cgcount:
                cg = 255
            duration = 500
            v = voice_dir / f"{l['key']}.wav"
            if v.exists():
                size, ms = wav_info(v)
                size = to_adpcm(v, sd_demo / 'voice' / f"{l['key']}.wav")
                voices.append((scene_id, i, f"/ChaosHead/demo/voice/{l['key']}.wav", size, ms))
                # オートの送り: 文字が出きってから durationMs+700ms。声の鳴っている間は送らない（CoreS3 の StoryUI・ブラウザが待つ）ので、
                # 声のある行は短くして「声の終わり（か文字の終わり）から 1 秒」で次へ
                duration = 300
            else:
                missing_voice.append(l['key'])
            out.append('{%d,0,%d,%d,%d,%s,"",%d,true,%d},' % (index[sp], EXPRESSIONS.index(l.get('expression', 'neutral')),
                                                              POSES.index(l.get('pose', 'normal')), slot, cstr(text), duration, cg))
        return out

    scenes = []  # (id, stage, trigger, rows)
    scenes.append((800, 0, 8, script['prologue']['lines']))
    for st in script['steps']:
        for trig, rows in st['scenes'].items():
            scenes.append(((st['stage'] - 1) * 8 + TRIGGERS.index(trig), st['stage'], TRIGGERS.index(trig), rows))
    scenes.append((801, script['finale']['stage'], 9, script['finale']['lines']))
    scenes.sort(key=lambda s: s[0])

    OUT.mkdir(parents=True, exist_ok=True)
    gen = '// Generated by story/demo/build_demo.py from story/demo/script.json (CoreS3 20-minute demo); do not edit.'
    data = [gen, '#pragma once', '#include "../Dialogue.h"', 'namespace chaos { namespace story {']
    for sid, stage, trig, rows in scenes:
        data.append(f'inline const Line lines{sid}[]={{')
        data += line_rows(rows, sid)
        data.append('};')
    data.append('inline const Scene scenes[]={')
    for sid, stage, trig, rows in scenes:
        data.append('{%d,%d,Trigger(%d),lines%d,%d},' % (sid, stage, trig, sid, len(rows)))
    data += ['};', 'inline const Scene*find(uint16_t id){for(const auto&s:scenes)if(s.id==id)return &s;return nullptr;}',
             'inline const char*names[]={' + ','.join(cstr(c['name']) for c in cast) + '};',
             'inline const char*characterIds[]={' + ','.join(cstr(c['id']) for c in cast) + '};',
             f'constexpr uint8_t kCharacterCount={len(cast)};', '}}']
    (OUT / 'StoryData.h').write_text('\n'.join(data) + '\n')

    # 立ち絵: 本編の人物は本編の SD の立ち絵、expansion の人物は /ChaosHead/story/expansion/<id>/front.rgb
    por = [gen, '#pragma once', '#include <stdint.h>', 'namespace chaos { namespace story {', 'struct Portrait {const char*path;uint32_t bytes,crc;};', 'inline const Portrait portraits[]={']
    for c in cast:
        if c['portrait'] == 'base':
            path, size, crc = base_portraits[c['id']]
        else:
            src = HERE / 'portraits' / f"{c['id']}.rgb"
            raw = copy(src, sd / 'ChaosHead/story/expansion' / c['id'] / 'front.rgb')
            path, size, crc = f"/ChaosHead/story/expansion/{c['id']}/front.rgb", len(raw), zlib.crc32(raw)
        por.append('{%s,%d,%du},' % (cstr(path), size, crc))
    por += ['};', 'struct PortraitVariant {uint8_t character,expression;Portrait asset;};', 'inline const PortraitVariant portraitVariants[]={{255,255,{nullptr,0,0}},']
    for ch, ex, path, size, crc in variants:
        cid = base_ids[int(ch)]
        if cid in index:
            por.append('{%d,%s,{%s,%s,%su}},' % (index[cid], ex, cstr(path), size, crc))
    por += ['};',
            'inline uint16_t portraitKey(uint8_t id,uint8_t expression){for(const auto&v:portraitVariants)if(v.character==id&&v.expression==expression)return id*6+expression;return id*6;}',
            'inline const Portrait&portraitAsset(uint16_t key){for(const auto&v:portraitVariants)if(v.character==key/6&&v.expression==key%6)return v.asset;return portraits[key/6];}', '}}']
    (OUT / 'StoryPortraits.h').write_text('\n'.join(por) + '\n')

    # 公開範囲: デモの版は 10 章すべて（章の名前・作戦の題は新しい版）
    rel = [gen, '#pragma once', '#include <stdint.h>', 'namespace chaos { namespace story {',
           'enum class ChapterStatus:uint8_t {Released,Held,Writing,Planned};',
           'struct Chapter {uint8_t number;const char*name;const char*planet;uint16_t first,last;ChapterStatus status;};',
           'constexpr uint8_t kReleasedChapters=10;', 'constexpr uint16_t kReleasedThrough=100;', 'constexpr uint8_t kChapterCount=10;', 'inline const Chapter chapters[]={']
    titles = {}
    for ch in script['chapters']:
        n = ch['number']
        rel.append('{%d,%s,%s,%d,%d,ChapterStatus::Released},' % (n, cstr(ch['name']), cstr(planets.get(n, '')), (n - 1) * 10 + 1, n * 10))
        titles.update({int(k): v for k, v in ch['titles'].items()})
    rel += ['};', 'inline const char*const releasedTitles[]={' + ','.join(cstr(titles.get(s, '')) for s in range(1, 101)) + '};', '}}']
    (OUT / 'StoryRelease.h').write_text('\n'.join(rel) + '\n')

    # 効果音（v2）: /ChaosHead/demo/sfx/<key>.wav。CoreS3 は v1 と同じ key だけを読む（置き場 2MB）
    sfx = sorted(p.stem for p in sfx_dir.glob('*.wav')) if sfx_dir.exists() else []
    for k in sfx:
        to_adpcm(sfx_dir / f'{k}.wav', sd_demo / 'sfx' / f'{k}.wav')

    # デッキ: 味方の 5 勢力から 2 体ずつ（各勢力の後ろの方＝強い機体）
    deck = []
    fidx = {f['key']: f['id'] for f in json.loads((ROOT / 'runtime/factions.json').read_text())}
    for f in ALLY_FACTIONS:
        units = [u for u in catalog if u['faction'] == f and u['side'] == 'ally']
        deck += [fidx[f] * 256 + units[len(units) // 2]['id'], fidx[f] * 256 + units[-1]['id']]  # kUnits の key＝勢力*256+番号

    steps = []
    for st in script['steps']:
        s = stages[st['stage']]
        steps.append('{%d,%d,%s,%s,%d,%d,%d,%s},' % (st['stage'], st['fortress'], cstr(bgm(*BATTLE.get(s['bgmFaction'], []), f"v1:{s['bgmFaction']}/battle", 'hangar')),
                                                   cstr(bgm(BOSS.get(s['bgmFaction']), f"v1:{s['bgmFaction']}/boss", 'hangar')), st['bossAtMs'], st['holdMs'], st['endAtMs'], cstr(st['title'])))
    tc = script.get('titleCall') or {}
    d = [gen, '#pragma once', '#include <stdint.h>', 'namespace chaos { namespace demo {',
         'struct Voice {uint16_t scene;uint8_t line;const char*path;uint32_t bytes;uint16_t ms;};',
         'struct Step {uint16_t stage;uint8_t fortress;const char*bgm;const char*boss;uint32_t bossAtMs,holdMs,endAtMs;const char*title;};',
         'inline const Voice voices[]={{65535,255,nullptr,0,0},']
    d += ['{%d,%d,%s,%d,%d},' % (sid, i, cstr(p), b, ms) for sid, i, p, b, ms in voices]
    d += ['};', 'inline const Step steps[]={'] + steps + ['};', f'constexpr uint8_t kStepCount={len(steps)};',
          f'inline const char*const kTitleCallBgm={cstr(bgm("title_call", "title"))};',
          f'inline const char*const kTitleBgm={cstr(bgm("title", "hangar"))};',
          f'inline const char*const kPrologueBgm={cstr(bgm(script["prologue"]["bgm"], "prologue"))};',
          f'inline const char*const kFinaleBgm={cstr(bgm(script["finale"]["bgm"], "title", "hangar"))};',
          f'inline const char*const kVictoryBgm={cstr(bgm("victory", "v1:human-ally/awakening"))};',
          f'inline const char*const kChapterEndBgm={cstr(bgm("chapter_end", "talk_daily"))};',
          f'inline const char*const kTitleKicker={cstr(tc.get("kicker"))};', f'inline const char*const kTitleMain={cstr(tc.get("title"))};',
          f'inline const char*const kTitleSub={cstr(tc.get("subtitle"))};', f'inline const char*const kTitleJapanese={cstr(tc.get("japanese"))};',
          f'inline const char*const kTitleTagline={cstr(tc.get("tagline"))};',
          'inline const uint16_t deck[10]={' + ','.join(map(str, deck)) + '};',
          'inline const char*const kSfxDir="/ChaosHead/demo/sfx/";',
          f'constexpr uint16_t kSfxFiles={len(sfx)};',
          'inline const Voice*voiceFor(uint16_t scene,uint16_t line){for(const auto&v:voices)if(v.scene==scene&&v.line==line)return &v;return nullptr;}',
          '}}']
    (OUT / 'DemoData.h').write_text('\n'.join(d) + '\n')
    report = {'lines': sum(len(s[3]) for s in scenes), 'voices': len(voices), 'missing_voice': len(missing_voice),
              'voice_ms': sum(v[4] for v in voices), 'bgm': bgm_used, 'sfx': len(sfx), 'deck': deck,
              'expansion_portraits': [c['id'] for c in cast if c['portrait'] == 'expansion']}
    (OUT / 'demo_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'bgm'} | {'bgm': list(bgm_used)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
