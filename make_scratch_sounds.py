"""スクラッチチャンス用のオリジナル効果音を合成して sfx/ に書き出す（外部素材なし）。"""
import math, random, struct, wave, os, subprocess

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")
os.makedirs(OUT, exist_ok=True)
random.seed(7)


def buf(sec):
    return [0.0] * int(SR * sec)


def note(f):  # 音名→周波数
    names = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}
    n = names[f[0]] + (1 if "#" in f else 0) + (int(f[-1]) - 4) * 12
    return 440 * 2 ** (n / 12)


def bell(b, t0, f, dur, amp):  # 鐘のようなキラッとした音
    s = int(t0 * SR)
    for i in range(int(dur * SR)):
        t = i / SR
        env = math.exp(-t * 5.5) * min(1, t * 400)
        v = (math.sin(2 * math.pi * f * t) + 0.45 * math.sin(2 * math.pi * f * 2.76 * t) * math.exp(-t * 9)
             + 0.25 * math.sin(2 * math.pi * f * 5.4 * t) * math.exp(-t * 14))
        if s + i < len(b):
            b[s + i] += amp * env * v


def brass(b, t0, f, dur, amp):  # ラッパ風のファンファーレ音
    s = int(t0 * SR)
    for i in range(int(dur * SR)):
        t = i / SR
        env = min(1, t * 40) * (1 if t < dur - 0.08 else max(0, (dur - t) / 0.08)) * (0.85 + 0.15 * math.sin(2 * math.pi * 5.5 * t))
        v = sum(math.sin(2 * math.pi * f * k * t) / k ** 1.3 for k in range(1, 8))
        if s + i < len(b):
            b[s + i] += amp * env * v


def noise(b, t0, dur, amp, shape="flat", tone=0.0):
    s = int(t0 * SR); prev = 0.0
    for i in range(int(dur * SR)):
        t = i / SR; x = random.uniform(-1, 1)
        prev = prev + (x - prev) * (0.35 + tone)  # 簡単なこもり具合
        if shape == "flat":
            env = min(1, t * 300) * max(0, 1 - t / dur)
        elif shape == "roll":  # 太鼓のロール（細かい粒＋だんだん大きく）
            env = (0.3 + 0.7 * t / dur) * (0.55 + 0.45 * abs(math.sin(math.pi * 28 * t)))
        else:
            env = 1
        if s + i < len(b):
            b[s + i] += amp * env * prev


def sweep(b, t0, f1, f2, dur, amp):  # ヒュイーンと上がる音
    s = int(t0 * SR); ph = 0
    for i in range(int(dur * SR)):
        t = i / SR; f = f1 * (f2 / f1) ** (t / dur); ph += 2 * math.pi * f / SR
        env = math.sin(math.pi * t / dur)
        if s + i < len(b):
            b[s + i] += amp * env * math.sin(ph)


def sparkle(b, t0, dur, amp, n=14, lo=2000, hi=5200):
    for k in range(n):
        bell(b, t0 + random.random() * dur, random.uniform(lo, hi), 0.35, amp * random.uniform(.5, 1))


def save(name, b):
    peak = max(abs(x) for x in b) or 1
    path = os.path.join(OUT, name + ".wav")
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(x / peak * 0.89 * 32767)) for x in b))
    mp3 = path[:-4] + ".mp3"
    subprocess.run(["/opt/homebrew/bin/ffmpeg", "-y", "-loglevel", "error", "-i", path, "-b:a", "96k", mp3], check=True)
    os.remove(path)
    print(name, round(len(b) / SR, 2), "sec")


# 1) チャンス登場：ヒュイーン＋キラキラ上昇アルペジオ
b = buf(1.3)
sweep(b, 0, 300, 1800, 0.45, .5)
for i, n in enumerate(["C5", "E5", "G5", "C6", "E6", "G6"]):
    bell(b, 0.35 + i * 0.07, note(n), 0.8, .45)
sparkle(b, 0.75, 0.4, .15, 8)
save("scr_appear", b)

# 2) 削る音：短いシャッ（3種類を用意して毎回ちがう音に）
for k in range(3):
    b = buf(0.09)
    noise(b, 0, 0.08, .7, "flat", tone=0.25 + k * 0.15)
    save("scr_scratch%d" % (k + 1), b)

# 3) 銅：ポロン♪
b = buf(1.0)
bell(b, 0, note("G5"), 0.9, .5); bell(b, 0.12, note("C6"), 0.9, .55)
save("scr_bronze", b)

# 4) 銀：キラリン♪＋きらめき
b = buf(1.5)
for i, n in enumerate(["E5", "G5", "C6", "E6"]):
    bell(b, i * 0.09, note(n), 1.0, .45)
bell(b, 0.4, note("G6"), 1.0, .4)
sparkle(b, 0.45, 0.6, .14, 10)
save("scr_silver", b)

# 5) 金：ドラムロール→ジャン！のファンファーレ→キラキラ
b = buf(3.0)
noise(b, 0, 0.75, .35, "roll", tone=0.1)
t = 0.78
for f, d in [("C5", .12), ("C5", .12), ("C5", .12), ("G5", .55)]:
    for n2 in ([f] if f != "G5" else ["C5", "E5", "G5"]):
        brass(b, t, note(n2), d, .22)
    t += d + 0.03
for n2 in ["C5", "E5", "G5", "C6"]:
    brass(b, t, note(n2), 0.9, .2)
bell(b, t, note("C7"), 1.2, .3)
sparkle(b, t, 1.2, .16, 18)
save("scr_gold", b)
