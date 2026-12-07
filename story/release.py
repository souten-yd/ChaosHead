"""Which story chapters the game ships, derived only from data files.

A chapter is *released* when story/chapterNN.json authors all ten of its stages and every
earlier chapter is released too (check_release.py then requires every moment to be present). Adding the next chapter needs no
code change: drop chapterNN.json (and its art) in and run story/build_all.py.

Optional story/release.json ({"maxChapter": N}) holds back a finished chapter that is still
under review. Stages beyond the released range keep working as plain battles in the game.
"""
from pathlib import Path
import json, os

ROOT = Path(__file__).resolve().parents[1]
STAGES_PER_CHAPTER = 10

# Which script the build uses. 'rewrite' (default since 2026-12-07) is story/rewrite/; 'codex' is story/chapterNN.json + story/opening.json.
# 'rewrite' is the restructured script in story/rewrite/ (chapterNN.json, prologue.json,
# outline.json for stages without dialogue yet, cg_refs.json). Choose it with
# CHAOS_STORY_SCRIPT=codex or `story/build_all.py --script codex` for the earlier script. See docs/STORY_REWRITE.md.
SCRIPTS = {'codex': 'story', 'rewrite': 'story/rewrite'}
DEFAULT_SCRIPT = 'rewrite'
REWRITE_AUTHOR = 'claude-rewrite'


def script_name():
    name = os.environ.get('CHAOS_STORY_SCRIPT', DEFAULT_SCRIPT) or DEFAULT_SCRIPT
    if name not in SCRIPTS:
        raise SystemExit(f'unknown story script {name!r}; choose one of {sorted(SCRIPTS)}')
    return name


def script_dir(root=ROOT):
    return root / SCRIPTS[script_name()]


def read_chapter(path):
    """A chapter file is a list of stage rows, or {"author", "stages": [...]} (the rewrite)."""
    data = json.loads(path.read_text())
    return data['stages'] if isinstance(data, dict) else data


def opening_source(root=ROOT):
    """(lines, title call or None) of the prologue for the selected script."""
    if script_name() == 'rewrite':
        path = script_dir(root) / 'prologue.json'
        if not path.exists():
            return [], None
        data = json.loads(path.read_text())
        lines = [dict(speaker=l[0], text=l[1], **(l[2] if len(l) > 2 else {})) if isinstance(l, list) else l
                 for l in data.get('lines', [])]
        return lines, data.get('titleCall')
    path = root / 'story/opening.json'
    return (json.loads(path.read_text()) if path.exists() else []), None


def outline_source(root=ROOT):
    """{stage: summary row} for stages planned but not yet scripted (rewrite only)."""
    path = script_dir(root) / 'outline.json'
    if script_name() != 'rewrite' or not path.exists():
        return {}
    return {row['stage']: row for row in json.loads(path.read_text())['stages']}


def added_ids(root=ROOT):
    """Ids that story/apply_chapters.py appends to story/characters.json for some script (every
    script's cast_additions.json and the expansion set).  The built characters.json holds them
    after the 65 original characters; the originals are what is left without them."""
    ids = set()
    for directory in SCRIPTS.values():
        path = root / directory / 'cast_additions.json'
        if path.exists():
            ids |= {c['id'] for c in json.loads(path.read_text())['characters']}
    path = root / 'story/expansion/characters.json'
    if path.exists():
        ids |= {c['id'] for c in json.loads(path.read_text())}
    return ids


def base_characters(root=ROOT):
    """The original characters of story/characters.json, without any script's additions."""
    added = added_ids(root)
    return [c for c in json.loads((root / 'story/characters.json').read_text()) if c['id'] not in added]


def cast_additions(root=ROOT):
    """New characters of the selected script, shown by name until their portrait arrives."""
    path = script_dir(root) / 'cast_additions.json'
    if script_name() == 'codex' or not path.exists():
        return []
    rows = []
    for c in json.loads(path.read_text())['characters']:
        row = dict(portrait=f"portraits/{c['id']}", directions=['front'], mouth=['closed'], expressions=['neutral'],
                   poses=['normal'], eye=['normal'], relations=[], profileStatus='authored-unreviewed',
                   portraitStatus='pending')
        row.update(c)
        row.setdefault('personality', c.get('purpose', ''))
        row.setdefault('clothing', c.get('appearance', ''))
        rows.append(row)
    return rows + expansion_cast(root, {r['id'] for r in rows})


def expansion_cast(root=ROOT, taken=()):
    """Characters of story/expansion (each species' extra cast with portraits) that the rewrite
    script may speak with.  Their portrait is story/expansion/portraits/<id>/front.png; a missing
    picture falls back to the name only, like a pending new character."""
    path = root / 'story/expansion/characters.json'
    if script_name() == 'codex' or not path.exists():
        return []
    base = {c['id'] for c in base_characters(root)}
    rows = []
    for c in json.loads(path.read_text()):
        if c['id'] in base:
            continue
        if c['id'] in taken:
            raise ValueError(f"{c['id']}: rewrite cast_additions reuses an expansion id")
        picture = root / 'story/expansion/portraits' / c['id'] / 'front.png'
        row = dict(portrait=f"expansion/portraits/{c['id']}", directions=['front'], mouth=['closed'],
                   expressions=['neutral'], poses=['normal'], eye=['normal'], relations=[],
                   profileStatus='expansion', portraitStatus='expansion' if picture.exists() else 'pending',
                   appearance='', clothing='', personality=c.get('purpose', ''), voice={'mode': 'radio-text', 'recording': None})
        row.update({k: v for k, v in c.items() if k != 'portraitCell'})
        rows.append(row)
    return rows


def transit_source(root=ROOT):
    """Shipboard talk on the way to a new planet: [{id, stage, cg?, lines:[{speaker,text,...}]}]."""
    path = script_dir(root) / 'transit.json' if script_name() != 'codex' else root / 'story/navigation/transit.json'
    return json.loads(path.read_text()) if path.exists() else []


def cg_refs_path(root=ROOT):
    return script_dir(root) / 'cg_refs.json'


def chapter_of(stage):
    return (stage - 1) // STAGES_PER_CHAPTER + 1


def chapter_stages(number):
    first = (number - 1) * STAGES_PER_CHAPTER + 1
    return list(range(first, first + STAGES_PER_CHAPTER))


def chapter_sources(root=ROOT):
    """Return {chapter number: list of authored stage rows} for every chapterNN.json."""
    found = {}
    for path in sorted(script_dir(root).glob('chapter[0-9][0-9].json')):
        found[int(path.stem[7:])] = read_chapter(path)
    return found


def compute(root=ROOT):
    campaign = json.loads((root / 'story/campaign.json').read_text())
    galaxy = json.loads((root / 'story/navigation/galaxy.json').read_text())
    sources = chapter_sources(root)
    cap_path = script_dir(root) / 'release.json'
    cap = json.loads(cap_path.read_text()).get('maxChapter') if cap_path.exists() else None
    chapter_count = len(campaign) // STAGES_PER_CHAPTER
    chapters, released, contiguous = [], 0, True
    for number in range(1, chapter_count + 1):
        stages = chapter_stages(number)
        authored = sorted(row['stage'] for row in sources.get(number, []))
        # All ten stages present = finished. A missing moment in a finished chapter is an error
        # (story/check_release.py), never a silent withdrawal of the chapter from the game.
        complete = authored == stages
        ships = contiguous and complete and (cap is None or number <= cap)
        contiguous = ships
        if ships:
            released = number
        planet_index = galaxy['chapterPlanets'][number - 1] if number - 1 < len(galaxy['chapterPlanets']) else None
        planet = galaxy['planets'][planet_index]['name'] if planet_index is not None else None
        status = 'released' if ships else 'held' if complete else 'writing' if authored else 'planned'
        chapters.append(dict(number=number, name=campaign[stages[0] - 1].get('chapter', ''), first=stages[0],
                             last=stages[-1], planet=planet, status=status, authoredStages=authored))
    info = dict(version=1, releasedChapters=released, releasedThrough=released * STAGES_PER_CHAPTER,
                maxChapter=cap, chapters=chapters)
    if script_name() != 'codex':
        info['script'] = script_name()
    return info


def header(info=None, root=ROOT):
    """C++ table of the same release (runtime/StoryRelease.h), so CoreS3 and the browser's
    WebAssembly read the values computed here instead of deciding the release twice.
    Stage titles are emitted only for released stages (others play as plain battles)."""
    info = info or compute(root)
    campaign = json.loads((root / 'story/campaign.json').read_text())
    text = lambda s: json.dumps(s or '', ensure_ascii=False)
    out = ['// Generated by story/build_story.py from story/release.py; do not edit.',
           '#pragma once', '#include <stdint.h>', 'namespace chaos { namespace story {',
           'enum class ChapterStatus:uint8_t {Released,Held,Writing,Planned};',
           'struct Chapter {uint8_t number;const char*name;const char*planet;uint16_t first,last;ChapterStatus status;};',
           f"constexpr uint8_t kReleasedChapters={info['releasedChapters']};",
           f"constexpr uint16_t kReleasedThrough={info['releasedThrough']};",
           f"constexpr uint8_t kChapterCount={len(info['chapters'])};",
           'inline const Chapter chapters[]={']
    for c in info['chapters']:
        status = 'ChapterStatus::' + c['status'].capitalize()
        out.append('{%d,%s,%s,%d,%d,%s},' % (c['number'], text(c['name']), text(c['planet']), c['first'], c['last'], status))
    out.append('};')
    out.append('inline const char*const releasedTitles[]={' + ','.join(
        text(row.get('title')) for row in campaign[:info['releasedThrough']]) + ('' if info['releasedThrough'] else 'nullptr') + '};')
    out.append('}}')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    info = compute()
    for c in info['chapters']:
        print(f"第{c['number']}章 {c['name']} ({c['first']}–{c['last']} / {c['planet']}): {c['status']}"
              + (f" authored {len(c['authoredStages'])}/10" if c['status'] == 'writing' else ''))
    print('released through stage', info['releasedThrough'])
