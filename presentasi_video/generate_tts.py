# -*- coding: utf-8 -*-
"""Menghasilkan audio narasi pria Bahasa Indonesia (id-ID-ArdiNeural) dan
penanda waktu subtitle akurat per slide menggunakan edge-tts.

Strategi andal & cepat:
  - Memecah tiap slide per kalimat (~15-35 kata per panggilan WebSocket),
    sehingga tiap panggilan selesai dalam ~2-4 detik tanpa pernah menggantung.
  - Menyambung PCM 48kHz stereo antar kalimat dengan jeda napas alami (0,18 s)
    lalu mengodekan ke `audio/slide_XX.mp3`.
  - Membangun cue subtitle tepat waktu per kalimat/klausa.
  - Mendukung resume otomatis jika sudah ada `slide_XX_cues.json` yang valid.
"""
import asyncio
import json
import os
import re
import subprocess
import time

import edge_tts
import imageio_ffmpeg

BASE = os.path.dirname(os.path.abspath(__file__))
SCRIPT_JSON = os.path.join(BASE, "narasi_lengkap.json")
SCRIPT_MD = os.path.join(BASE, "narasi_lengkap.md")
AUDIO_DIR = os.path.join(BASE, "audio")
VOICE = "id-ID-ArdiNeural"
RATE = "+4%"
SAMPLE_RATE = 48000
CHANNELS = 2
SENTENCE_PAUSE = 0.16  # jeda napas alami antar kalimat (detik)


def clean_subtitle_display(text: str) -> str:
    repl = [
        ("L-E-O", "LEO"),
        ("P-C-C", "PCC"),
        ("S-R-L-G", "SRLG"),
        ("N-D-L-C", "NDLC"),
        ("A-R-L", "ARL"),
        ("L-L-R", "LLR"),
        ("W-A-N", "WAN"),
        ("A-P-I S-S-L", "API-SSL"),
        ("A-P-I", "API"),
        ("J-S-O-N-L", "JSONL"),
        ("S-H-A", "SHA"),
        ("N-A-T", "NAT"),
        ("T-C-P", "TCP"),
        ("E-C-M-P", "ECMP"),
        ("S-D-WAN", "SD-WAN"),
        ("S-A-W", "SAW"),
        ("T-O-P-S-I-S", "TOPSIS"),
        ("Q-o-S", "QoS"),
        ("A-C-F", "ACF"),
        ("r-t-t", "RTT"),
        ("t-c netem", "tc/netem"),
        ("C-empat", "C4"),
        ("K-satu", "K1"),
        ("K-dua", "K2"),
        ("K-tiga", "K3"),
        ("K-empat", "K4"),
        ("T-satu", "T1"),
        ("T-dua", "T2"),
        ("T-tiga", "T3"),
        ("T-empat", "T4"),
        ("H-satu", "H1"),
        ("H-dua", "H2"),
        ("L-satu", "L1"),
        ("L-lima", "L5"),
        ("q-nol", "q0"),
        ("q-satu", "q1"),
        ("h-turun", "h↓"),
        ("h-naik", "h↑"),
        ("S-turun", "S↓"),
        ("S-naik", "S↑"),
        ("h-bintang", "h*"),
        ("beta-H", "β(H)"),
        ("C-salah", "C_salah"),
        ("C-tunda", "C_tunda"),
        ("delta-t", "Δt"),
    ]
    out = text
    for old, new in repl:
        out = out.replace(old, new)
    return out


def split_sentences(text: str):
    """Pecah paragraf menjadi kalimat-kalimat utuh agar tiap panggilan TTS cepat & prosodi alami."""
    raw = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    # Jika ada kalimat sangat panjang (>220 karakter), pecah pada titik koma atau koma tengah
    out = []
    for s in raw:
        if len(s) <= 230:
            out.append(s)
        else:
            # Coba pecah pada '; ' dulu
            sub = [p.strip() for p in s.split("; ") if p.strip()]
            if len(sub) > 1:
                out.extend(sub)
            else:
                # Pecah di koma terdekat dengan titik tengah
                mid = len(s) // 2
                commas = [m.start() for m in re.finditer(r",\s+", s)]
                if commas:
                    best = min(commas, key=lambda pos: abs(pos - mid))
                    out.append(s[: best + 1].strip())
                    out.append(s[best + 1 :].strip())
                else:
                    out.append(s)
    return out


def split_display_cues(sentence: str, start_t: float, dur: float, max_chars=78):
    """Bagi satu kalimat menjadi 1-3 baris subtitle pendek yang proporsional durasinya."""
    clean = clean_subtitle_display(sentence)
    if len(clean) <= max_chars:
        return [{"start": round(start_t, 3), "end": round(start_t + dur, 3), "text": clean}]

    words = clean.split()
    lines = []
    buf = []
    for w in words:
        cand = " ".join(buf + [w])
        if buf and len(cand) > max_chars:
            lines.append(" ".join(buf))
            buf = [w]
        else:
            buf.append(w)
    if buf:
        # Hindari baris terakhir terlalu pendek (< 3 kata): seimbangkan dengan baris sebelumnya
        if lines and len(buf) <= 2:
            prev_words = lines[-1].split()
            if len(prev_words) > 4:
                move = prev_words[-2:]
                lines[-1] = " ".join(prev_words[:-2])
                buf = move + buf
        lines.append(" ".join(buf))

    tot_chars = sum(len(x) for x in lines) or 1
    t = start_t
    cues = []
    for ln in lines:
        dt = dur * (len(ln) / tot_chars)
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
    return b"\x00" * (int(round(seconds * SAMPLE_RATE)) * CHANNELS * 2)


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
                    raise RuntimeError(f"Failed sentence after 4 retries: {sentence[:40]}... ({e})")
                await asyncio.sleep(1.5 * attempt)


async def synth_slide(sem: asyncio.Semaphore, item: dict, ffmpeg_exe: str):
    idx = item["slide"]
    mp3_path = os.path.join(AUDIO_DIR, f"slide_{idx:02d}.mp3")
    cue_path = os.path.join(AUDIO_DIR, f"slide_{idx:02d}_cues.json")
    expected_words = len(item["narration"].split())

    # Resume otomatis jika slide sudah selesai dengan jumlah kata identik
    if os.path.exists(mp3_path) and os.path.exists(cue_path):
        try:
            with open(cue_path, "r", encoding="utf-8") as f:
                cached = json.load(f)
            if cached.get("word_count") == expected_words and cached.get("duration", 0) > 10:
                print(
                    f"  Slide {idx:02d}: {cached['duration']:5.2f}s | {expected_words:3d} kata | "
                    f"[CACHED] | {item['title']}",
                    flush=True,
                )
                return cached
        except Exception:
            pass

    t0 = time.time()
    sentences = split_sentences(item["narration"])

    # Sintesis semua kalimat dalam slide secara paralel terkendali
    mp3_list = await asyncio.gather(*(synth_sentence(sem, sent) for sent in sentences))

    pcm_parts = []
    cues = []
    cursor = 0.0

    for s_idx, (sent, mp3_bytes) in enumerate(zip(sentences, mp3_list)):
        pcm = decode_mp3_bytes_to_pcm(mp3_bytes, ffmpeg_exe)
        dur = len(pcm) / float(SAMPLE_RATE * CHANNELS * 2)

        cues.extend(split_display_cues(sent, cursor, dur))
        pcm_parts.append(pcm)
        cursor += dur

        if s_idx < len(sentences) - 1:
            pcm_parts.append(silence_pcm(SENTENCE_PAUSE))
            cursor += SENTENCE_PAUSE

    full_pcm = b"".join(pcm_parts)
    total_dur = len(full_pcm) / float(SAMPLE_RATE * CHANNELS * 2)
    encode_pcm_to_mp3(full_pcm, mp3_path, ffmpeg_exe)

    meta = {
        "slide": idx,
        "title": item["title"],
        "duration": round(total_dur, 3),
        "word_count": expected_words,
        "sentences": len(sentences),
        "cues": cues,
    }
    with open(cue_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    elapsed = time.time() - t0
    print(
        f"  Slide {idx:02d}: {total_dur:5.2f}s | {meta['word_count']:3d} kata | "
        f"{len(sentences):2d} kal | {len(cues):2d} cues | ({elapsed:.1f}s) | {item['title']}",
        flush=True,
    )
    return meta


async def main():
    os.makedirs(AUDIO_DIR, exist_ok=True)
    # Hapus file tes sementara bila ada
    for tmp in ("test_ping.mp3", "test_s1.mp3", "test_s1.srt"):
        p = os.path.join(AUDIO_DIR, tmp)
        if os.path.exists(p):
            os.remove(p)

    with open(SCRIPT_JSON, "r", encoding="utf-8") as f:
        slides = json.load(f)

    total_words_check = sum(len(it["narration"].split()) for it in slides)
    md_lines = [
        "# Naskah Narasi Lengkap — Video Presentasi Proposal Tesis S2\n",
        f"- **Pengisi Suara AI**: `{VOICE}` (Pria, Formal Akademik Bahasa Indonesia, rate `{RATE}`)\n",
        f"- **Jumlah Slide**: {len(slides)} slide ({total_words_check} kata)\n\n---\n",
    ]
    for it in slides:
        md_lines.append(f"## Slide {it['slide']:02d} — {it['title']}\n\n")
        md_lines.append(clean_subtitle_display(it["narration"]) + "\n\n")
    with open(SCRIPT_MD, "w", encoding="utf-8") as f:
        f.writelines(md_lines)

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    print(f"Synthesizing {len(slides)} slides ({total_words_check} kata) sentence-by-sentence with {VOICE} (rate={RATE})...", flush=True)

    sem = asyncio.Semaphore(6)
    manifest = await asyncio.gather(*(synth_slide(sem, item, ffmpeg_exe) for item in slides))
    manifest.sort(key=lambda m: m["slide"])

    total_dur = sum(m["duration"] for m in manifest)
    total_words = sum(m["word_count"] for m in manifest)
    manifest_path = os.path.join(AUDIO_DIR, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({
            "voice": VOICE,
            "rate": RATE,
            "total_audio_seconds": round(total_dur, 3),
            "total_words": total_words,
            "slides": manifest,
        }, f, ensure_ascii=False, indent=2)

    mins = int(total_dur // 60)
    secs = total_dur - mins * 60
    print(f"\nDONE! Total audio: {mins}m {secs:04.1f}s ({total_words} kata) -> {manifest_path}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
