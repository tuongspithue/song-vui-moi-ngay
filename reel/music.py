# -*- coding: utf-8 -*-
"""Nhạc nền tự tổng hợp và tiếng đếm giờ dồn dập cho "Tìm emoji khác biệt" (không dùng tệp ngoài, không bản quyền)."""
import numpy as np

SR = 44100


def _t(sec): return np.arange(int(sec * SR)) / SR


def _hz(m): return 440.0 * 2 ** ((m - 69) / 12)


def _add(out, x, at):
    s = int(at * SR)
    if s < 0 or s >= len(out): return
    out[s:s + len(x)] += x[:len(out) - s]


def _pluck(f, dur=0.28, g=0.30):
    tt = _t(dur)
    x = np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt) + 0.18 * np.sin(6 * np.pi * f * tt)
    return x * np.minimum(1, tt / 0.004) * np.exp(-tt * 9) * g


def _bass(f, dur=0.45, g=0.42):
    tt = _t(dur)
    x = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt)
    return x * np.minimum(1, tt / 0.012) * np.exp(-tt * 3.2) * g


def _kick(g=0.55):
    tt = _t(0.2); f = 45 + 110 * np.exp(-tt * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 20) * g


def _hat(rng, g=0.10, dur=0.05):
    tt = _t(dur); n = rng.standard_normal(len(tt)); n = np.diff(n, prepend=0)
    return n * np.exp(-tt * 85) * g


def _clap(rng, g=0.20):
    tt = _t(0.14); n = rng.standard_normal(len(tt)); n = n - np.convolve(n, np.ones(8) / 8, 'same')
    return n * np.exp(-tt * 36) * g


def _pad(notes, dur, g=0.05):
    tt = _t(dur); x = sum(np.sin(2 * np.pi * _hz(m) * tt) + np.sin(2 * np.pi * _hz(m) * 1.004 * tt) for m in notes)
    a = np.minimum(1, tt / 0.25) * np.minimum(1, (dur - tt) / 0.25)
    return x * a * g


def section(sec, bpm, minor=False, key=0, dens=1, clap=False, seed=0):
    """Một đoạn nhạc dài `sec` giây: bass + hợp âm nền + arpeggio + trống. dens: 1 = móc đơn, 2 = móc kép (dồn dập)."""
    rng = np.random.default_rng(seed); n = int(sec * SR); out = np.zeros(n + SR)
    beat = 60.0 / bpm
    prog = [(9, 'm'), (5, 'M'), (0, 'M'), (4, 'M')] if minor else [(0, 'M'), (9, 'm'), (5, 'M'), (7, 'M')]
    b = 0
    while b * beat < sec:
        bar = b // 4; off, q = prog[bar % 4]; root = 60 + key + off; third = root + (3 if q == 'm' else 4); fifth = root + 7
        tones = [root, third, fifth, root + 12]; t = b * beat
        if b % 4 == 0: _add(out, _pad([root - 12, third - 12, fifth - 12], min(4 * beat, sec - t + 0.3)), t)
        _add(out, _bass(_hz(root - 24 if b % 2 == 0 else fifth - 24)), t)
        steps = 4 if dens == 2 else 2
        for h in range(steps):
            note = tones[(b * steps + h) % 4] + (12 if (b % 8 >= 4 and dens == 2) else 0)
            _add(out, _pluck(_hz(note)), t + h * beat / steps)
        _add(out, _kick(), t)
        _add(out, _hat(rng), t + beat / 2)
        if dens == 2: _add(out, _hat(rng, 0.07), t + beat / 4); _add(out, _hat(rng, 0.07), t + 3 * beat / 4)
        if clap and b % 2 == 1: _add(out, _clap(rng), t)
        b += 1
    out = out[:n]; m = np.max(np.abs(out)) or 1.0
    fade = int(0.03 * SR); out[:fade] *= np.linspace(0, 1, fade); out[-fade:] *= np.linspace(1, 0, fade)
    return out / m * 0.9


def odd_bgm(levels, t_end, total, speak, gain=0.20):
    """Nhạc nền theo màn: nhịp nhanh dần, đến màn cuối chuyển sang giọng thứ căng thẳng. Hạ nhỏ khi Mèo/Robot đang nói."""
    out = np.zeros(int(total * SR) + SR)
    plan = [(levels[0]['t0'], levels[1]['t0'], 104, False, 0, 1, False), (levels[1]['t0'], levels[2]['t0'], 112, False, 2, 1, False),
            (levels[2]['t0'], levels[3]['t0'], 122, False, 4, 1, True), (levels[3]['t0'], t_end, 132, True, 0, 2, True),
            (t_end, total, 108, False, 0, 1, False)]
    for k, (a, b, bpm, minor, key, dens, clap) in enumerate(plan):
        x = section(b - a, bpm, minor, key, dens, clap, seed=k)
        if k == len(plan) - 1: x = x * np.linspace(1, 0.2, len(x))
        _add(out, x, a)
    mask = np.zeros(len(out))
    for who in speak:
        for a, b in speak[who]: mask[int(a * SR):int(b * SR)] = 1
    k = int(0.08 * SR); mask = np.convolve(mask, np.ones(k) / k, 'same')
    return (out * (1 - 0.55 * mask) * gain)[:int(total * SR)]


def tuan_bgm(total, speak, gain=0.22):
    """Nhạc nền vui vẻ, thoải mái (giọng trưởng, nhịp vừa) cho Câu hỏi của tuần; hạ nhỏ khi có người nói, vào/ra êm."""
    out = section(total, 114, False, 5, 2, True, seed=7)[:int(total * SR)]
    out = np.concatenate([out, np.zeros(max(0, int(total * SR) - len(out)))])
    n = len(out); fi, fo = int(0.8 * SR), int(1.6 * SR)
    out[:fi] *= np.linspace(0, 1, fi); out[-fo:] *= np.linspace(1, 0, fo)
    mask = np.zeros(n)
    for who in speak:
        for a, b in speak[who]: mask[int(a * SR):int(b * SR)] = 1
    k = int(0.08 * SR); mask = np.convolve(mask, np.ones(k) / k, 'same')
    return out * (1 - 0.55 * mask) * gain


def acc_ticks(sec, final=False):
    """Tiếng đếm dồn dập: tích tắc nhanh dần, tiếng bíp cao dần ở 3 giây cuối. final=True (màn cuối): thêm tiếng tim đập và tiếng vút căng thẳng."""
    out = np.zeros(int(SR * sec)); t, k = 0.15, 0
    while t < sec - 0.08:
        p = t / sec; f = 2200 if k % 2 == 0 else 1500; tt = _t(0.035); g = 0.30 + 0.35 * p
        click = (np.sin(2 * np.pi * f * tt) * 0.7 + np.random.default_rng(k).standard_normal(len(tt)) * 0.3) * np.exp(-tt * 110) * g
        _add(out, click, t); t += 1.0 / (2.0 + 3.2 * p ** 1.6); k += 1
    for i, f in enumerate((880, 988, 1175)):  # 3 giây cuối: bíp mỗi giây, cao dần
        at = sec - 3 + i
        if at > 0.2:
            tt = _t(0.14); _add(out, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 14) * 0.45, at)
    if final:
        at = 0.6
        while at < sec - 0.3:  # tim đập (thùm-thụp), nhanh dần
            for d, g in ((0, 0.55), (0.17, 0.4)):
                tt = _t(0.16); _add(out, np.sin(2 * np.pi * 58 * tt) * np.exp(-tt * 20) * g, at + d)
            at += 1.0 - 0.55 * (at / sec)
        L = min(sec, 4.5); tt = _t(L); f = 200 * (8 ** (tt / L))  # tiếng vút đi lên ở cuối
        riser = (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.random.default_rng(5).standard_normal(len(tt)) * 0.25) * (tt / L) ** 2 * 0.35
        _add(out, riser, sec - L)
    return out * (0.7 if final else 0.8)


def timeup(g=0.5):
    """Hết giờ ở màn cuối: tiếng trượt xuống 'ngao ngán' rồi im."""
    tt = _t(0.7); f = 700 * np.exp(-tt * 2.2)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4) * g
