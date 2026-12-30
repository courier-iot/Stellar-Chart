#!/usr/bin/env python3
"""Makes the maps of the planets out of NASA's public ones, and draws what they don't have. DATA.md says which are which.

  make_maps.py <folder with NASA's maps> <where to>
"""
import sys, numpy as np
from PIL import Image
src, to = sys.argv[1:3]
rng = np.random.default_rng(77)
def load(n, w=1024): return np.asarray(Image.open(f'{src}/{n}.jpg').convert('RGB').resize((w, w // 2), Image.LANCZOS)).astype(float)
def save(n, a): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'{to}/{n}.jpg', quality=88, subsampling=0)
def calm(a, much): g = a.mean(2, keepdims=True); return g + (a - g) * much
def tone(a, mean, spread=1.0): m = a.reshape(-1, 3).mean(0); return (a - m) * spread + np.array(mean)
def noise(w, h, first=4, octaves=6, fall=.55):
    out = np.zeros((h, w)); amp = 1
    for o in range(octaves):
        n = first * 2 ** o; g = rng.random((n // 2 + 2, n)); g = np.concatenate([g, g[:, :1]], 1)
        y = np.linspace(0, n // 2, h); x = np.arange(w) / w * n
        yi = np.minimum(y.astype(int), n // 2); xi = x.astype(int); fy = (y - yi)[:, None]; fx = x - xi
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[yi][:, xi] * (1 - fx) + g[yi][:, xi + 1] * fx; b = g[np.minimum(yi + 1, n // 2 + 1)][:, xi] * (1 - fx) + g[np.minimum(yi + 1, n // 2 + 1)][:, xi + 1] * fx
        out += amp * (a * (1 - fy) + b * fy); amp *= fall
    return (out - out.min()) / (out.max() - out.min())
def craters(w, h, count, big):
    lat = np.radians(90 - (np.arange(h) + .5) * 180 / h)[:, None]; lon = np.radians((np.arange(w) + .5) * 360 / w)[None]
    P = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.repeat(np.sin(lat), w, 1)], 2)
    out = np.zeros((h, w))
    for _ in range(count):
        v = rng.normal(size=3); v /= np.linalg.norm(v); r = big * rng.random() ** 5 + .012
        d = np.arccos(np.clip(P @ v, -1, 1)) / r
        out += np.where(d < 1, -.35 + .5 * d ** 4, 0) * rng.uniform(.5, 1) + np.where((d >= 1) & (d < 1.6), .25 * (1.6 - d), 0)
    return out
lat = 90 - (np.arange(512) + .5) * 180 / 512; lon = (np.arange(1024) + .5) * 360 / 1024 - 180
LON, LAT = np.meshgrid(lon, lat)
# Earth: a map of heights. Seas darker, ice white, and clouds that are made up.
e = load('Earth (A)'); sea = e[..., 2] > np.maximum(e[..., 0], e[..., 1]) * .98
land = calm(e, .55) * np.array([.86, .84, .72]); water = calm(e, .8) * np.array([.25, .42, .62]) + np.array([2, 10, 26])
e = np.where(sea[..., None], water, land)
ice = (~sea & ((LAT < -61) | ((LAT > 60) & (LON > -58) & (LON < -18)))) | (LAT > 81)
e[ice] = e[ice] * .15 + np.array([205, 212, 220])
c = noise(1024, 512, 6, 7, .6); c = np.clip((c - .60 + .06 * np.cos(np.radians(LAT * 6))) * 3.6, 0, .85)[..., None]
save('earth', e * (1 - c) + 238 * c)
# The Moon: a photo of its near side, laid flat. Craters that are made up on the far side.
m = Image.open(f'{src}/Moon.jpg').convert('RGB'); a = np.asarray(m).astype(float); on = a.mean(2) > 40
ys, xs = np.where(on); cx, cy = (np.percentile(xs, .02) + np.percentile(xs, 99.98)) / 2, (np.percentile(ys, .02) + np.percentile(ys, 99.98)) / 2; R = (np.percentile(xs, 99.98) - np.percentile(xs, .02)) / 2 * .985
X = np.cos(np.radians(LAT)) * np.sin(np.radians(LON)); Y = np.sin(np.radians(LAT)); Z = np.cos(np.radians(LAT)) * np.cos(np.radians(LON))
near = a[np.clip((cy - Y * R).astype(int), 0, a.shape[0] - 1), np.clip((cx + X * R).astype(int), 0, a.shape[1] - 1)]
near = calm(near, .3) * np.array([1.0, .97, .92]); mean = near[Z > .4].mean(0)
far = mean * (.94 + .3 * (noise(1024, 512, 8, 6) - .5) + .32 * craters(1024, 512, 420, .13))[..., None]
w = np.clip((Z - .12) * 5, 0, 1)[..., None]; save('moon', (near * w + far * (1 - w)) * .82)
save('mercury', np.array([142, 132, 122]) * (.95 + .35 * (noise(1024, 512, 8, 6) - .5) + .42 * craters(1024, 512, 520, .12))[..., None])
save('venus', calm(load('Venus'), .7) * np.array([1.0, .95, .8]) + 14)
save('mars', calm(load('Mars'), .85) * np.array([1.05, .86, .8]))
save('jupiter', tone(calm(load('Jupiter', 720), .5), (196, 172, 146), .95))
save('saturn', tone(calm(load('Saturn', 720), .42), (214, 190, 146), .75))
u = np.zeros((360, 720, 3)) + np.array([172, 214, 222]); u *= (1 + .035 * np.cos(np.radians(np.linspace(-90, 90, 360) * 5)))[:, None, None]; save('uranus', u)
save('neptune', tone(calm(load('Neptune', 720), .9), (74, 118, 196), .7))
p = load('Pluto'); save('pluto', calm(p, .7) * .9)
save('triton', np.array([204, 190, 180]) * (.88 + .3 * (noise(1024, 512, 10, 6) - .4))[..., None])
i = load('Jupiter - Io (A)'); hole = i.max(2) < 24; i[hole] = i[~hole].mean(0); save('io', calm(i, .85))
for n, f, col in (('europa', 'Jupiter - Europa', (208, 196, 178)), ('ganymede', 'Jupiter - Ganymede', (150, 140, 128)), ('callisto', 'Jupiter - Callisto', (118, 106, 94)), ('mimas', 'Saturn - Mimas', (176, 174, 172)),
                  ('enceladus', 'Saturn - Enceladus', (226, 230, 234)), ('tethys', 'Saturn - Tethys', (204, 202, 198)), ('dione', 'Saturn - Dione', (184, 182, 178)), ('rhea', 'Saturn - Rhea', (180, 176, 170))):
    g = load(f).mean(2); save(n, np.array(col) * (1 + (g - g.mean()) / 128 * .55)[..., None])
g = load('Saturn - Iapetus').mean(2); save('iapetus', np.array([190, 178, 160]) * (.24 + .8 * g / 255)[..., None])
save('titan', np.array([214, 160, 78]) * (1 + .05 * (noise(720, 360, 3, 3) - .5) + .04 * np.sin(np.radians(np.linspace(90, -90, 360)))[:, None])[..., None])
# The rings of Saturn, from 66,900 to 141,000 km, 2,048 steps: how much they cover, and how bright they are, in percent.
km = np.linspace(66900, 141000, 2048); n1 = np.interp(km, np.linspace(66900, 141000, 1300), rng.random(1300)); n2 = np.interp(km, np.linspace(66900, 141000, 190), rng.random(190)); f = n1 * .5 + n2 * .5
cover = np.zeros(2048); light = np.zeros(2048)
def part(a, b, lo, hi, l0, l1):
    s = (km >= a) & (km < b); t = (km[s] - a) / (b - a); cover[s] = lo + (hi - lo) * (.45 * t + .55 * f[s]); light[s] = l0 + (l1 - l0) * (.5 * t + .5 * n2[s])
part(66900, 74658, .004, .02, 40, 45); part(74658, 92000, .06, .3, 42, 60); part(92000, 99500, .55, .95, 74, 92); part(99500, 117580, .82, 1.0, 88, 100)
part(117580, 122170, .05, .22, 48, 58); part(122170, 136775, .56, .82, 82, 78); part(139980, 140420, .1, .3, 60, 70)
for at, wide in ((133589, 325), (136505, 60), (117680, 300), (77870, 180), (87500, 260)): cover[abs(km - at) < wide / 2 + 18] *= .06
open(f'{to}/rings.txt', 'w').write('\n'.join(f'{round(a*1000)} {round(b*10)}' for a, b in zip(cover, light)) + '\n')
