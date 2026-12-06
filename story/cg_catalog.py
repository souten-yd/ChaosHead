"""One place that lists every registered event CG.

Two sources, kept apart on purpose:
  cg_manifest.json  pictures cut from the authored atlases in art/cg/ (story/build_cg.py)
  cg_added.json     pictures Claude added later in art/added/ -> cg/added/ (story/build_cg_added.py)

The added pictures carry "author": "claude-added" so they can be reviewed, replaced or dropped
without touching the authored ones.  They are used only while enabled:
  cg_added.json {"enabled": false}       turns them off in the repository
  CHAOSHEAD_CG_ADDED=0                   turns them off for one build
When they are off, story/attach_cg.py falls back to the authored picture named in cg_assign.json.
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ADDED_FIRST_ID = 200   # ids 200..254 are reserved for added pictures (255 = no CG in StoryData.h)
ADDED_LAST_ID = 254


def _load(path):
    return json.loads(path.read_text()) if path.exists() else None


def added_enabled(story=ROOT):
    if os.environ.get('CHAOSHEAD_CG_ADDED', '').strip() in ('0', 'false', 'off', 'no'):
        return False
    added = _load(Path(story) / 'cg_added.json')
    return bool(added and added.get('enabled', True))


def authored_records(story=ROOT):
    manifest = _load(Path(story) / 'cg_manifest.json')
    return list(manifest['records']) if manifest else []


def added_records(story=ROOT, include_disabled=False):
    added = _load(Path(story) / 'cg_added.json')
    if not added or not (include_disabled or added_enabled(story)):
        return []
    return list(added['records'])


def records(story=ROOT):
    """Authored records, then the added ones when enabled."""
    return authored_records(story) + added_records(story)
