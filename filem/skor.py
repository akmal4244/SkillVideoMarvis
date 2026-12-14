"""Skor filem asal: sintesis penuh, tiada sampel dan tiada fail orang lain.

gubah(bahagian, tempoh, fail) -> WAV 48 kHz stereo.
bahagian = [{"a": 0, "b": 12, "mood": "prolog"}, ...]
Mood: prolog, bina, epik, tenang, klimaks, kredit, tamat. 120 BPM, satu bar = 2 saat.
"""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
N = 0
R = np.random.default_rng(5)
BUS = {}
MOOD = ('prolog', 'bina', 'epik', 'tenang', 'klimaks', 'kredit', 'tamat')


def sedia(tempoh, benih=5):
    global N, R, BUS
    N = int(round(tempoh * SR)) + 4 * SR
    R = np.random.default_rng(benih)
    BUS = {k: np.zeros((N, 2), np.float32) for k in ('tali', 'brass', 'dram', 'gong', 'petik', 'sub')}


# ---------- instrumen ----------
hz=lambda m:440*2**((m-69)/12)
def nm(s): 
    n={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[s[0]];i=1
    if s[1] in '#b': n+=1 if s[1]=='#' else -1;i=2
    return n+12*(int(s[i:])+1)
def tap(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x,axis=0)
def put(b,t,x,v=1,pan=0):
    i=int(t*SR)
    if i>=N or i<0: return
    if x.ndim==1:
        a=(pan+1)*np.pi/4;x=np.stack([x*np.cos(a),x*np.sin(a)],1)
    x=x[:N-i];BUS[b][i:i+len(x)]+=(x*v).astype(np.float32)
_J={}
def jad(f,tilt,form=()):
    k=(round(f,1),tilt,form)
    if k not in _J:
        h=np.arange(1,max(2,int(min(90,15000/f)))+1);a=h**-float(tilt)
        for c,w,g in form: a=a*(1+g*np.exp(-((h*f-c)/w)**2))
        p=R.uniform(0,6.28,len(h)) if len(h)>1 else [0];th=np.arange(4096)/4096*2*np.pi;_J[k]=(np.sin(np.outer(th,h)+0*np.array(p))@a).astype(np.float32);_J[k]/=np.abs(_J[k]).max()
    return _J[k]
def osc(tab,f,n,ph=None):
    p=(np.cumsum(np.broadcast_to(f,(n,)))/SR+(R.random() if ph is None else ph))%1*4096;i=p.astype(int)&4095;d=p-np.floor(p);return tab[i]*(1-d)+tab[(i+1)&4095]*d
def env(n,a,r,d=None):
    t=np.arange(n)/SR;e=np.clip(t/a,0,1)**.8;L=n/SR;return e*np.clip((L-t)/r,0,1)**1.4
BODY=((450,180,.8),(1100,350,.6),(2700,700,.5))
def tali(t,m,d,v=1,a=.22,pan=0,n_=7,til=1.05):      # string panjang
    n=int((d+.35)*SR);f=hz(m);x=np.zeros((n,2));tab=jad(f,til,BODY);tt=np.arange(n)/SR
    for k in range(n_):
        vib=1+.0032*np.clip(tt*2-.2,0,1)*np.sin(2*np.pi*(5.1+R.uniform(-.4,.5))*tt+R.uniform(0,6));s=osc(tab,f*2**(R.normal(0,6)/1200)*vib,n);p=np.clip(pan+R.uniform(-.5,.5),-1,1);c=(p+1)*np.pi/4;x[:,0]+=s*np.cos(c);x[:,1]+=s*np.sin(c)
    put('tali',t,x*env(n,a,.4)[:,None]/n_**.5,v*.16)
def stak(t,m,v=1,pan=0,d=.2):                        # string pendek (ostinato)
    n=int(.34*SR);f=hz(m);tt=np.arange(n)/SR;tab=jad(f,.9,BODY);x=sum(osc(tab,f*2**(R.normal(0,7)/1200),n) for _ in range(5))/2.2
    e=np.clip(tt/.006,0,1)*np.exp(-tt/d*2.1);b=tap(R.normal(0,1,n),1800,6000)*np.exp(-tt/.02)*.25;put('tali',t+R.normal(0,.003),(x*e+b)*np.clip((n/SR-tt)/.05,0,1),v*.3,pan)
def brass(t,m,d,v=1,pan=0,cer=1.0,a=.07):
    n=int((d+.2)*SR);f=hz(m);tt=np.arange(n)/SR;g=jad(f,2.1,((500,300,1),));c=jad(f,.95,((900,500,1.2),(1700,600,.8)));x=np.zeros((n,2))
    e=env(n,a,.22)*(.72+.28*np.clip(tt/max(.2,d*.8),0,1)+.35*np.exp(-tt/.12));bl=np.clip(e*v*cer*.75,0,1)
    for k in range(4):
        ff=f*2**(R.normal(0,5)/1200)*(1-.02*np.exp(-tt/.03))*(1+.0025*np.clip(tt-.4,0,1)*np.sin(2*np.pi*5*tt+k));ph=R.random();s=osc(g,ff,n,ph)*(1-bl)+osc(c,ff,n,ph)*bl;p=np.clip(pan+(k-1.5)*.22,-1,1);q=(p+1)*np.pi/4;x[:,0]+=s*np.cos(q);x[:,1]+=s*np.sin(q)
    put('brass',t,x*e[:,None]/2,v*.3)
def braam(t,m,d=2.4,v=1):
    n=int(d*SR);tt=np.arange(n)/SR;x=np.zeros((n,2))
    for mm,g in((m,1),(m+12,.8),(m+19,.35),(m-12,.9)):
        for k in range(4):
            s=osc(jad(hz(mm),.8),hz(mm)*2**(R.normal(0,11)/1200),n)*g;p=R.uniform(-.8,.8);q=(p+1)*np.pi/4;x[:,0]+=s*np.cos(q);x[:,1]+=s*np.sin(q)
    x=np.tanh(x*.7);x=tap(x,hi=2600)*.7+tap(x,hi=700)*.5;e=np.clip(tt/.03,0,1)*np.exp(-tt/(d*.38))*np.clip((d-tt)/.3,0,1);put('brass',t,x*e[:,None],v*.5)
def taiko(t,v=1,f=58,pan=0,d=.5):
    n=int(1.5*SR);tt=np.arange(n)/SR;x=np.zeros(n)
    for k in range(3):
        o=int(R.uniform(0,.009)*SR);ff=f*R.uniform(.96,1.05);y=np.zeros(n)
        for r,g,dd in((1,1,1),(1.59,.5,.55),(2.14,.32,.4),(2.65,.2,.3)): y+=g*np.sin(2*np.pi*np.cumsum(ff*r*(1+.9*np.exp(-tt/.022)))/SR)*np.exp(-tt/(d*dd))
        y+=tap(R.normal(0,1,n),300,2600)*np.exp(-tt/.022)*.8;x[o:]+=y[:n-o]
    put('dram',t,np.tanh(x*.55),v*.62,pan)
def rebana(t,v=1,pan=0,f=190,jing=.5):
    n=int(.5*SR);tt=np.arange(n)/SR;y=np.sin(2*np.pi*np.cumsum(f*(1+.35*np.exp(-tt/.012)))/SR)*np.exp(-tt/.09)+.5*np.sin(2*np.pi*f*1.7*tt)*np.exp(-tt/.05)+tap(R.normal(0,1,n),900,5000)*np.exp(-tt/.014)*.7+jing*tap(R.normal(0,1,n),lo=7000)*np.exp(-tt/.07)*.28;put('dram',t+R.normal(0,.003),y,v*.3,pan)
def gong(t,v=1,f=58,d=7):
    n=int(d*SR);tt=np.arange(n)/SR;x=np.zeros((n,2))
    for r,g,dd in((1,1,1),(1.004,.8,1),(1.51,.35,.6),(2.02,.5,.55),(2.76,.3,.35),(3.4,.22,.25),(4.1,.2,.2),(5.43,.15,.14),(6.8,.1,.1)):
        for c in(0,1): x[:,c]+=g*np.sin(2*np.pi*f*r*(1+c*.0012)*tt+R.uniform(0,6))*np.exp(-tt/(d*.36*dd))*np.clip(tt/(.004+.03*(r>2)),0,1)
    put('gong',t,x*np.clip((d-tt)/.4,0,1)[:,None],v*.3)
def bonang(t,m,v=1,pan=0):
    n=int(1.6*SR);tt=np.arange(n)/SR;f=hz(m);y=sum(g*np.sin(2*np.pi*f*r*tt)*np.exp(-tt/dd) for r,g,dd in((1,1,.5),(1.006,.6,.55),(2.74,.35,.16),(5.2,.2,.07)))*np.clip(tt/.002,0,1);put('gong',t,y,v*.13,pan)
def simbal(t,d=1.8,v=1,naik=False):
    n=int(d*SR);tt=np.arange(n)/SR;e=(tt/d)**2.6*np.clip((d-tt)/.02,0,1) if naik else np.clip(tt/.002,0,1)*np.exp(-tt/(d*.28));x=np.stack([tap(R.normal(0,1,n),lo=3800) for _ in(0,1)],1);put('dram',t,x*e[:,None],v*.13)
def gitar(t,m,v=1,pan=0,d=2.2):
    f=hz(m);L=int(SR/f);n=int(d*SR);b=tap(R.normal(0,1,L*2),hi=5200)[L:];y=np.empty(n);y[:L]=b[:L]/np.abs(b).max();fr=SR/f-L
    for i in range(L,n,L):
        e=min(n,i+L);p=y[i-L:e-L];q=np.roll(y[max(0,i-L):i],1)[:e-i];y[i:e]=.996*(.5+.5*(1-fr)*.6)*p+.996*(1-(.5+.5*(1-fr)*.6))*q
    tt=np.arange(n)/SR;y*=np.clip((d-tt)/.3,0,1);y=y+.5*tap(y,90,260);put('petik',t+R.normal(0,.004),y,v*.3,pan)
def suling(t,m,d,v=1,pan=.1,grace=None):
    n=int((d+.12)*SR);tt=np.arange(n)/SR;f=np.full(n,hz(m))
    if grace is not None: f=f*(1+(hz(grace)/hz(m)-1)*np.exp(-(tt/.06)**4))
    vib=1+.006*np.clip(tt*1.6-.35,0,1)*np.sin(2*np.pi*5.2*tt);ph=2*np.pi*np.cumsum(f*vib)/SR;e=env(n,.06,.14);y=np.sin(ph)+.28*np.sin(2*ph)+.12*np.sin(3*ph)+.04*np.sin(4*ph);br=tap(R.normal(0,1,n),hz(m)*.9,min(11000,hz(m)*5));put('petik',t,(y+.16*br*(1+2*np.exp(-tt/.05)))*e,v*.17,pan)
def piano(t,m,v=1,pan=0,d=4):
    n=int(d*SR);tt=np.arange(n)/SR;f=hz(m);y=np.zeros(n)
    for h in range(1,int(min(22,9000/f))+1):
        fh=f*h*np.sqrt(1+.00035*h*h);y+=h**(-1.35-.5*(1-v))*(np.sin(2*np.pi*fh*tt)+.7*np.sin(2*np.pi*fh*1.0007*tt+1))*(.75*np.exp(-tt*(1.1+.5*h)*(f/260)**.5)+.25*np.exp(-tt*.5*(f/260)**.4))
    y*=np.clip(tt/.003,0,1)*np.clip((d-tt)/.5,0,1);y+=tap(R.normal(0,1,n),200,1800)*np.exp(-tt/.012)*.15;put('petik',t,y,v*.2,pan)
def koir(t,m,d,v=1):
    n=int((d+.5)*SR);tt=np.arange(n)/SR;f=hz(m);x=np.zeros((n,2));tab=jad(f,1.25,((620,130,5),(1080,160,4),(2500,300,2)))
    for k in range(8):
        s=osc(tab,f*2**(R.normal(0,10)/1200)*(1+.005*np.sin(2*np.pi*R.uniform(4.4,5.8)*tt+k)),n);p=R.uniform(-.9,.9);q=(p+1)*np.pi/4;x[:,0]+=s*np.cos(q);x[:,1]+=s*np.sin(q)
    put('tali',t,x*env(n,.35,.5)[:,None]/3,v*.13)
def dentum(t,v=1,d=2.6):
    n=int(d*SR);tt=np.arange(n)/SR;put('sub',t,np.tanh(1.5*np.sin(2*np.pi*np.cumsum(34+46*np.exp(-tt/.09))/SR)*np.exp(-tt/(d*.3)))+tap(R.normal(0,1,n),hi=500)*np.exp(-tt/.07)*.9,v*.62)
def naik(t,d,v=1):
    n=int(d*SR);tt=np.arange(n)/SR;x=np.stack([tap(R.normal(0,1,n),500,6000) for _ in(0,1)],1)*((tt/d)**3)[:,None];y=osc(jad(146,1),146.8*2**(tt/d),n)*(tt/d)**3*.35;put('dram',t,(x*.25+y[:,None]*.5)*np.clip((d-tt)/.015,0,1)[:,None],v*.5)

# ---------- gubahan ----------
B = 2.0  # satu bar
MINOR = ['Dm', 'Bb', 'Gm', 'A', 'Dm', 'F', 'C', 'A']
MAJOR = ['D', 'G', 'Bm', 'A', 'D', 'Bm', 'G', 'A']
TERANG = ['F', 'Dm', 'Bb', 'C']
K={'Dm':('D','F','A'),'Bb':('Bb','D','F'),'F':('F','A','C'),'C':('C','E','G'),'Gm':('G','Bb','D'),'A':('A','C#','E'),'D':('D','F#','A'),'Bm':('B','D','F#'),'G':('G','B','D')}
def nada(c,lo): # nota akord >= lo
    o=[]
    for s in K[c]:
        m=nm(s+'0')
        while m<lo: m+=12
        o.append(m)
    return sorted(o)
def akar(c,okt): return nm(K[c][0]+str(okt))
# (bar, rentak, darjah skala, panjang rentak). Tukar baris ini untuk tema sendiri.
TEMA = [(0, 0, 0, 1), (0, 1, 2, 1), (0, 2, 4, 2), (1, 0, 5, 1.5), (1, 1.5, 4, .5), (1, 2, 2, 2),
        (2, 0, 3, 1), (2, 1, 4, 1), (2, 2, 6, 2), (3, 0, 4, 3), (3, 3, 1, 1)]
SKALA = {'minor': (0, 2, 3, 5, 7, 8, 10), 'major': (0, 2, 4, 5, 7, 9, 11)}


def tema(t0, had, ins, v, skala, asas=62):
    for b, r, d, l in TEMA:
        t = t0 + b * B + r * .5
        if t + .3 < had:
            ins(t, asas + SKALA[skala][d % 7] + 12 * (d // 7), min(l * .5, had - t), v)


def osti(t, c, v):
    a = akar(c, 3)
    q = nada(c, a + 1)
    p = [a, a, a + 12, a, q[0], a, a + 12, a, a, a, a + 12, a, q[1], a, a + 12, q[0]]
    for i, m in enumerate(p):
        stak(t + i * .125, m, v * (1 if i % 4 == 0 else .62), pan=-.35)
        stak(t + i * .125, m - 12, v * (.8 if i % 4 == 0 else .4), pan=.4, d=.24)


def gendang(t, v, penuh):
    for b, g in ((0, 1), (.75, .6), (1.5, .75), (2, .9), (3, .6), (3.5, .8)):
        taiko(t + b * .5, v * g, f=56 if b in (0, 2) else 72, pan=-.2 if b % 1 else .2)
    for i, g in enumerate([.9, .25, .4, .25, .7, .25, .55, .3, .8, .25, .45, .3, .7, .4, .6, .5]):
        if penuh or i % 2 == 0:
            rebana(t + i * .125, v * g, pan=.45 if i % 2 else -.45, f=175 if i % 4 == 0 else 235)


def pukulan(t, kuat=1.0):
    dentum(t, 1.2 * kuat, 3.2)
    gong(t, kuat)
    braam(t, 38, 2.6, .75 * kuat)
    simbal(t, 3.2, 1.2 * kuat)


def menaik(t):
    naik(t - 2, 2, 1)
    simbal(t - 1.8, 1.8, 1.2, True)


def bahagian(a, b, mood):
    bar = [a + i * B for i in range(int(np.ceil((b - a) / B - 1e-6)))]
    if mood == 'prolog':
        gong(a, 1.1, f=55, d=8)
        dentum(a, .7)
        for m in (26, 38):
            tali(a, m, b - a, 1.1, a=min(3, (b - a) / 3))
        for k, m in enumerate((57, 62, 65)):
            t = a + (b - a) * (.3 + .2 * k)
            tali(t, m, b - t, .45, a=1.5)
        for k in range(int(b - a)):
            taiko(a + k, .3 + .03 * k, f=50)
            taiko(a + k + .28, .2 + .02 * k, f=50)
        for k, m in enumerate((74, 69, 65, 77)):
            bonang(a + (b - a) * (.2 + .2 * k), m, .8, pan=(-1) ** k * .4)
    elif mood in ('bina', 'epik', 'klimaks'):
        terang = mood == 'klimaks'
        akord, skala = (MAJOR, 'major') if terang else (MINOR, 'minor')
        if mood == 'bina':
            dentum(a, .9)
            gong(a, .8)
        for i, t in enumerate(bar):
            c = akord[i % 8]
            d = min(B, b - t)
            u = i / max(1, len(bar) - 1)
            v = .34 + .3 * u if mood == 'bina' else .95
            osti(t, c, v)
            tali(t, akar(c, 2), d, .6 + .4 * v)
            for m in nada(c, 50):
                tali(t, m, d, .3 + .55 * v)
            if mood == 'bina':
                for k in (0, 3, 6, 8, 11, 14):
                    rebana(t + k * .125, .35 + .3 * u, pan=.4 if k % 2 else -.4, f=180)
                if i % 2 == 0:
                    bonang(t, akar(c, 5), .6)
                    taiko(t, .4 + .3 * u)
            else:
                gendang(t, v, True)
                brass(t, akar(c, 2), d * .95, .72, cer=.8)
                for m in nada(c, 50):
                    koir(t, m + 12, d, .85)
                    brass(t, m, d * .9, .4, pan=-.4)
                for k in range(16):
                    stak(t + k * .125, nada(c, 74)[[0, 1, 2, 1][k % 4]], .4, pan=.5)
                if i and i % 4 == 0:
                    pukulan(t, .75)
        if mood != 'bina':
            for k in range(0, len(bar), 4):
                tema(a + k * B, b, lambda t, m, d, v: (brass(t, m, d, v, pan=.2, cer=1.15), brass(t, m - 12, d, v, pan=-.2), tali(t, m + 12, d, v * .9, a=.06)), 1.05, skala)
    elif mood == 'tenang':
        gong(a, .6, f=73, d=7)
        for i, t in enumerate(bar):
            c = TERANG[i % 4]
            n = nada(c, 52)
            d = min(B, b - t)
            asas = akar(c, 2) + 12 * (akar(c, 2) < 40)
            for k, m in enumerate([asas, n[0], n[1], n[2], n[1], n[2], n[0] + 12, n[2]]):
                gitar(t + k * .25, m, .85 if k % 4 == 0 else .6, pan=-.25 + .07 * k)
            for m in n:
                tali(t, m, d, .28, a=.6)
            tali(t, asas, d, .35, a=.5)
            if i >= 2:
                for k, g in ((0, .4), (3, .2), (4, .32), (6, .25), (7, .2)):
                    rebana(t + k * .25, g, pan=.3, f=160, jing=.3)
        for k in range(0, len(bar), 8):
            tema(a + k * B, b, lambda t, m, d, v: suling(t, m, d, v, grace=m + 2), .7, 'major', asas=65)
    elif mood == 'kredit':
        for i, t in enumerate(bar):
            c = MAJOR[i % 8]
            n = nada(c, 54)
            d = min(B, b - t)
            for k, m in enumerate([akar(c, 3) - 12 * (akar(c, 3) > 50), n[0], n[1], n[2], n[0] + 12, n[2], n[1], n[2]]):
                piano(t + k * .25, m, .6 if k else .8, pan=-.2 + .05 * k, d=3.2)
            for m in n:
                tali(t, m, d, .5, a=.6)
        tema(a, b, lambda t, m, d, v: piano(t, m + 12, v, pan=.1, d=max(1.6, d + 1.2)), .9, 'major')
    elif mood == 'tamat':
        pukulan(a, 1)
        for m in (50, 57, 62, 66, 69):
            brass(a, m, 1.8, .6)
            tali(a, m, min(3, b - a), .6)
    else:
        raise SystemExit(f'Mood tidak dikenali: {mood}. Pilih: {", ".join(MOOD)}')


def dewan(d,gel,s):
    r=np.random.default_rng(s);n=int(d*SR);t=np.arange(n)/SR;o=[]
    for c in(0,1):
        w=r.normal(0,1,n);o.append(tap(w,hi=900)*np.exp(-t*6.9/d)+tap(w,900,4500)*np.exp(-t*6.9/(d*.72))*.8+tap(w,lo=4500)*np.exp(-t*6.9/(d*.36))*gel)
    x=np.stack(o,1);x[:int(.018*SR)]*=np.linspace(0,1,int(.018*SR))[:,None];return x/np.sqrt((x**2).sum(0))


def gubah(senarai, tempoh, fail, benih=5):
    sedia(tempoh, benih)
    lama = None
    for s in senarai:
        if s['mood'] in ('epik', 'klimaks'):
            if s['a'] >= 2:
                menaik(s['a'])
            pukulan(s['a'])
        elif lama in ('epik', 'klimaks') and s['mood'] != 'tamat':
            dentum(s['a'], 1)
            simbal(s['a'], 3.5, .8)
        bahagian(s['a'], s['b'], s['mood'])
        lama = s['mood']
    campur = dict(tali=(.75, .42), brass=(.8, .38), dram=(.9, .22), gong=(.9, .35), petik=(.9, .3), sub=(1, .06))
    gema = dewan(3.0, .5, 3)
    o = np.zeros((N, 2))
    for k, x in BUS.items():
        x = x.astype(np.float64)
        if k != 'sub':
            x = tap(x, lo=28)
        kering, basah = campur[k]
        o += x * kering + np.stack([fftconvolve(x[:, c], gema[:, c])[:N] for c in (0, 1)], 1) * basah
    e = np.sqrt(sosfilt(butter(1, 3, fs=SR, output='sos'), (o ** 2).mean(1)).clip(1e-9))
    o *= np.minimum(1, (.28 / np.maximum(e, 1e-4)) ** .45)[:, None]
    o = np.tanh(o * 1.1 / max(1e-6, np.percentile(np.abs(o), 99.93)))[:int(round(tempoh * SR))]
    n = min(len(o), int(1.6 * SR))
    o[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.3
    wavfile.write(fail, SR, (o * 30000).astype(np.int16))
