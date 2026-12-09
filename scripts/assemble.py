# -*- coding: utf-8 -*-
"""声律启蒙音轨装配：一段一条，报题一遍＋分段慢读，段间 0.8 秒、末尾留白 2.8 秒。

用法：python3 scripts/assemble.py 1 2 3
中间件在 音频/中间/NNN-{t,a,b,c,...}.wav，成片 音频/第NNN课-<题名>-朗诵.mp3。
"""
import os, sys, subprocess, json
from pydub import AudioSegment

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MID = os.path.join(ROOT, "音频", "中间")
OUT = os.path.join(ROOT, "音频")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outline import OUTLINE
TITLES = {d["no"]: d["vol"] for d in OUTLINE}
GAP, TAIL, HEAD_GAP = 800, 2800, 1200


def trim(a, thr=-45, pad=180):
    """切掉 TTS 自带的头尾静默，只留 180ms，段间节奏由装配统一给。"""
    from pydub.silence import detect_leading_silence
    lead = detect_leading_silence(a, silence_threshold=thr, chunk_size=10)
    tail = detect_leading_silence(a.reverse(), silence_threshold=thr, chunk_size=10)
    s = max(0, lead - pad)
    e = max(0, tail - pad)
    return a[s:len(a) - e]


def cues(no):
    files = sorted(f for f in os.listdir(MID) if f.startswith(f"{no:03d}-") and "-raw" not in f)
    order = {k: i for i, k in enumerate("tabcdefgh")}
    return sorted(files, key=lambda f: order.get(f.split("-")[1][0], 9))


def build(no, loudnorm=True):
    seg = AudioSegment.silent(duration=0)
    silent8 = AudioSegment.silent(duration=GAP)
    for i, f in enumerate(cues(no)):
        a = AudioSegment.from_wav(os.path.join(MID, f))
        a = a.set_frame_rate(44100).set_channels(1)
        a = trim(a)
        if i:
            seg += AudioSegment.silent(duration=HEAD_GAP if i == 1 else GAP)
        seg += a
    seg += AudioSegment.silent(duration=TAIL)
    raw = os.path.join(MID, f"{no:03d}-raw.wav")
    seg.export(raw, format="wav")

    mp3 = os.path.join(OUT, f"第{no:03d}课-{TITLES[no]}-朗诵.mp3")
    if loudnorm:
        # 响度统一到 -18 LUFS，峰值压到 -1.5 dB
        cmd = ["ffmpeg", "-y", "-i", raw, "-af",
               "rubberband=tempo=0.70,loudnorm=I=-18:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1",
               "-b:a", "96k", mp3]
    else:
        cmd = ["ffmpeg", "-y", "-i", raw, "-ar", "44100", "-ac", "1", "-b:a", "96k", mp3]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return mp3


def probe(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration,size", "-of", "json", p],
                         capture_output=True, text=True).stdout
    return json.loads(out)["format"]


def peak(p):
    out = subprocess.run(["ffmpeg", "-i", p, "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    for line in out.splitlines():
        if "max_volume" in line:
            return line.strip()
    return "peak ?"


if __name__ == "__main__":
    for a in sys.argv[1:]:
        no = int(a)
        p = build(no)
        info = probe(p)
        print("ok", os.path.basename(p), f'{float(info["duration"]):.1f}s',
              f'{int(info["size"])/1024:.0f}KB', peak(p))
