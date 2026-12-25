# -*- coding: utf-8 -*-
"""合成一段可循环的圣诞八音盒音乐 audio/christmas.mp3
- 旋律：Jingle Bells（公版，1857）+ Silent Night（公版，1818）
- 纯标准库合成（音乐盒音色：正弦基频+泛音+指数衰减+回声），无版权素材、无外部下载
用法： python tools/make_music.py
"""
import math, os, random, struct, subprocess, wave, sys

SR = 22050
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "audio")

# 音名 -> 频率
A4 = 440.0
NOTE_IDX = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
def freq(n):
    name = n[:-1]; octv = int(n[-1])
    semis = NOTE_IDX[name] + (octv - 4) * 12 - 9   # A4 = 0
    return A4 * (2 ** (semis / 12.0))

# ---- 旋律（拍数，1 拍 = 1 个四分音符） ----
JINGLE_BPM = 132
JINGLE = [
    ("E4",1),("E4",1),("E4",2), ("E4",1),("E4",1),("E4",2),
    ("E4",1),("G4",1),("C4",1.5),("D4",0.5),("E4",4),
    ("F4",1),("F4",1),("F4",1.5),("F4",0.5),("F4",1),("E4",1),("E4",1),("E4",0.5),("E4",0.5),
    ("E4",1),("D4",1),("D4",1),("E4",1),("D4",2),("G4",2),
    ("E4",1),("E4",1),("E4",2), ("E4",1),("E4",1),("E4",2),
    ("E4",1),("G4",1),("C4",1.5),("D4",0.5),("E4",4),
    ("F4",1),("F4",1),("F4",1.5),("F4",0.5),("F4",1),("E4",1),("E4",1),("E4",0.5),("E4",0.5),
    ("G4",1),("G4",1),("F4",1),("D4",1),("C4",4),
]
SILENT_BPM = 72
SILENT = [
    ("G4",1.5),("A4",0.5),("G4",1),("E4",3),
    ("G4",1.5),("A4",0.5),("G4",1),("E4",3),
    ("D5",1.5),("D5",0.5),("B4",1),("C5",3),
    ("C5",1.5),("C5",0.5),("G4",1),("E4",3),
    ("A4",1.5),("A4",0.5),("C5",1),("B4",3),
    ("A4",1.5),("A4",0.5),("C5",1),("B4",3),
    ("E5",1.5),("E5",0.5),("D5",1),("B4",3),
]
# 简单和声低音（每小节根音），让八音盒不那么单薄
BASS_JINGLE = ["C3","C3","C3","C3","F3","C3","G3","C3", "C3","C3","C3","C3","F3","C3","G3","C3"]
BASS_SILENT = ["C3","C3","C3","C3","F3","F3","C3"]

def add_note(buf, start, dur, f, amp=0.5, decay=3.2, bell=True):
    n = int(dur * SR)
    if n <= 0: return
    two_pi = 2.0 * math.pi
    w1 = two_pi * f; w2 = w1 * 2.0; w3 = w1 * 3.0; w4 = two_pi * f * 4.06
    for k in range(n):
        t = k / SR
        env = math.exp(-decay * t) * (1.0 - math.exp(-t * 900.0))
        v = math.sin(w1 * t) + 0.42 * math.sin(w2 * t) + 0.16 * math.sin(w3 * t) + 0.10 * math.sin(w4 * t)
        if bell:
            v += 0.05 * math.sin(two_pi * f * 9.3 * t) * math.exp(-t * 14)
        i = start + k
        if i < len(buf):
            buf[i] += amp * env * v
    # 让余音拖长一点（八音盒尾音）
    tail = int(0.35 * SR)
    for k in range(tail):
        t = (n + k) / SR
        env = math.exp(-decay * t) * 0.0
        pass

def add_jingle(buf, start, dur):
    """雪橇铃：一小段高频噪声burst"""
    n = int(min(dur, 0.18) * SR)
    for k in range(n):
        t = k / SR
        env = math.exp(-38.0 * t)
        if k < len(buf):
            buf[start + k] += 0.05 * env * (random.random() * 2 - 1)

def render():
    random.seed(7)
    buf = [0.0] * 0  # 先算总时长
    total = 0.0
    for bpm, mel in ((JINGLE_BPM, JINGLE), (SILENT_BPM, SILENT)):
        spb = 60.0 / bpm
        total += sum(d for _, d in mel) * spb + 0.6
    buf = [0.0] * int(total * SR)

    def section(bpm, mel, bass, with_jingle=False):
        nonlocal buf
        spb = 60.0 / bpm
        t = 0.0
        for i, (n, d) in enumerate(mel):
            add_note(buf, int(t * SR), d * spb * 1.05, freq(n), amp=0.52, decay=3.0)
            if with_jingle:
                add_jingle(buf, int(t * SR), 0.12)
            t += d * spb
        # 低音：按小节铺（每 3 拍或 4 拍一个）
        bar = 4 * spb
        nbars = int(t / bar) + 1
        for b in range(nbars):
            root = bass[b % len(bass)]
            add_note(buf, int(b * bar * SR), bar * 0.95, freq(root), amp=0.16, decay=1.6, bell=False)
        return t + 0.6

    off = 0.0
    off += section(JINGLE_BPM, JINGLE, BASS_JINGLE, with_jingle=True)
    section(SILENT_BPM, SILENT, BASS_SILENT, with_jingle=False)

    # 回声/混响感（简单梳状）
    d = int(0.19 * SR)
    for i in range(d, len(buf)):
        buf[i] += buf[i - d] * 0.22

    peak = max(1e-9, max(abs(x) for x in buf))
    scale = 0.86 / peak
    return [x * scale for x in buf]

def write(path_wav, samples):
    with wave.open(path_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        frames = bytearray()
        for x in samples:
            v = int(max(-1.0, min(1.0, x)) * 32767)
            frames += struct.pack("<h", v)
        w.writeframes(bytes(frames))

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    wav = os.path.join(OUT_DIR, "christmas.wav")
    mp3 = os.path.join(OUT_DIR, "christmas.mp3")
    samples = render()
    write(wav, samples)
    print("wav: %.1fs, %.1f MB" % (len(samples) / SR, os.path.getsize(wav) / 1048576))
    ffmpeg = os.environ.get("FFMPEG") or "ffmpeg"
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "96k", "-ac", "1", mp3]
    try:
        subprocess.run(cmd, check=True)
    except Exception as e:
        print("ffmpeg failed:", e); sys.exit(1)
    os.remove(wav)
    print("mp3: %.0f KB -> %s" % (os.path.getsize(mp3) / 1024, mp3))

if __name__ == "__main__":
    main()
