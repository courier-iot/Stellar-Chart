#!/usr/bin/env python3
"""Makes what Stellar Chart packs, out of public catalogs. See DATA.md for where they are and their licenses.

  make_data.py <folder with the catalogs> <where to>
"""
import csv, json, math, os, re, sys
src, to = sys.argv[1:3]
os.makedirs(to, exist_ok=True)
LY = 3.261563777
rows = list(csv.DictReader(open(f'{src}/HYG-Database/hyg/CURRENT/hygdata_v41.csv')))
greek = dict(zip('Alp Bet Gam Del Eps Zet Eta The Iot Kap Lam Mu Nu Xi Omi Pi Rho Sig Tau Ups Phi Chi Psi Ome'.split(),
    'Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Iota Kappa Lambda Mu Nu Xi Omicron Pi Rho Sigma Tau Upsilon Phi Chi Psi Omega'.split()))
def num(x, d=0.0):
    try: return float(x)
    except (TypeError, ValueError): return d
stars = []
for r in rows:
    d = num(r['dist'])
    if r['id'] != '0' and (d <= 0 or d >= 100000): continue  # no known distance
    r['_d'] = d; r['_m'] = num(r['mag'], 99)
    stars.append(r)
sun = [s for s in stars if s['id'] == '0'][0]
rest = sorted((s for s in stars if s['id'] != '0'), key=lambda s: num(s['absmag'], 99))
# By true brightness, so that whoever wants fewer can stop early.
stars = [sun] + rest
index = {s['id']: i for i, s in enumerate(stars)}
hip = {s['hip']: i for i, s in enumerate(stars) if s['hip']}
con = {}
for f in json.load(open(f'{src}/d3-celestial/data/constellations.json'))['features']:
    con[f['id']] = f['properties']
latin = lambda c: 'Serpens' if c == 'Ser' else con[c]['name'] if c in con else c
gen = lambda c: con[c].get('gen', con[c]['name']) if c in con else c
def bayer(s):
    b = s['bayer'].strip()
    m = re.match(r'([A-Za-z]+)-?(\d*)', b)
    if not m or m[1] not in greek: return ''
    return f"{greek[m[1]]}{(' ' + m[2]) if m[2] else ''} {gen(s['con'])}"
# Positions in thousandths of a light-year, then absolute magnitude and color index in hundredths
with open(f'{to}/stars.txt', 'w') as f:
    for s in stars:
        x, y, z = (0, 0, 0) if s['id'] == '0' else (num(s[k]) * LY for k in 'xyz')
        ci = num(s['ci'], 0.6)
        f.write(f"{round(x*1000)} {round(y*1000)} {round(z*1000)} {round(num(s['absmag'],10)*100)} {round(ci*100)}\n")
names = 0
with open(f'{to}/names.txt', 'w') as f:
    for i, s in enumerate(stars):
        proper = s['proper'].strip(); b = bayer(s) if s['id'] != '0' else ''
        gl = re.sub(r'\s+', ' ', s['gl'].strip()); fl = s['flam'].strip()
        alias = [b] if b else []
        if fl and s['con']: alias.append(f"{fl} {gen(s['con'])}")
        if gl and num(s['_d']) * LY < 100: alias.append(gl.replace('Gl ', 'Gliese ').replace('GJ ', 'Gliese '))
        if s['hd'] and s['_m'] < 8.5 or s['hd'] and gl: alias.append('HD ' + s['hd'])
        if s['hip'] and (s['_m'] < 6.5 or s['_d'] * LY < 60): alias.append('HIP ' + s['hip'])
        if not proper and not alias: continue
        first = proper or alias.pop(0)
        f.write(f"{i}\t{first}\t{'|'.join(alias)}\t{s['spect'].strip()}\t{latin(s['con']) if s['con'] else ''}\n"); names += 1
# ---- constellations: lines from star to star, matched by place in the sky ----
def unit(ra, de):
    ra, de = math.radians(ra), math.radians(de)
    return (math.cos(de)*math.cos(ra), math.cos(de)*math.sin(ra), math.sin(de))
bright = [(i, unit(num(s['ra'])*15, num(s['dec']))) for i, s in enumerate(stars) if s['_m'] < 7.0 and s['id'] != '0']
def nearest(ra, de):
    u = unit(ra, de); best, bi = -2, -1
    for i, v in bright:
        c = u[0]*v[0]+u[1]*v[1]+u[2]*v[2]
        if c > best - 1e-6 and (c > best + 1e-6 or stars[i]['_m'] < stars[bi]['_m']): best, bi = c, i
    return bi, math.degrees(math.acos(min(1, best)))
worst = 0; lines = 0; cache = {}; half = -1
with open(f'{to}/constellations.txt', 'w') as f:
    for c in json.load(open(f'{src}/d3-celestial/data/constellations.lines.json'))['features']:
        out = []
        for line in c['geometry']['coordinates']:
            ids = []
            for p in line:
                k = tuple(p)
                if k not in cache: cache[k] = nearest(*p)
                i, off = cache[k]; worst = max(worst, off)
                if off < 0.5: ids.append(i)
            if len(ids) > 1: out.append(' '.join(map(str, ids))); lines += len(ids) - 1
        name = latin(c['id'])
        if name.startswith('Serpens'):  # it has two parts
            half += 1; name = ['Serpens Caput', 'Serpens Cauda'][half % 2]
        f.write(f"{name}\t{'|'.join(out)}\n")
# ---- planets of other stars ----
sysm = {}
for r in csv.DictReader(open(f'{src}/oec_tables/comma_separated/open_exoplanet_catalogue.txt')):
    if 'Confirmed' not in (r['list'] or ''): continue
    ra, de = r['system_rightascension'], r['system_declination']
    try:
        a = [float(x) for x in ra.split()]; b = de.split(); sg = -1 if b[0].startswith('-') else 1; b = [abs(float(x)) for x in b]
    except ValueError: continue
    if len(a) < 2 or len(b) < 2 or r['name'].startswith('Sun '): continue
    a += [0]; b += [0]
    host = re.sub(r'\s+[a-z]$', '', r['name'])
    sysm.setdefault(host, dict(u=unit((a[0]+a[1]/60+a[2]/3600)*15, sg*(b[0]+b[1]/60+b[2]/3600)), dist=num(r['system_distance']), pl=[]))['pl'].append(r)
byname = {}
for i, s in enumerate(stars):
    for k in ([s['proper'].strip()] if s['proper'].strip() else []) + (['HD ' + s['hd']] if s['hd'] else []) + (['HIP ' + s['hip']] if s['hip'] else []) + ([re.sub(r'\s+', ' ', s['gl']).replace('Gl ', 'Gliese ').replace('GJ ', 'Gliese ')] if s['gl'] else []):
        byname[k] = i
near = [(i, unit(num(s['ra'])*15, num(s['dec']))) for i, s in enumerate(stars) if s['id'] != '0' and s['_d'] < 400]
matched = planets = 0; extra = []; extra_names = []
with open(f'{to}/planets.txt', 'w') as f:
    for host, h in sorted(sysm.items()):
        i = byname.get(host, -1)
        if i < 0 and h['dist'] and h['dist'] < 400:
            u = h['u']; best = None
            for j, v in near:
                c = u[0]*v[0]+u[1]*v[1]+u[2]*v[2]
                if c > math.cos(math.radians(0.02)) and abs(stars[j]['_d'] - h['dist']) < 0.15 * h['dist'] and (best is None or c > best[0]): best = (c, j)
            if best: i = best[1]
        if i < 0:
            # A star that is too faint for the catalog of stars. How bright it is follows from its size and warmth, if those are known.
            r = h['pl'][0]; R, T = num(r['hoststar_radius']), num(r['hoststar_temperature'])
            if not h['dist'] or not R or T < 1500: continue
            X = math.log10(T) - 4  # seen by eye, a cool star is much fainter than all of its light is
            m = 4.74 - 2.5 * math.log10(R * R * (T / 5772) ** 4) - (-8.499*X**4 + 13.421*X**3 - 8.131*X**2 - 3.901*X - 0.438); lo, hi = -0.4, 3.5
            for _ in range(40):  # the color that goes with the warmth
                c = (lo + hi) / 2
                if 4600 * (1 / (0.92 * c + 1.7) + 1 / (0.92 * c + 0.62)) > T: lo = c
                else: hi = c
            i = len(stars) + len(extra); D = h['dist'] * LY * 1000
            extra.append(' '.join(str(round(v * D)) for v in h['u']) + f" {round(m*100)} {round(c*100)}\n")
            extra_names.append(f"{i}\t{host}\t\t~\t\n")
        if i == index.get('0'): continue
        matched += 1
        for p in sorted(h['pl'], key=lambda p: num(p['semimajoraxis'], 1e9) or num(p['period'], 1e9)):
            planets += 1
            f.write('\t'.join([str(i), p['name'], p['semimajoraxis'] or '-', p['period'] or '-', p['mass'] or '-', p['radius'] or '-', p['discoveryyear'] or '-', p['temperature'] or '-']) + '\n')
open(f'{to}/stars.txt', 'a').write(''.join(extra)); open(f'{to}/names.txt', 'a').write(''.join(extra_names))
print(len(extra), 'more stars with planets;', len(stars), 'stars;', names, 'with names;', lines, 'lines, worst match', round(worst, 3), 'degrees;', matched, 'stars with', planets, 'planets')
