#!/bin/sh
# Rebuild everything that depends on the unit artwork, in dependency order, and run the gates.
# Outputs go to this checkout's own .runtime/ (never another checkout's).  No downloads.
set -e
cd "$(dirname "$0")/.."
# CHAOSHEAD_ART=<name> reads the finished set assets/art-sets/<name>/ (see assets/art-sets/README.md);
# only the built-in redesign (or the default) is drawn here.
case "${CHAOSHEAD_ART:-original}" in
  original|redesign) python3 tools/build_redesign.py "$@" ;;
  *) python3 -c "import sys;sys.path.insert(0,'tools');import art_set;print('art set:',art_set.record())" ;;
esac
# which art set this run builds from (tools/build_playable_packs.py puts it into the ZIPs and refuses a mismatch)
python3 -c "import sys,json,os;sys.path.insert(0,'tools');import art_set;os.makedirs('.runtime',exist_ok=True);open('.runtime/art-set.json','w').write(json.dumps(art_set.record(),indent=1)+'\n')"
python3 tools/build_combat_preview.py          # profiles: sheets, sockets, bounds
python3 tools/build_joint_rigs.py              # runtime/joints.json and .runtime/rigs
python3 tools/build_combat_preview.py          # embed the new rigs in the lab page
python3 tools/build_runtime_pack.py            # catalog + .runtime/sd
python3 tools/verify_runtime_assets.py
python3 tools/check_joint_rigs.py --output evidence/joint-check.json | head -n 5
python3 tools/build_wasm.py ${WASM_CXX:+--compiler "$WASM_CXX"} ${WASM_LD:+--linker "$WASM_LD"}
python3 tools/build_pose_viewer.py
python3 tools/build_browser_game.py
if [ -d "${NODE_PATH:-/tmp/chaoshead-browser/node_modules}" ]; then NODE_PATH="${NODE_PATH:-/tmp/chaoshead-browser/node_modules}" node tools/verify_browser_game.cjs; else echo "browser verification skipped: no node_modules"; fi
