"""List and check the CG requests (cg_requests.json) against the scene table (cg_assign.json).

    python3 story/cg_requests.py          # open requests, and done requests whose picture is not assigned
Exit 1 when a request is malformed or marked done without a matching cg_assign.json entry.
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
TRIGGERS = {'before', 'start', 'important', 'boss', 'victory', 'defeat', 'after'}


def main():
    requests = json.loads((ROOT / 'cg_requests.json').read_text())['requests']
    assign = json.loads((ROOT / 'cg_assign.json').read_text())['scenes']
    errors = []
    for r in requests:
        key = r.get('key', '')
        stage, _, trigger = key.partition(':')
        if not stage.isdigit() or trigger not in TRIGGERS or not r.get('want') or r.get('status') not in ('open', 'done', 'dropped'):
            errors.append(f'malformed request {r}')
            continue
        if r['status'] == 'open':
            print(f'open  {key:<14} {r["want"]}  (by {r.get("by", "?")})')
        elif r['status'] == 'done' and assign.get(key, {}).get('cg') != r.get('cg'):
            errors.append(f'{key}: marked done with {r.get("cg")} but cg_assign.json has {assign.get(key, {}).get("cg")}')
    for e in errors:
        print('ERROR:', e)
    print(f'{sum(r.get("status") == "open" for r in requests)} open, {sum(r.get("status") == "done" for r in requests)} done, {len(errors)} errors')
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
