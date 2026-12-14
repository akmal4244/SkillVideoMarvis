"""Enjin filem SkillVideoMarvis: rakaman asal -> filem pendek 16:9 dan 9:16.

python filem/filem.py demo            sediakan projek contoh (tanpa kunci)
python filem/filem.py suara           suara narator ElevenLabs (kunci anda sendiri)
python filem/filem.py semak           semak fail, masa, dan pertindihan teks
python filem/filem.py uji  [W|T]      helaian bingkai ujian
python filem/filem.py siap [W|T]      render + adun -> projek-filem/siap_16x9.mp4, siap_9x16.mp4
"""
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

try:
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    from scipy.io import wavfile
    from scipy.signal import butter, sosfilt
except ImportError as e:
    sys.exit(f'RALAT: pakej Python tiada ({e.name}). Jalankan: pip install -r filem/requirements.txt')

SINI = Path(__file__).resolve().parent
AKAR = SINI.parent
PROJEK = AKAR / 'projek-filem'
BINA = PROJEK / '.bina'
SR = 48000
PUTIH, KELABU, KUNING = (246, 246, 242), (205, 212, 214), (255, 225, 170)
sys.path.insert(0, str(SINI))
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def henti(m):
    sys.exit('RALAT: ' + m)


def muat_env():
    f = AKAR / '.env'
    if f.exists():
        for b in f.read_text(encoding='utf-8').splitlines():
            m = re.match(r'\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$', b)
            if m and m[2] and not os.environ.get(m[1]):
                os.environ[m[1]] = m[2].strip('\'"')


muat_env()
FFMPEG = os.environ.get('FFMPEG_PATH') or 'ffmpeg'
FFPROBE = re.sub(r'ffmpeg(\.exe)?$', r'ffprobe\1', FFMPEG, flags=re.I)


def ff(*a, **k):
    r = subprocess.run([FFMPEG, '-hide_banner', '-nostdin', '-y', '-v', 'error', *map(str, a)], capture_output=True, **k)
    if r.returncode:
        henti('ffmpeg: ' + r.stderr.decode(errors='replace')[-500:])
    return r.stdout


def fail(rel):
    f = (PROJEK / rel).resolve()
    if PROJEK.resolve() not in f.parents:
        henti(f'Laluan keluar dari projek-filem: {rel}')
    return f


_info = {}


def info(rel):
    if rel not in _info:
        r = subprocess.run([FFPROBE, '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(fail(rel))], capture_output=True)
        if r.returncode:
            henti(f'Fail tidak boleh dibaca: {rel}')
        j = json.loads(r.stdout)
        v = next((s for s in j['streams'] if s['codec_type'] == 'video'), None)
        w, h = (v['width'], v['height']) if v else (0, 0)
        if v and any(abs(int(d.get('rotation', 0))) % 180 == 90 for d in v.get('side_data_list', [])):
            w, h = h, w
        _info[rel] = dict(w=w, h=h, d=float(j['format'].get('duration', 0)), audio=any(s['codec_type'] == 'audio' for s in j['streams']),
                          hdr=bool(v) and v.get('color_transfer') in ('arib-std-b67', 'smpte2084'))
    return _info[rel]


def baca():
    f = PROJEK / 'filem.json'
    if not f.exists():
        henti('projek-filem/filem.json tiada. Jalankan "python filem/filem.py demo" atau salin contoh/filem.json.')
    try:
        p = json.loads(f.read_text(encoding='utf-8'))
    except json.JSONDecodeError as e:
        henti(f'filem.json tidak sah: {e}')
    for k in ('syot', 'teks', 'dialog', 'narator', 'skor', 'hentak'):
        p.setdefault(k, [])
    if not p.get('tempoh') or not p['syot']:
        henti('filem.json perlu "tempoh" dan sekurang-kurangnya satu "syot".')
    p.setdefault('fps', 25)
    p['gaya'] = {'gred': True, 'bijian': True, 'vignet': True, 'nisbah': 2.39, 'aksen': '#ff9628', **p.get('gaya', {})}
    p['syot'].sort(key=lambda s: s['a'])
    for i, s in enumerate(p['syot']):
        s['b'] = p['syot'][i + 1]['a'] if i + 1 < len(p['syot']) else p['tempoh']
    for s in p['skor']:
        s['b'] = min(s['b'], p['tempoh'])
    f = BINA / 'masa.json'
    masa = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    for n in p['narator']:
        n['suara'] = masa.get(n['teks'])
    return p


# ---------- sari kata ----------
def pecah(kata, had=40):
    """[(perkataan, mula, tamat)] -> baris sari kata, patah pada tanda baca atau had aksara."""
    o, k = [], []
    for i, w in enumerate(kata):
        k.append(w)
        t = ' '.join(x[0] for x in k)
        lebih = i + 1 < len(kata) and len(t) + 1 + len(kata[i + 1][0]) > had
        if i + 1 == len(kata) or lebih or (re.search(r'[.!?]$', w[0]) and len(t) > 8):
            o.append((k[0][1], k[-1][2], t))
            k = []
    return o


def sarikata(p):
    o = []
    for n in p['narator']:
        if n['suara']:
            kata = n['suara']['kata']
        else:
            w = n['teks'].split()
            kata = [(x, i * .36, (i + 1) * .36) for i, x in enumerate(w)]
        o += [[n['a'] + a, n['a'] + b, t, 1] for a, b, t in pecah(kata)]
    for d in p['dialog']:
        if d.get('sarikata'):
            o += [[x['a'], x['b'], x['teks'], 0] for x in d['sarikata']]
        elif d.get('teks'):
            w = d['teks'].split()
            u = (d['tamat'] - d['mula']) / len(w)
            o += [[d['a'] + a, d['a'] + b, t, 0] for a, b, t in pecah([(x, i * u, (i + 1) * u) for i, x in enumerate(w)])]
    o.sort()
    for i, s in enumerate(o):   # kekal 0.35 s lagi jika ada ruang, tanpa bertindih
        s[1] = min(s[1] + .35, o[i + 1][0] - .04 if i + 1 < len(o) else p['tempoh'])
    return o


# ---------- pelukis ----------
def licin(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def potong(a, w, h, x=.5, y=.5, z=1.0):
    H, W = a.shape[:2]
    s = max(w / W, h / H) * z
    x0 = np.clip(x * W - w / s / 2, 0, W - w / s)
    y0 = np.clip(y * H - h / s / 2, 0, H - h / s)
    return cv2.warpAffine(a, np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (w, h), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def imej(rel):
    a = cv2.imdecode(np.fromfile(str(fail(rel)), np.uint8), cv2.IMREAD_COLOR)
    if a is None:
        henti(f'Gambar tidak boleh dibaca: {rel}')
    return a


class Klip:
    """Baca klip terus pada fps filem. Rakaman HDR ditukar kepada SDR semula jadi."""

    def __init__(s, rel, mula, fps, laju, sisi):
        i = info(rel)
        k = min(1, sisi / max(1, min(i['w'], i['h'])))
        s.w, s.h = max(2, round(i['w'] * k / 2) * 2), max(2, round(i['h'] * k / 2) * 2)
        vf = [f'setpts=(PTS-STARTPTS)/{laju}', f'fps={fps}', f'scale={s.w}:{s.h}']
        if i['hdr']:
            vf = ['zscale=t=linear:npl=180', 'format=gbrpf32le', 'zscale=p=bt709', 'tonemap=hable:desat=0', 'zscale=t=bt709:m=bt709:r=tv', 'format=yuv420p'] + vf
        s.p = subprocess.Popen([FFMPEG, '-nostdin', '-v', 'error', '-ss', str(mula), '-i', str(fail(rel)), '-vf', ','.join(vf), '-an', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        s.i, s.a = -1, None

    def __call__(s, k):
        n = s.w * s.h * 3
        while s.i < k:
            b = s.p.stdout.read(n)
            if len(b) < n:
                break
            s.a = np.frombuffer(b, np.uint8).reshape(s.h, s.w, 3)
            s.i += 1
        if s.a is None:
            henti('Klip tiada bingkai pada masa yang diminta.')
        return s.a

    def tutup(s):
        s.p.kill()
        s.p.stdout.close()
        s.p.wait()


class Filem:
    def __init__(s, p, fmt):
        s.p, s.fmt, s.fps = p, fmt, p['fps']
        s.W, s.H = (1920, 1080) if fmt == 'W' else (1080, 1920)
        s.PW, s.PH = s.W, s.H
        n = p['gaya']['nisbah']
        if fmt == 'W' and n and n > 16 / 9:
            s.PH = round(s.W / n / 2) * 2
        s.Y0 = (s.H - s.PH) // 2
        x = p['gaya']['aksen'].lstrip('#')
        s.aksen = tuple(int(x[i:i + 2], 16) for i in (0, 2, 4))
        u = np.arange(256) / 255
        S = np.clip(u - .052 * np.sin(2 * np.pi * u), 0, 1)   # lengkung S; bayang sejuk, serlahan hangat
        s.lut = (np.clip(np.stack([S + .022 * (1 - u) ** 2 - .03 * u ** 2, S + .006 * (1 - u) ** 2, S - .014 * (1 - u) ** 2 + .016 * u ** 2], -1), 0, 1)[None] * 255).astype(np.uint8)
        yy, xx = np.mgrid[0:s.PH, 0:s.PW]
        v = 1 - .3 * np.clip(((xx - s.PW / 2) / (s.PW * .62)) ** 2 + ((yy - s.PH / 2) / (s.PH * .68)) ** 2 - .35, 0, 1)
        s.vig = (v * 256).astype(np.uint16)[..., None]
        r = np.random.default_rng(1)
        s.bij = [cv2.GaussianBlur(r.normal(0, 5.2, (s.PH, s.PW)).astype(np.float32), (0, 0), .7).astype(np.int8)[..., None] for _ in range(6)]
        s.hid, s.tk = {}, s.susun_teks()

    # --- syot ---
    def buka(s, i):
        q = s.p['syot'][i]
        if 'klip' in q:
            return Klip(q['klip'], q.get('mula', 0), s.fps, q.get('laju', 1), 1440 if s.fmt == 'W' else 1920 if info(q['klip'])['h'] >= info(q['klip'])['w'] else 1080)
        if 'foto' in q:
            return [imej(f) for f in (q['foto'] if isinstance(q['foto'], list) else [q['foto']])]
        return None

    def latar(s, a):
        k = potong(cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), s.PW // 4, s.PH // 4, z=1.15)
        return (cv2.resize(cv2.GaussianBlur(k, (0, 0), 11), (s.PW, s.PH)) * .42).astype(np.uint8)

    def syot(s, i, k, n):
        q = s.p['syot'][i]
        if i not in s.hid:
            for j in [j for j in s.hid if j < i - 1]:
                x = s.hid.pop(j)
                if isinstance(x, Klip):
                    x.tutup()
            s.hid[i] = s.buka(i)
        h = s.hid[i]
        if h is None:
            return np.zeros((s.PH, s.PW, 3), np.uint8)
        z0, z1 = q.get('zum', (1, 1.04))
        z, x, y = z0 + (z1 - z0) * k / max(1, n), q.get('x', .5), q.get('y', .5)
        if isinstance(h, Klip):
            return s.muat(h(k), x, y, z, q.get('tegak'))
        if len(h) == 1:
            return s.muat(h[0], x, y, z, q.get('tegak'))
        o = s.latar(h[0])                        # beberapa foto: kad muncul satu demi satu
        h = h[:3 if s.fmt == 'W' else 2]
        m = len(h)
        if s.fmt == 'W':
            cw = min(604, (s.PW - 24 * (m + 1)) // m)
            ch = cw * 3 // 4
            letak = [((s.PW - m * cw - (m - 1) * 30) // 2 + j * (cw + 30), (s.PH - ch) // 2) for j in range(m)]
        else:
            cw, ch = 774, 580                    # dua kad di atas zon sari kata (y 1380+)
            letak = [((s.PW - cw) // 2, 120 + j * (ch + 30)) for j in range(m)]
        for j, (a, (cx, cy)) in enumerate(zip(h, letak)):
            u = licin((k - j * 7) / 12)
            if u <= 0:
                continue
            c = potong(a, cw, ch, z=1.1 - .07 * k / max(1, n))
            cv2.rectangle(c, (0, 0), (cw - 1, ch - 1), (235, 235, 235), 9)
            cy += int((1 - u) * 60)
            r = o[cy:cy + ch, cx:cx + cw]
            r[:] = cv2.addWeighted(r, 1 - u, c[:r.shape[0]], u, 0)
        return o

    def muat(s, a, x, y, z, tegak):
        mendatar = a.shape[1] > a.shape[0] * 1.15
        if s.fmt == 'T' and mendatar and tegak != 'penuh':
            o = s.latar(a)
            h = 740
            t = (s.PH - h) // 2 - 30
            o[t:t + h] = potong(a, s.PW, h, x, y, z)
            return o
        if s.fmt == 'W' and a.shape[0] > a.shape[1] * 1.15 and tegak == 'kad':
            o = s.latar(a)
            w = min(s.PW, round(s.PH * a.shape[1] / a.shape[0]))
            t = (s.PW - w) // 2
            o[:, t:t + w] = potong(a, w, s.PH, x, y, z)
            return o
        return potong(a, s.PW, s.PH, x, y, z)

    # --- teks ---
    def fon(s, n, z):
        return ImageFont.truetype(str(SINI / 'fon' / f'BarlowCondensed-{n}.ttf'), z)

    def susun_teks(s):
        """Setiap item: [a, b, baris, pudar_masuk, pudar_keluar, jenis, cache]."""
        T, o, C = s.fmt == 'T', [], s.W // 2
        L, A = KELABU, s.aksen
        for t in s.p['teks']:
            j, b = t.get('jenis', 'tajuk'), [t['baris']] if isinstance(t['baris'], str) else list(t['baris'])
            masuk, keluar = .35, .35
            if j == 'tajuk':                     # condong besar; baris akhir warna aksen
                if T and len(b) == 1 and len(b[0]) > 10 and ' ' in b[0]:
                    b = imbang(b[0])
                z = 250 if T else 220
                y = (s.H - z * .9 * (len(b) - 1)) / 2 + z * .33 - (60 if T else 0)
                baris = [(q, 'BlackItalic', z, y + i * z * .9, A if i == len(b) - 1 and len(b) > 1 else PUTIH, 0, 'c', C) for i, q in enumerate(b)]
                masuk = .08
            elif j == 'pembuka':                 # baris kecil di atas, nama besar di bawah
                z, y = (118, 418) if T else (84, s.Y0 + s.PH - 58)
                baris = [(b[0], 'SemiBold', 42 if T else 32, y - z, L, 8, 'c', C), (b[-1], 'ExtraBold', z, y, PUTIH, 6, 'c', C)]
                masuk = .5
            elif j == 'tempat':                  # nama tempat + masa
                z, y = (108, 370) if T else (78, s.Y0 + s.PH - 96)
                kanan = t.get('letak') == 'kanan'
                w = ('c', C) if T else (('r', s.W - 90) if kanan else ('l', 90))
                baris = [(b[0], 'ExtraBold', z, y, PUTIH, 4, *w)] + [(q, 'SemiBold', 50 if T else 36, y + (70 if T else 50), A, 5, *w) for q in b[1:2]]
            elif j == 'fakta':                   # angka atau fakta besar di atas
                baris = [(b[0], 'BlackItalic', 250 if T else 190, 460 if T else s.Y0 + 200, A, 0, 'c', C)]
                masuk = .06
            elif j == 'kredit':                  # senarai [peranan, nama]
                n = len(b)
                lg = 190 if T else 100
                y = (s.H - lg * (n - 1)) / 2
                baris = []
                for i, (q, r) in enumerate(b):
                    if T:
                        baris += [(q, 'SemiBold', 40, y + i * lg - 50, L, 8, 'c', C), (r, 'ExtraBold', 80, y + i * lg + 30, PUTIH, 3, 'c', C)]
                    else:
                        baris += [(q, 'SemiBold', 38, y + i * lg + 14, L, 5, 'r', C - 30), (r, 'ExtraBold', 52, y + i * lg + 16, PUTIH, 3, 'l', C + 30)]
            else:
                henti(f'Jenis teks tidak dikenali: {j}')
            o.append([t['a'], t['b'], baris, masuk, keluar, j, None])
        z = 62 if T else 46
        y = 1430 if T else (s.Y0 + s.PH + 88 if s.Y0 > 110 else s.H - 70)
        for a, b, t, n in sarikata(s.p):
            f = s.fon('SemiBold', z)
            q = imbang(t) if T and f.getlength(t) > 880 else [t]
            o.append([a, b, [(r, 'SemiBold', z, y + i * int(z * 1.16), KUNING if n else PUTIH, 1, 'c', C) for i, r in enumerate(q)], .1, .1, 'sarikata', None])
        return o

    def lukis(s, baris):
        im, by = Image.new('RGBA', (s.W, s.H)), Image.new('L', (s.W, s.H))
        d, e, kotak = ImageDraw.Draw(im), ImageDraw.Draw(by), []
        for t, n, z, y, w, j, jajar, x in baris:
            f, lebar = s.fon(n, z), lambda f: sum(f.getlength(c) + j for c in t) - j if j else f.getlength(t)
            ruang = s.W * .9 if jajar == 'c' else (s.W - x if jajar == 'l' else x) - 60
            while lebar(f) > ruang and z > 20:
                z -= 2
                f = s.fon(n, z)
            l = lebar(f)
            x0 = {'c': x - l / 2, 'l': x, 'r': x - l}[jajar]
            for q, warna in ((e, 255), (d, w)):
                if not j:
                    q.text((x0, y), t, font=f, anchor='ls', fill=warna)
                else:
                    c0 = x0
                    for c in t:
                        q.text((c0, y), c, font=f, anchor='ls', fill=warna)
                        c0 += f.getlength(c) + j
            kotak.append((x0, y - z * .74, x0 + l, y + z * .2))
        a = np.array(im)
        b = np.minimum(1, cv2.GaussianBlur(np.array(by), (0, 0), 9).astype(np.float32) / 255 * 1.9) * .62
        ys = np.where((b > .01).any(1))[0]
        y0, y1 = int(ys[0]), int(ys[-1]) + 1
        return y0, y1, a[y0:y1, :, 3:].astype(np.float32) / 255, b[y0:y1, :, None], a[y0:y1, :, 2::-1].astype(np.float32), kotak

    def tampal(s, o, t):
        for q in s.tk:
            a, b, baris, masuk, keluar, _, c = q
            if a <= t < b:
                if c is None:
                    c = q[6] = s.lukis(baris)
                u = max(0, min(1, (t - a + .04) / masuk, (b - t) / keluar))
                y0, y1, al, by, w, _ = c
                r = o[y0:y1].astype(np.float32) * (1 - by * u)
                o[y0:y1] = (r * (1 - al * u) + w * (al * u)).astype(np.uint8)
            elif t >= b:
                q[6] = None
        return o

    def rangka(s, f):
        t, S = f / s.fps, s.p['syot']
        i = max((k for k in range(len(S)) if round(S[k]['a'] * s.fps) <= f), default=0)
        q, f0 = S[i], round(S[i]['a'] * s.fps)
        n, k = round(q['b'] * s.fps) - f0, f - f0
        o, cara = s.syot(i, k, n), q.get('masuk', 'potong')
        if cara == 'larut' and i and k < 15:
            p0 = round(S[i - 1]['a'] * s.fps)
            u = licin((k + 1) / 16)
            o = cv2.addWeighted(s.syot(i - 1, f - p0, f0 - p0), 1 - u, o, u, 0)
        elif cara == 'naik' and k < 20:
            o = (o * licin((k + 1) / 20)).astype(np.uint8)
        for h in s.p['hentak']:
            d = t - h
            if 0 <= d < .5:
                o = cv2.convertScaleAbs(potong(o, s.PW, s.PH, z=1 + .07 * np.exp(-d / .13)), alpha=1 + .35 * np.exp(-d / .08))
        g = s.p['gaya']
        if 'klip' in q or 'foto' in q:
            if g['gred']:
                o = cv2.addWeighted(o, .9, cv2.cvtColor(cv2.cvtColor(o, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), .1, 0)
                o = cv2.LUT(o, s.lut)
            if g['vignet']:
                o = ((o.astype(np.uint16) * s.vig) >> 8).astype(np.uint8)
            if g['bijian']:
                o = np.clip(o.astype(np.int16) + s.bij[f % 6], 0, 255).astype(np.uint8)
            if q.get('malap'):
                o = (o * (1 - q['malap'])).astype(np.uint8)
        akhir = s.p['tempoh'] - t
        if akhir < .6:
            o = (o * max(0, akhir / .6)).astype(np.uint8)
        c = np.zeros((s.H, s.W, 3), np.uint8)
        c[s.Y0:s.Y0 + s.PH] = o
        return s.tampal(c, t)


def imbang(t):
    w = t.split()
    if len(w) < 2:
        return [t]
    m = min(range(1, len(w)), key=lambda k: abs(len(' '.join(w[:k])) - len(' '.join(w[k:]))))
    return [' '.join(w[:m]), ' '.join(w[m:])]


# ---------- semakan ----------
def semak(p):
    salah, awas, T = [], [], p['tempoh']
    if p['syot'][0]['a'] != 0:
        salah.append('Syot pertama mesti bermula pada 0.')
    for s in p['syot']:
        for r in [s['klip']] if 'klip' in s else (s['foto'] if isinstance(s.get('foto'), list) else [s['foto']] if 'foto' in s else []):
            if not fail(r).exists():
                salah.append(f"Fail tiada: {r} (syot {s['a']}s)")
            elif 'klip' in s and s.get('mula', 0) + (s['b'] - s['a']) * s.get('laju', 1) > info(r)['d'] + .05:
                salah.append(f"Klip {r} habis sebelum syot {s['a']}-{s['b']}s tamat.")
        if s['b'] - s['a'] < .4:
            awas.append(f"Syot {s['a']}s terlalu pendek ({s['b'] - s['a']:.2f}s).")
    cakap = []
    for d in p['dialog']:
        if not fail(d['klip']).exists():
            salah.append(f"Fail dialog tiada: {d['klip']}")
        elif not info(d['klip'])['audio']:
            salah.append(f"Klip dialog tiada audio: {d['klip']}")
        cakap.append((d['a'], d['a'] + d['tamat'] - d['mula'], 'dialog'))
    for n in p['narator']:
        cakap.append((n['a'], n['a'] + (n['suara']['d'] if n['suara'] else len(n['teks'].split()) * .36), 'narator'))
    cakap.sort()
    for x, y in zip(cakap, cakap[1:]):
        if y[0] < x[1] - .01:
            salah.append(f'Suara bertindih: {x[2]} {x[0]}-{x[1]:.2f}s dengan {y[2]} {y[0]}s')
    if cakap and cakap[-1][1] > T - 1:
        awas.append('Suara tamat kurang 1 saat sebelum filem habis.')
    for s in p['skor']:
        if s['b'] <= s['a']:
            salah.append(f"Skor {s['a']}s: b mesti lebih besar daripada a.")
    if salah:
        return salah, awas
    for fmt in 'WT':
        F = Filem(p, fmt)
        K = [(q[0], q[1], F.lukis(q[2])[5], q[5], q[2][0][0]) for q in F.tk]
        for i, x in enumerate(K):
            if x[1] - x[0] < (1.1 if x[3] != 'sarikata' else .5):
                awas.append(f'{fmt}: teks "{x[4]}" terlalu sekejap ({x[1] - x[0]:.2f}s).')
            if x[1] > T:
                salah.append(f'{fmt}: teks "{x[4]}" melepasi hujung filem.')
            for k in x[2]:
                if k[0] < 20 or k[2] > F.W - 20 or k[1] < 20 or k[3] > F.H - 20:
                    salah.append(f'{fmt}: teks "{x[4]}" terkeluar dari skrin.')
            for y in K[i + 1:]:
                if x[0] < y[1] and y[0] < x[1] and any(a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3] for a in x[2] for b in y[2]):
                    salah.append(f'{fmt}: teks bertindih pada {max(x[0], y[0]):.1f}s: "{x[4]}" dan "{y[4]}"')
    return salah, awas


def lulus(p):
    salah, awas = semak(p)
    for a in dict.fromkeys(awas):
        print('AMARAN:', a)
    for a in dict.fromkeys(salah):
        print('SALAH :', a)
    if salah:
        sys.exit(1)
    print('Semakan lulus: fail ada, suara tidak bertindih, teks tidak bertindih atau terkeluar (16:9 dan 9:16).')


# ---------- suara narator ----------
def suara(p):
    kunci, id_ = os.environ.get('ELEVENLABS_API_KEY'), os.environ.get('ELEVENLABS_VOICE_ID')
    if not p['narator']:
        return print('Tiada narator dalam filem.json.')
    if not kunci or not id_:
        henti('Isi ELEVENLABS_API_KEY dan ELEVENLABS_VOICE_ID dalam .env. Tanpa suara, sari kata narator tetap dipaparkan.')
    model = os.environ.get('ELEVENLABS_MODEL') or 'eleven_multilingual_v2'
    D = BINA / 'suara'
    D.mkdir(parents=True, exist_ok=True)
    f = BINA / 'masa.json'
    masa = {}
    for n in p['narator']:
        h = hashlib.sha1(f"{id_}|{model}|{n['teks']}".encode()).hexdigest()[:16]
        js = D / f'{h}.json'
        if not js.exists():
            r = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{id_}/with-timestamps?output_format=mp3_44100_128', method='POST',
                                       headers={'xi-api-key': kunci, 'content-type': 'application/json'},
                                       data=json.dumps({'text': n['teks'], 'model_id': model, 'voice_settings': {'stability': .5, 'similarity_boost': .85}}).encode())
            try:
                j = json.load(urllib.request.urlopen(r, timeout=120))
            except urllib.error.HTTPError as e:
                henti(f'ElevenLabs {e.code}: {e.read().decode(errors="replace")[:300]}')
            (D / f'{h}.mp3').write_bytes(base64.b64decode(j['audio_base64']))
            A, kata, w = j['alignment'], [], ''
            for c, a, b in zip(A['characters'], A['character_start_times_seconds'], A['character_end_times_seconds']):
                if c.isspace():
                    if w:
                        kata.append((w, m, e))
                    w = ''
                else:
                    m = m if w else a
                    w, e = w + c, b
            if w:
                kata.append((w, m, e))
            js.write_text(json.dumps({'fail': f'{h}.mp3', 'kata': kata, 'd': kata[-1][2] + .1}), encoding='utf-8')
        masa[n['teks']] = json.loads(js.read_text(encoding='utf-8'))
        print(f"{n['a']:7.2f}s  {masa[n['teks']]['d']:.2f}s  {n['teks']}")
    f.write_text(json.dumps(masa, ensure_ascii=False), encoding='utf-8')


# ---------- adunan bunyi ----------
def audio(f, a=0, d=None, af='anull'):
    b = ff('-ss', a, *(['-t', d] if d else []), '-i', f, '-vn', '-af', af, '-ar', SR, '-ac', 2, '-f', 'f32le', '-')
    return np.frombuffer(b, np.float32).reshape(-1, 2).astype(np.float64)


def aras(x):   # RMS separuh bingkai paling kuat: aras pertuturan sebenar, bukan jeda
    m = (x ** 2).mean(1)
    n = len(m) // 2400
    if not n:
        return 1e-6
    e = np.sort(m[:n * 2400].reshape(n, -1).mean(1))[::-1]
    return max(1e-6, float(np.sqrt(e[:max(1, n // 2)].mean())))


def mampat(x, c=.2, r=.35):
    e = np.sqrt(sosfilt(butter(1, 12, fs=SR, output='sos'), (x ** 2).mean(1)).clip(1e-10))
    return x * np.minimum(1, (c / np.maximum(e, 1e-4)) ** (1 - r))[:, None]


def pudar(x, a=.03, b=.08):
    x = x.copy()
    i, j = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    x[:i] *= np.linspace(0, 1, i)[:, None]
    x[len(x) - j:] *= np.linspace(1, 0, j)[:, None]
    return x


def adun(p):
    N = round(p['tempoh'] * SR)
    V, A, M, ada = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2)), np.zeros(N)
    sasar = 10 ** (-17 / 20)

    def letak(B, t, x):
        i = round(t * SR)
        x = x[:max(0, N - i)]
        B[i:i + len(x)] += x
        return i, i + len(x)

    def cakap(t, x):
        x = mampat(x / aras(x) * sasar)
        i, j = letak(V, t, pudar(x / aras(x) * sasar))
        ada[i:j] = 1

    for d in p['dialog']:
        x = audio(fail(d['klip']), d['mula'], d['tamat'] - d['mula'], 'highpass=f=110,afftdn=nr=14:nf=-32:tn=1,equalizer=f=2800:t=q:w=1.2:g=2.5,lowpass=f=12000')
        cakap(d['a'], x.mean(1, keepdims=True) * [1, 1])
    for n in p['narator']:
        if n['suara']:
            cakap(n['a'], audio(BINA / 'suara' / n['suara']['fail'], af='highpass=f=70,equalizer=f=140:t=q:w=1:g=2.5'))
    for s in p['syot']:                           # bunyi asal setiap klip: aras dB, atau null untuk senyap
        g = s.get('bunyi', -26)
        if 'klip' in s and g is not None and s.get('laju', 1) == 1 and info(s['klip'])['audio']:
            x = mampat(audio(fail(s['klip']), s.get('mula', 0), s['b'] - s['a'] + .1, 'highpass=f=50'), .3)
            r = np.sqrt((x ** 2).mean()) if len(x) else 0
            if r > 1e-5:
                letak(A, s['a'], pudar(x / r * 10 ** (g / 20), .05, .1))
    if p.get('muzik'):
        x = audio(fail(p['muzik']['fail']), p['muzik'].get('mula', 0), p['tempoh'])
        letak(M, 0, x / aras(x) * .18)
    elif p['skor']:
        import skor
        f = BINA / ('skor_' + hashlib.sha1(json.dumps([p['skor'], p['tempoh']]).encode()).hexdigest()[:10] + '.wav')
        if not f.exists():
            print('Gubah skor asal...', flush=True)
            skor.gubah(p['skor'], p['tempoh'], str(f))
        letak(M, 0, wavfile.read(f)[1] / 32768 * .82)
    tt = np.arange(N) / SR
    w = int(.12 * SR)                             # muzik turun sedikit awal sebelum suara
    q = np.clip(sosfilt(butter(1, 2.2, fs=SR, output='sos'), np.concatenate([ada[w:], np.zeros(w)])) * 1.15, 0, 1)
    M *= (10 ** (-p.get('muzik_turun', 13) * q / 20))[:, None]
    for r in p.get('muzik_senyap', []):           # [[a, b]]: biar bunyi asal sahaja
        M *= np.interp(tt, [r[0] - .15, r[0], r[1], r[1] + .3], [1, 0, 0, 1])[:, None]
    M *= np.interp(tt, [0, .05, p['tempoh'] - 1.2, p['tempoh']], [0, 1, 1, 0])[:, None]
    O = M + V + A * (1 - .7 * q)[:, None]
    O = np.where(np.abs(O) > .8, np.sign(O) * (.8 + .19 * np.tanh((np.abs(O) - .8) / .19)), O)
    for t, d, j in [(x['a'], x['tamat'] - x['mula'], 'dialog') for x in p['dialog']] + [(x['a'], x['suara']['d'], 'narator') for x in p['narator'] if x['suara']]:
        i, k = int(t * SR), int((t + d) * SR)
        b = 10 * np.log10((V[i:k] ** 2).mean() / max(1e-12, ((M + A * (1 - .7 * q)[:, None])[i:k] ** 2).mean()))
        print(f'{j} {t:.1f}s: suara {b:.1f} dB di atas latar' + ('   AMARAN: terlalu rapat' if b < 4 else ''))
    wavfile.write(BINA / 'campur.wav', SR, (O * 32000).astype(np.int16))
    if not np.abs(O).max() > 1e-4:
        shutil.copy(BINA / 'campur.wav', BINA / 'akhir.wav')
        return
    n = subprocess.run([FFMPEG, '-hide_banner', '-nostdin', '-i', str(BINA / 'campur.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json', '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr
    j = json.loads(n[n.rindex('{'):n.rindex('}') + 1])
    ff('-i', BINA / 'campur.wav', '-af', f"loudnorm=I=-14:TP=-1.5:LRA=20:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", '-ar', SR, '-c:a', 'pcm_s16le', BINA / 'akhir.wav')


# ---------- keluaran ----------
def uji(p, fmt):
    D = PROJEK / 'uji'
    D.mkdir(exist_ok=True)
    masa = sorted({round(min((q[0] + q[1]) / 2, p['tempoh'] - .7), 2) for q in Filem(p, fmt).tk} | {round((s['a'] + s['b']) / 2, 2) for s in p['syot']})
    F, G = Filem(p, fmt), []
    for t in masa:
        a = cv2.resize(F.rangka(int(t * p['fps'])), (640, 360) if fmt == 'W' else (270, 480), interpolation=cv2.INTER_AREA)
        cv2.putText(a, f'{t}s', (8, 20), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 255, 255), 1, cv2.LINE_AA)
        G.append(a)
    n, per = (3, 12) if fmt == 'W' else (7, 14)
    for h in range(0, len(G), per):
        g = G[h:h + per]
        while len(g) % n:
            g.append(np.zeros_like(G[0]))
        f = D / f'{fmt}_{h // per + 1}.jpg'
        cv2.imencode('.jpg', np.vstack([np.hstack(g[i:i + n]) for i in range(0, len(g), n)]))[1].tofile(str(f))
        print('Lihat:', f)


def render(p, fmt):
    F, N = Filem(p, fmt), round(p['tempoh'] * p['fps'])
    sementara, keluar = BINA / f'gambar_{fmt}.mp4', PROJEK / ('siap_16x9.mp4' if fmt == 'W' else 'siap_9x16.mp4')
    e = subprocess.Popen([FFMPEG, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{F.W}x{F.H}', '-r', str(p['fps']), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '24M', '-bufsize', '40M', '-g', str(round(p['fps'] * 2)), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(sementara)], stdin=subprocess.PIPE)
    for f in range(N):
        e.stdin.write(F.rangka(f).tobytes())
        if f % 250 == 0:
            print(f'{fmt} {f}/{N}', flush=True)
    e.stdin.close()
    if e.wait():
        henti('Render gagal.')
    ff('-i', sementara, '-i', BINA / 'akhir.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', keluar)
    print('Siap:', keluar)


def demo():
    if (PROJEK / 'filem.json').exists():
        henti('projek-filem/filem.json sudah ada. Pindahkan projek itu dahulu supaya tidak ditimpa.')
    PROJEK.mkdir(exist_ok=True)
    for i, (a, b, z) in enumerate([('0x0b2233', '0xf08a3c', '1920x1080'), ('0x123c2c', '0xd8e08a', '1080x1920'), ('0x1b1440', '0xd85a6a', '1920x1080')], 1):
        ff('-f', 'lavfi', '-i', f'gradients=s={z}:c0={a}:c1={b}:n=2:speed=0.03:d=9:r=25', '-f', 'lavfi', '-i', f'anoisesrc=d=9:c=brown:r=48000:a=0.2:seed={i}', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', PROJEK / f'klip-{i}.mp4')
    for i, (a, b) in enumerate([('0x0f3d4c', '0x19c3b2'), ('0x402010', '0xffb060'), ('0x1c2a4a', '0x9fb8d9')], 1):
        ff('-f', 'lavfi', '-i', f'gradients=s=1600x1200:c0={a}:c1={b}:n=2:d=1', '-frames:v', 1, '-q:v', 3, PROJEK / f'foto-{i}.jpg')
    shutil.copy(AKAR / 'contoh' / 'filem.json', PROJEK / 'filem.json')
    print('Projek contoh sedia dalam projek-filem/. Seterusnya: python filem/filem.py siap')


if __name__ == '__main__':
    cv2.setNumThreads(4)
    kerja = sys.argv[1] if len(sys.argv) > 1 else ''
    fmt = [a.upper() for a in sys.argv[2:] if a.upper() in ('W', 'T')] or ['W', 'T']
    if kerja not in ('demo', 'suara', 'semak', 'uji', 'siap'):
        sys.exit(__doc__)
    if kerja == 'demo':
        demo()
        sys.exit()
    P = baca()
    BINA.mkdir(parents=True, exist_ok=True)
    if kerja == 'suara':
        suara(P)
    else:
        lulus(P)
        if kerja == 'uji':
            for x in fmt:
                uji(P, x)
        elif kerja == 'siap':
            adun(P)
            for x in fmt:
                render(P, x)
