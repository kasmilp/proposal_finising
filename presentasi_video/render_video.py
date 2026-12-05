# -*- coding: utf-8 -*-
"""Merender Video Presentasi Lengkap (1920x1080, H.264 + AAC) dari:
  - 18 slide PNG 1080p (`slides_png/slide_01.png` ... `slide_18.png`)
  - 18 audio narasi pria (`audio/slide_01.mp3` ... `slide_18.mp3`)
  - Timing subtitle per slide (`audio/manifest.json`)

Menghasilkan:
  - `Video_Presentasi_Tesis_Lengkap_2026.mp4` (dengan transisi crossfade halus,
    normalisasi audio EBU R128, dan subtitle akademis tersinkronisasi)
  - `Video_Presentasi_Tesis_Lengkap_2026.srt` (subtitle eksternal standar)
  - `subtitles_styled.ass` (subtitle bergaya ASS)
"""
import json
import os
import subprocess
import sys
import wave

import imageio_ffmpeg

BASE = os.path.dirname(os.path.abspath(__file__))
SLIDES_DIR = os.path.join(BASE, "slides_png")
AUDIO_DIR = os.path.join(BASE, "audio")
MANIFEST = os.path.join(AUDIO_DIR, "manifest.json")

OUT_MP4 = os.path.join(BASE, "Video_Presentasi_Tesis_Lengkap_2026.mp4")
OUT_SRT = os.path.join(BASE, "Video_Presentasi_Tesis_Lengkap_2026.srt")
OUT_ASS = os.path.join(BASE, "subtitles_styled.ass")
MASTER_WAV = os.path.join(AUDIO_DIR, "master_narration.wav")

FPS = 25
XFADE = 0.60  # Durasi crossfade halus antar slide (detik)
SAMPLE_RATE = 48000
CHANNELS = 2


def fmt_srt_time(sec: float) -> str:
    sec = max(0.0, sec)
    ms = int(round(sec * 1000))
    h, rem = divmod(ms, 3600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    cs = int(round(sec * 100))
    h, rem = divmod(cs, 3600_00)
    m, rem = divmod(rem, 60_00)
    s, cs = divmod(rem, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def escape_ass(txt: str) -> str:
    return txt.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}").replace("\n", "\\N")


def decode_mp3_to_pcm(mp3_path: str, ffmpeg_exe: str) -> bytes:
    """Decode MP3 ke PCM s16le 48kHz stereo agar penyambungan sample-akurat."""
    proc = subprocess.run(
        [
            ffmpeg_exe, "-v", "error",
            "-i", mp3_path,
            "-ar", str(SAMPLE_RATE),
            "-ac", str(CHANNELS),
            "-f", "s16le",
            "pipe:1",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return proc.stdout


def silence_pcm(seconds: float) -> bytes:
    n_frames = max(0, int(round(seconds * SAMPLE_RATE)))
    return b"\x00" * (n_frames * CHANNELS * 2)


def build_timeline_and_subtitles(manifest: dict, ffmpeg_exe: str):
    """Hitung jadwal persis setiap slide, gabungkan audio sample-akurat, dan tulis SRT + ASS."""
    slides = manifest["slides"]
    n = len(slides)

    timeline = []
    pcm_chunks = []
    global_cues = []

    t_slide_start = 0.0
    for i, item in enumerate(slides):
        idx = item["slide"]
        mp3_path = os.path.join(AUDIO_DIR, f"slide_{idx:02d}.mp3")
        pcm = decode_mp3_to_pcm(mp3_path, ffmpeg_exe)
        actual_audio_dur = len(pcm) / float(SAMPLE_RATE * CHANNELS * 2)

        pre = 0.90 if i == 0 else 0.70
        post = 2.60 if i == n - 1 else 1.00
        clip_dur = pre + actual_audio_dur + post

        audio_global_start = t_slide_start + pre

        # Audio contribution on continuous master track (exact match to xfade timeline)
        tail_pad = post if i == n - 1 else (post - XFADE)
        pcm_chunks.append(silence_pcm(pre))
        pcm_chunks.append(pcm)
        pcm_chunks.append(silence_pcm(tail_pad))

        # Offset subtitle cues to global video timeline
        for c in item["cues"]:
            cs = audio_global_start + c["start"]
            ce = audio_global_start + c["end"]
            if ce <= cs:
                ce = cs + 0.25
            global_cues.append({
                "start": cs,
                "end": ce,
                "text": c["text"],
            })

        timeline.append({
            "slide": idx,
            "png": os.path.join("slides_png", f"slide_{idx:02d}.png"),
            "start": t_slide_start,
            "duration": clip_dur,
            "audio_start": audio_global_start,
            "audio_dur": actual_audio_dur,
        })
        if i < n - 1:
            t_slide_start += (clip_dur - XFADE)

    total_video_dur = timeline[-1]["start"] + timeline[-1]["duration"]

    # Write sample-accurate master WAV
    full_pcm = b"".join(pcm_chunks)
    with wave.open(MASTER_WAV, "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(full_pcm)

    wav_dur = len(full_pcm) / float(SAMPLE_RATE * CHANNELS * 2)
    print(f"Master audio written: {wav_dur:.2f}s (video timeline: {total_video_dur:.2f}s)")

    # Prevent tiny overlaps between consecutive subtitle cues
    for k in range(len(global_cues) - 1):
        if global_cues[k]["end"] > global_cues[k + 1]["start"] - 0.04:
            global_cues[k]["end"] = max(global_cues[k]["start"] + 0.15, global_cues[k + 1]["start"] - 0.04)

    # Write SRT
    srt_lines = []
    for k, c in enumerate(global_cues, 1):
        srt_lines.append(f"{k}\n{fmt_srt_time(c['start'])} --> {fmt_srt_time(c['end'])}\n{c['text']}\n\n")
    with open(OUT_SRT, "w", encoding="utf-8") as f:
        f.writelines(srt_lines)

    # Write sleek academic ASS (bottom-center translucent obsidian box over footer strip)
    ass_header = """[Script Info]
Title: Presentasi Lengkap Proposal Tesis S2 - Kasmil Papalia
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Academic,Segoe UI,31,&H00FFFFFF,&H000000FF,&H24161B22,&H40161B22,0,0,0,0,100,100,0,0,3,10,0,2,80,80,14,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass_lines = [ass_header]
    for c in global_cues:
        ass_lines.append(
            f"Dialogue: 0,{fmt_ass_time(c['start'])},{fmt_ass_time(c['end'])},Academic,,0,0,0,,{escape_ass(c['text'])}\n"
        )
    with open(OUT_ASS, "w", encoding="utf-8") as f:
        f.writelines(ass_lines)

    print(f"Subtitles written: {len(global_cues)} cues -> SRT & ASS")
    return timeline, total_video_dur


def render_mp4(timeline, total_dur: float, ffmpeg_exe: str):
    """Bangun filter_complex xfade + fade in/out + ASS subtitles + loudnorm audio."""
    cmd = [ffmpeg_exe, "-y"]

    # Add 18 PNG still inputs
    for seg in timeline:
        cmd += [
            "-loop", "1",
            "-framerate", str(FPS),
            "-t", f"{seg['duration']:.4f}",
            "-i", seg["png"],
        ]

    # Add master WAV as input index N
    audio_idx = len(timeline)
    cmd += ["-i", os.path.join("audio", "master_narration.wav")]

    # Build video filtergraph
    fparts = []
    for i in range(len(timeline)):
        fparts.append(f"[{i}:v]scale=1920:1080,fps={FPS},format=yuv420p,setsar=1[v{i}]")

    prev = "v0"
    for i in range(1, len(timeline)):
        offset = timeline[i]["start"]
        nxt = f"xf{i}"
        fparts.append(
            f"[{prev}][v{i}]xfade=transition=fade:duration={XFADE:.2f}:offset={offset:.4f}[{nxt}]"
        )
        prev = nxt

    fade_out_start = max(0.0, total_dur - 1.20)
    fparts.append(
        f"[{prev}]fade=t=in:st=0:d=0.70,fade=t=out:st={fade_out_start:.3f}:d=1.20,"
        f"ass=subtitles_styled.ass[vout]"
    )
    fparts.append(
        f"[{audio_idx}:a]loudnorm=I=-16:TP=-1.5:LRA=11[aout]"
    )

    filter_graph = ";".join(fparts)
    filter_script_path = os.path.join(BASE, "filter_graph.txt")
    with open(filter_script_path, "w", encoding="utf-8") as f:
        f.write(";\n".join(fparts))

    cmd += [
        "-filter_complex", filter_graph,
        "-map", "[vout]",
        "-map", "[aout]",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-tune", "stillimage",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", str(SAMPLE_RATE),
        "-movflags", "+faststart",
        "-shortest",
        "Video_Presentasi_Tesis_Lengkap_2026.mp4",
    ]

    print("Rendering 1080p MP4 with FFmpeg (this takes ~1-3 minutes)...")
    proc = subprocess.run(cmd, cwd=BASE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        print("FFMPEG ERROR:\n", proc.stderr[-3000:], file=sys.stderr)
        sys.exit(proc.returncode)

    size_mb = os.path.getsize(OUT_MP4) / (1024 * 1024)
    mins = int(total_dur // 60)
    secs = total_dur - mins * 60
    print(f"SUCCESS -> {OUT_MP4}")
    print(f"Duration: {mins}m {secs:04.1f}s | Size: {size_mb:.2f} MB")


def main():
    if not os.path.exists(MANIFEST):
        print(f"ERROR: manifest not found: {MANIFEST}", file=sys.stderr)
        sys.exit(1)
    with open(MANIFEST, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    timeline, total_dur = build_timeline_and_subtitles(manifest, ffmpeg_exe)
    render_mp4(timeline, total_dur, ffmpeg_exe)


if __name__ == "__main__":
    main()
