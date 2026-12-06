"""Compatibility entrypoint for the complete canonical 500-unit SD installer."""
from pathlib import Path
import subprocess,sys
if len(sys.argv)!=2:raise SystemExit('Usage: python tools/make_assets.py /path/to/sd-root')
subprocess.run([sys.executable,str(Path(__file__).with_name('build_runtime_pack.py')),'--output',sys.argv[1]],check=True)

subprocess.run([sys.executable,str(Path(__file__).resolve().parents[1]/'story/install_sd.py'),sys.argv[1]],check=True)
