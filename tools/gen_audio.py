"""v34 音效补齐：脚步三种、门轴、翻页、潮水、递东西、交卷对/错、炉火循环。

全部用 numpy 现算，22050Hz 单声道 16bit，写进 assets/audio/。
风格跟已有的 wav 一致：短、软、不刺耳；脚步是闷的木头/石头的"嗒"。
"""
import os
import wave

import numpy as np

SR = 22050
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "audio")
rng = np.random.default_rng(20261217)


def save(name, x, peak=0.85):
    x = np.asarray(x, dtype=np.float64)
    m = np.max(np.abs(x)) or 1.0
    x = x / m * peak
    # 两头各收 3ms，避免咔哒
    n = int(SR * 0.003)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", name, round(len(x) / SR, 2), "s")


def lowpass(x, k):
    """一阶低通，k 越大越闷。"""
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += (v - acc) * k
        y[i] = acc
    return y


def env(n, a=0.002, d=0.08):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / a) * np.exp(-t / d)


def step(seed, wood=True):
    n = int(SR * 0.10)
    r = np.random.default_rng(seed)
    x = r.normal(0, 1, n)
    x = lowpass(x, 0.22 if wood else 0.35)
    body = np.sin(2 * np.pi * (95 if wood else 140) * np.arange(n) / SR) * np.exp(-np.arange(n) / (SR * 0.02))
    return x * env(n, 0.001, 0.022) + body * 0.6


def door():
    n = int(SR * 0.55)
    t = np.arange(n) / SR
    f = 190 + 60 * np.sin(2 * np.pi * 2.2 * t)
    saw = 2 * ((t * f) % 1.0) - 1
    creak = lowpass(saw, 0.12) * np.exp(-((t - 0.28) ** 2) / 0.02)
    knock = np.sin(2 * np.pi * 70 * t) * np.exp(-t / 0.03)
    return creak * 0.8 + knock * 0.5


def page():
    n = int(SR * 0.22)
    r = np.random.default_rng(7)
    x = lowpass(r.normal(0, 1, n), 0.55) - lowpass(r.normal(0, 1, n), 0.08)
    t = np.arange(n) / SR
    return x * np.sin(np.pi * t / t[-1]) ** 2


def tide():
    n = int(SR * 1.6)
    r = np.random.default_rng(11)
    x = lowpass(r.normal(0, 1, n), 0.09)
    t = np.arange(n) / SR
    return x * np.sin(np.pi * t / t[-1]) ** 1.5


def give():
    n = int(SR * 0.26)
    t = np.arange(n) / SR
    a = np.sin(2 * np.pi * 660 * t) * np.exp(-t / 0.05)
    b = np.sin(2 * np.pi * 990 * t) * np.exp(-np.maximum(0, t - 0.09) / 0.06) * (t > 0.09)
    return a + b * 0.8


def ok():
    n = int(SR * 0.5)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for i, (f, st) in enumerate([(523, 0.0), (659, 0.07), (784, 0.14)]):
        m = t >= st
        x += m * np.sin(2 * np.pi * f * (t - st)) * np.exp(-(t - st) / 0.14)
    return x


def bad():
    n = int(SR * 0.45)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 196 * t) * np.exp(-t / 0.12) + 0.7 * np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.12)
    return x


def fire():
    """炉火循环：低频底噪 + 随机噼啪，首尾各叠一小段保证循环不跳。"""
    n = int(SR * 3.0)
    r = np.random.default_rng(23)
    base = lowpass(r.normal(0, 1, n), 0.05) * 0.6
    x = base.copy()
    for _ in range(26):
        at = int(r.integers(0, n - 2000))
        ln = int(r.integers(300, 1400))
        pop = r.normal(0, 1, ln) * np.exp(-np.arange(ln) / (ln * 0.18))
        x[at:at + ln] += pop * r.uniform(0.4, 1.0)
    k = int(SR * 0.15)
    x[:k] = x[:k] * np.linspace(0, 1, k) + x[-k:] * np.linspace(1, 0, k)
    return x


def wind():
    n = int(SR * 4.0)
    r = np.random.default_rng(31)
    x = lowpass(r.normal(0, 1, n), 0.03)
    t = np.arange(n) / SR
    return x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for i in range(3):
        save(f"step{i + 1}", step(100 + i, wood=(i != 2)), 0.7)
    save("door", door(), 0.6)
    save("page", page(), 0.5)
    save("tide", tide(), 0.6)
    save("give", give(), 0.6)
    save("quiz_ok", ok(), 0.6)
    save("quiz_bad", bad(), 0.6)
    save("fire_loop", fire(), 0.5)
    save("wind_loop", wind(), 0.5)
