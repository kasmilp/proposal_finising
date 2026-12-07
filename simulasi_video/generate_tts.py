# -*- coding: utf-8 -*-
"""Generate Indonesian academic narration audio (id-ID-ArdiNeural) and exact
per-scene timings + subtitle cues for the 3D Multi-WAN Simulation video.
"""
import asyncio
import json
import os
import re
import subprocess
import time
import wave

import edge_tts
import imageio_ffmpeg

BASE = os.path.dirname(os.path.abspath(__file__))
SCRIPT_JSON = os.path.join(BASE, "narasi_simulasi.json")
AUDIO_DIR = os.path.join(BASE, "audio")
VOICE = "id-ID-ArdiNeural"
RATE = "+8%"
SAMPLE_RATE = 48000
CHANNELS = 2
SENTENCE_PAUSE = 0.12


def clean_display(text: str) -> str:
    repl = [
        ("P-C-C", "PCC"),
        ("W-A-N", "WAN"),
        ("A-P-I S-S-L", "API-SSL"),
        ("A-P-I", "API"),
        ("L-E-O", "LEO"),
        ("ether3-ISP-C", "ether3-ISP-C"),
        ("ether1-ISP-A", "ether1-ISP-A"),
        ("ether2-ISP-B", "ether2-ISP-B"),
        ("W-A-N dua", "WAN2"),
        ("WAN dua", "WAN2"),
    ]
    out = text
    for old, new in repl:
        out = out.replace(old, new)
    return out


def split_sentences(text: str):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def split_display_cues(sentence: str, start_t: float, dur: float, max_chars: int = 76):
    clean = clean_display(sentence)
    if len(clean) <= max_chars:
        return [{"start": round(start_t, 3), "end": round(start_t + dur, 3), "text": clean}]
    words = clean.split()
    lines, buf = [], []
    for w in words:
        cand = " ".join(buf + [w])
        if buf and len(cand) > max_chars:
            lines.append(" ".join(buf))
            buf = [w]
        else:
            buf.append(w)
    if buf:
        if lines and len(buf) <= 2:
            pw = lines[-1].split()
            if len(pw) > 4:
                lines[-1] = " ".join(pw[:-2])
                buf = pw[-2:] + buf
        lines.append(" ".join(buf))
    tot = sum(len(x) for x in lines) or 1
    t = start_t
    cues = []
    for ln in lines:
        dt = dur * (len(ln) / tot)
        cues.append({"start": round(t, 3), "end": round(t + dt, 3), "text": ln})
        t += dt
    return cues


def decode_mp3_bytes_to_pcm(mp3_bytes: bytes, ffmpeg_exe: str) -> bytes:
    proc = subprocess.run(
        [
            ffmpeg_exe, "-v", "error",
            "-f", "mp3", "-i", "pipe:0",
            "-ar", str(SAMPLE_RATE),
            "-ac", str(CHANNELS),
            "-f", "s16le",
            "pipe:1",
        ],
        input=mp3_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return proc.stdout


def encode_pcm_to_mp3(pcm_bytes: bytes, out_path: str, ffmpeg_exe: str):
    subprocess.run(
        [
            ffmpeg_exe, "-y", "-v", "error",
            "-f", "s16le", "-ar", str(SAMPLE_RATE), "-ac", str(CHANNELS),
            "-i", "pipe:0",
            "-c:a", "libmp3lame", "-b:a", "192k",
            out_path,
        ],
        input=pcm_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )


def silence_pcm(seconds: float) -> bytes:
    return b"\x00" * (max(0, int(round(seconds * SAMPLE_RATE))) * CHANNELS * 2)


async def synth_sentence(sem: asyncio.Semaphore, sentence: str) -> bytes:
    async with sem:
        for attempt in range(1, 5):
            try:
                async def _run():
                    comm = edge_tts.Communicate(sentence, voice=VOICE, rate=RATE)
                    buf = bytearray()
                    async for ch in comm.stream():
                        if ch.get("type") == "audio":
                            buf.extend(ch["data"])
                    return bytes(buf)

                data = await asyncio.wait_for(_run(), timeout=35.0)
                if len(data) < 500:
                    raise RuntimeError("Empty audio returned")
                return data
            except Exception as e:
                if attempt == 4:
                    raise RuntimeError(f"TTS failed: {sentence[:40]}... ({e})")
                await asyncio.sleep(1.5 * attempt)


async def main():
    os.makedirs(AUDIO_DIR, exist_ok=True)
    with open(SCRIPT_JSON, "r", encoding="utf-8") as f:
        scenes = json.load(f)

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    sem = asyncio.Semaphore(4)

    manifest_scenes = []
    master_pcm = []
    global_cues = []
    cursor_global = 0.0

    for i, sc in enumerate(scenes):
        idx = sc["scene"]
        t0 = time.time()
        sentences = split_sentences(sc["narration"])
        mp3_list = await asyncio.gather(*(synth_sentence(sem, s) for s in sentences))

        pcm_parts = []
        local_cues = []
        cur = 0.0
        for s_idx, (sent, mp3_b) in enumerate(zip(sentences, mp3_list)):
            pcm = decode_mp3_bytes_to_pcm(mp3_b, ffmpeg_exe)
            dur = len(pcm) / float(SAMPLE_RATE * CHANNELS * 2)
            local_cues.extend(split_display_cues(sent, cur, dur))
            pcm_parts.append(pcm)
            cur += dur
            if s_idx < len(sentences) - 1:
                pcm_parts.append(silence_pcm(SENTENCE_PAUSE))
                cur += SENTENCE_PAUSE

        scene_pcm = b"".join(pcm_parts)
        audio_dur = len(scene_pcm) / float(SAMPLE_RATE * CHANNELS * 2)
        mp3_path = os.path.join(AUDIO_DIR, f"scene_{idx:02d}.mp3")
        encode_pcm_to_mp3(scene_pcm, mp3_path, ffmpeg_exe)

        pre_pad = 0.70 if i == 0 else 0.45
        post_pad = 2.00 if i == len(scenes) - 1 else 0.55
        scene_total = pre_pad + audio_dur + post_pad

        audio_start_global = cursor_global + pre_pad
        master_pcm.append(silence_pcm(pre_pad))
        master_pcm.append(scene_pcm)
        master_pcm.append(silence_pcm(post_pad))

        for c in local_cues:
            global_cues.append({
                "start": round(audio_start_global + c["start"], 3),
                "end": round(audio_start_global + c["end"], 3),
                "text": c["text"],
            })

        manifest_scenes.append({
            "scene": idx,
            "id": sc["id"],
            "title": sc["title"],
            "start": round(cursor_global, 3),
            "end": round(cursor_global + scene_total, 3),
            "duration": round(scene_total, 3),
            "audio_start": round(audio_start_global, 3),
            "audio_dur": round(audio_dur, 3),
            "word_count": len(sc["narration"].split()),
        })
        cursor_global += scene_total
        print(
            f"  Scene {idx:02d} ({sc['id']:15s}): {scene_total:5.2f}s "
            f"(audio {audio_dur:5.2f}s) | ({time.time()-t0:.1f}s)",
            flush=True,
        )

    master_wav = os.path.join(AUDIO_DIR, "master_narration.wav")
    full_pcm = b"".join(master_pcm)
    with wave.open(master_wav, "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(full_pcm)

    # Prevent tiny overlaps between consecutive cues
    for k in range(len(global_cues) - 1):
        if global_cues[k]["end"] > global_cues[k + 1]["start"] - 0.04:
            global_cues[k]["end"] = max(
                global_cues[k]["start"] + 0.15,
                round(global_cues[k + 1]["start"] - 0.04, 3),
            )

    manifest = {
        "voice": VOICE,
        "rate": RATE,
        "total_duration": round(cursor_global, 3),
        "scenes": manifest_scenes,
        "cues": global_cues,
    }
    manifest_path = os.path.join(AUDIO_DIR, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"\nDONE! Total video timeline: {cursor_global:.2f}s -> {manifest_path}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
