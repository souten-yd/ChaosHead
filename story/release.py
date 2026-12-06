"""Which story chapters the game ships, derived only from data files.

A chapter is *released* when story/chapterNN.json authors all ten of its stages and every
earlier chapter is released too (check_release.py then requires every moment to be present). Adding the next chapter needs no
code change: drop chapterNN.json (and its art) in and run story/build_all.py.

Optional story/release.json ({"maxChapter": N}) holds back a finished chapter that is still
under review. Stages beyond the released range keep working as plain battles in the game.
"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
STAGES_PER_CHAPTER = 10


def chapter_of(stage):
    return (stage - 1) // STAGES_PER_CHAPTER + 1


def chapter_stages(number):
    first = (number - 1) * STAGES_PER_CHAPTER + 1
    return list(range(first, first + STAGES_PER_CHAPTER))


def chapter_sources(root=ROOT):
    """Return {chapter number: list of authored stage rows} for every chapterNN.json."""
    found = {}
    for path in sorted((root / 'story').glob('chapter[0-9][0-9].json')):
        found[int(path.stem[7:])] = json.loads(path.read_text())
    return found


def compute(root=ROOT):
    campaign = json.loads((root / 'story/campaign.json').read_text())
    galaxy = json.loads((root / 'story/navigation/galaxy.json').read_text())
    sources = chapter_sources(root)
    cap_path = root / 'story/release.json'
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
    return dict(version=1, releasedChapters=released, releasedThrough=released * STAGES_PER_CHAPTER,
                maxChapter=cap, chapters=chapters)


if __name__ == '__main__':
    info = compute()
    for c in info['chapters']:
        print(f"第{c['number']}章 {c['name']} ({c['first']}–{c['last']} / {c['planet']}): {c['status']}"
              + (f" authored {len(c['authoredStages'])}/10" if c['status'] == 'writing' else ''))
    print('released through stage', info['releasedThrough'])
