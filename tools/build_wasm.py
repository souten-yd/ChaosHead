"""Compile the same allocation-free C++ combat kernel used by CoreS3."""
import argparse,os,shutil,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--compiler');p.add_argument('--linker');p.add_argument('--demo',action='store_true',help='20 分デモ版（-DCHAOS_DEMO）を game/core-demo.wasm へ');a=p.parse_args()
compiler=a.compiler or os.environ.get('WASM_CXX') or shutil.which('clang++') or '/usr/lib/llvm-17/bin/clang++'
linker=a.linker or os.environ.get('WASM_LD') or shutil.which('wasm-ld') or '/opt/rocm/llvm/bin/wasm-ld'
out=root/('game/core-demo.wasm' if a.demo else 'game/core.wasm')
subprocess.run([compiler,'--target=wasm32','-std=c++17','-ffreestanding','-fno-builtin','-nostdlib','-fno-exceptions','-fno-rtti','-Oz',*(['-DCHAOS_DEMO'] if a.demo else []),'-fuse-ld='+linker,'-Wl,--no-entry','-Wl,--export-all','-Wl,--initial-memory=2097152','-Wl,--max-memory=2097152','-Wl,-z,stack-size=262144',str(root/'game/core.cpp'),'-o',str(out)],check=True)
print('Shared combat WebAssembly built:',out.name,out.stat().st_size,'bytes')
