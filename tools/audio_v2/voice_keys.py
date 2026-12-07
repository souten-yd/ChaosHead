#!/usr/bin/env python3
"""台詞の声の「key」と実機の声の番号の決まり（1 か所。標準ライブラリだけ）。

- key は tools/audio_v2/voice_full.py の collect() と同じ規則: "<ファイル>/<作戦 2 桁>/<場面>/<行番号>"
  プロローグ "prologue/<行>"・航行中 "transit/<場面 id>/<行>"。story/scenes.json の（場面 id・stage・trigger・行の位置）から作る。
- 実機の声の番号 vn = 場面 id * 64 + 行の位置（1 場面は 63 行まで）。実機は StoryUI が出している行の（場面 id・行の位置）だけで引ける
  （runtime/Voice.h と同じ式。目録の key は表に出さない）。
- 置き場: /ChaosHead/voice/<vn / 1024 を 2 桁>/<vn を 5 桁>.wav と /ChaosHead/voice/index.bin（FAT の 1 フォルダに数百件を超えて並べない）。
- index.bin（リトルエンディアン）: 見出し 16 バイト（"CHVX"・版 u16=1・件数 u16・entries の CRC32 u32・型 u32）＋ 12 バイトの項目を vn 昇順に並べる
  （vn u16・長さ ms u16・ファイルの大きさ u32・台詞の文字の CRC32 u32）。台詞の CRC は実機の表示する文字（StoryData.h の text の UTF-8）と一致したときだけ
  声を流す（台本が変わったのに古い声が残る事故を防ぐ）。
"""
import json
import struct
import zlib

LINES_PER_SCENE = 64
STAGES_PER_CHAPTER = 10
MAGIC = b"CHVX"
VERSION = 1
VARIANT_WAV16K = 1  # CoreS3・StopWatch の WAV（16 kHz・モノラル・16 bit）。ブラウザの opus などは別の型（別の担い手）
HEADER = 16
ENTRY = 12


def line_key(scene, index):
    """scenes.json の 1 場面 {id, stage, trigger, ...} の index 行目の key（voice_full.collect と同じ）"""
    trig = scene["trigger"]
    if trig == "opening":
        return f"prologue/{index}"
    if trig == "transit":
        return f"transit/{scene['id']}/{index}"
    chapter = (scene["stage"] - 1) // STAGES_PER_CHAPTER + 1
    return f"chapter{chapter:02d}/{scene['stage']:02d}/{trig}/{index}"


def voice_no(scene_id, index):
    if not 0 <= index < LINES_PER_SCENE:
        raise ValueError(f"scene {scene_id}: line {index} is beyond {LINES_PER_SCENE}")
    vn = scene_id * LINES_PER_SCENE + index
    if vn > 0xFFFF:
        raise ValueError("voice number overflows u16")
    return vn


def voice_path(vn):
    return f"/ChaosHead/voice/{vn >> 10:02d}/{vn:05d}.wav"


def text_crc(text):
    return zlib.crc32(text.encode("utf-8")) & 0xFFFFFFFF


def iter_lines(scenes):
    """(key, vn, text, scene, index) を scenes.json の並びで"""
    for sc in scenes:
        for i, ln in enumerate(sc["lines"]):
            yield line_key(sc, i), voice_no(sc["id"], i), ln["text"], sc, i


def pack_index(entries):
    """entries: [(vn, ms, bytes, textCrc)]。vn 昇順・重複なし"""
    entries = sorted(entries)
    if len({e[0] for e in entries}) != len(entries):
        raise ValueError("duplicate voice number")
    body = b"".join(struct.pack("<HHII", vn, min(ms, 0xFFFF), size, crc) for vn, ms, size, crc in entries)
    return MAGIC + struct.pack("<HHII", VERSION, len(entries), zlib.crc32(body) & 0xFFFFFFFF, VARIANT_WAV16K) + body


def unpack_index(data):
    if len(data) < HEADER or data[:4] != MAGIC:
        raise ValueError("bad magic")
    ver, n, crc, variant = struct.unpack("<HHII", data[4:HEADER])
    body = data[HEADER:]
    if ver != VERSION or variant != VARIANT_WAV16K or len(body) != n * ENTRY or zlib.crc32(body) & 0xFFFFFFFF != crc:
        raise ValueError("bad index")
    return [struct.unpack("<HHII", body[i * ENTRY:(i + 1) * ENTRY]) for i in range(n)]


def load_scenes(path):
    return json.loads(open(path, encoding="utf-8").read())
