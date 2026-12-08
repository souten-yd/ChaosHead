#!/usr/bin/env python3
"""Irodori-TTS（VoiceDesign）で、話者ごとの見本の声の候補を「説明文だけ」で作る（手元の評価用の道）。
story/rewrite/voice_captions_irodori.json の caption を声の説明に、ref_text を読ませる文にして、seed 違いを N 本。
Irodori の入った Python（Irodori-TTS の venv）で動かす。置き場所は環境変数（リポジトリに手元のパスを書かない）:
  IRODORI_REPO=Irodori-TTS の checkout / HF_HOME=モデルの置き場（HF_HUB_OFFLINE=1 で取得しない）
使い方: python irodori_refs.py <captions.json> <出力フォルダ> [--n 3] [話者 id ...]
出力: <出力フォルダ>/<id>/cand-<n>.wav と gen.json（秒数）。済みの候補は飛ばす（再開できる）。STOP ファイルで止まる。"""
import argparse, json, os, pathlib, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("captions"); ap.add_argument("out"); ap.add_argument("--n", type=int, default=3)
ap.add_argument("--order", help="話者 id を 1 行 1 件で並べたファイル（作る順）")
ap.add_argument("speakers", nargs="*")
a = ap.parse_args()
sys.path.insert(0, os.environ["IRODORI_REPO"])
import torch, soundfile as sf  # noqa: E402
from huggingface_hub import hf_hub_download  # noqa: E402
from irodori_tts.inference_runtime import InferenceRuntime, RuntimeKey, SamplingRequest, default_runtime_device, resolve_cfg_scales, save_wav  # noqa: E402

caps = json.loads(pathlib.Path(a.captions).read_text())
out = pathlib.Path(a.out)
ids = a.speakers or (pathlib.Path(a.order).read_text().split() if a.order else list(caps))
ck = hf_hub_download("Aratako/Irodori-TTS-600M-v3-VoiceDesign", "model.safetensors")
rt = InferenceRuntime.from_key(RuntimeKey(checkpoint=ck, model_device=default_runtime_device(), codec_repo="Aratako/Semantic-DACVAE-Japanese-32dim",
    model_precision="bf16", codec_device="cpu", codec_precision="fp32", codec_deterministic_encode=True, codec_deterministic_decode=True,
    compile_model=False, compile_dynamic=False))
SEEDS = [1101, 2202, 3303, 4404, 5505, 6606]
for sid in ids:
    c = caps[sid]; d = out / sid; d.mkdir(parents=True, exist_ok=True)
    meta_p = d / "gen.json"; meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
    for n in range(1, a.n + 1):
        if (out / "STOP").exists():
            print("STOP"); sys.exit(0)
        fn = d / f"cand-{n}.wav"
        if fn.exists():
            continue
        cs, cc, csp, _ = resolve_cfg_scales(cfg_guidance_mode="independent", cfg_scale_text=3.0, cfg_scale_caption=3.0, cfg_scale_speaker=5.0,
            cfg_scale=None, use_caption_condition=True, use_speaker_condition=False)
        t0 = time.time()
        r = rt.synthesize(SamplingRequest(text=c["ref_text"], caption=c["caption"], ref_wav=None, no_ref=True, num_steps=40,
            cfg_scale_text=cs, cfg_scale_caption=cc, cfg_scale_speaker=csp, cfg_guidance_mode="independent", seed=SEEDS[n - 1]), log_fn=None)
        save_wav(str(fn), r.audio, r.sample_rate)
        meta[str(n)] = {"seed": SEEDS[n - 1], "gen_sec": round(time.time() - t0, 1), "sr": r.sample_rate}
        meta_p.write_text(json.dumps(meta, indent=1))
        print(sid, n, meta[str(n)], flush=True)
