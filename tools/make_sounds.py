#!/usr/bin/env python3
"""Makes the sounds, out of nothing but numbers.  make_sounds.py <where to>"""
import sys, wave, numpy as np
rate = 22050; rng = np.random.default_rng(5)
def save(n, a): 
    w = wave.open(f'{sys.argv[1]}/{n}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((np.clip(a, -1, 1) * 32000).astype('<i2').tobytes()); w.close()
t = np.arange(rate * 30) / rate; a = np.zeros(len(t))
for k, (f, v) in enumerate(((55, .5), (82.41, .4), (110, .3), (164.81, .2), (220, .12), (246.94, .09), (329.63, .05))):
    a += v * np.sin(2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * (.05 + .013 * k) * t)) * (.6 + .4 * np.sin(2 * np.pi * (.031 + .017 * k) * t + k))
save('ambient', a * .32 * np.clip(t / 6, 0, 1) * np.clip((30 - t) / 7, 0, 1))
n = np.fft.rfft(rng.normal(size=rate * 5)); f = np.fft.rfftfreq(rate * 5, 1 / rate); n *= 1 / (1 + (f / 90) ** 2) * (f > 25)
b = np.fft.irfft(n); b /= abs(b).max(); t = np.arange(len(b)) / rate; save('engine', (b * .8 + .15 * np.sin(2 * np.pi * 48 * t)) * np.clip(t / .8, 0, 1) * np.clip((5 - t) / .9, 0, 1))
