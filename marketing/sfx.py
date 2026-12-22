"""Procedural noir sound-effect beds for the Velvet Alibi promo videos (all sounds synthesized here)."""
import sys, wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(d * SR)) / SR


def env(n, a, d):
    """attack seconds, exponential decay time-constant seconds"""
    x = np.arange(n) / SR
    e = np.exp(-x / d)
    na = max(1, int(a * SR))
    e[:na] *= np.linspace(0, 1, na)
    return e


def lp(x, cutoff):  # one-pole low-pass
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y


def lp_fast(x, cutoff, passes=2):
    # cheap smoothing via moving average approximating low-pass
    k = max(1, int(SR / cutoff / 2))
    ker = np.ones(k) / k
    for _ in range(passes):
        x = np.convolve(x, ker, mode='same')
    return x


def hp_fast(x, cutoff):
    return x - lp_fast(x, cutoff)


def noise(d):
    return rng.standard_normal(int(d * SR))


def click():  # typewriter key
    d = .07
    n = hp_fast(noise(d), 1800) * env(int(d * SR), .0005, .008)
    body = np.sin(2 * np.pi * rng.uniform(900, 1300) * t(d)) * env(int(d * SR), .0005, .012) * .35
    thock = np.sin(2 * np.pi * 180 * t(d)) * env(int(d * SR), .001, .02) * .4
    return (n * .8 + body + thock) * rng.uniform(.6, 1)


def thud(big=1.0):  # stamp / slam
    d = 1.4
    tt = t(d)
    f = 48 + 60 * np.exp(-tt / .05)
    ph = 2 * np.pi * np.cumsum(f) / SR
    low = np.sin(ph) * env(len(tt), .002, .35 * big)
    hit = lp_fast(noise(d), 1200) * env(len(tt), .001, .05) * 2.2
    tail = lp_fast(noise(d), 300) * env(len(tt), .01, .4 * big) * 1.2
    return (low * 1.1 + hit + tail) * big


def whoosh(d=.6, up=True):
    n = noise(d)
    tt = t(d)
    shape = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2
    bright = hp_fast(n, 900) * (tt / d if up else 1 - tt / d)
    dark = lp_fast(n, 700)
    return (bright * .5 + dark * .9) * shape * .5


def paper():  # paper slap on table
    d = .35
    n = noise(d)
    return (hp_fast(n, 1200) * env(len(n), .001, .03) * 1.0 + lp_fast(n, 500) * env(len(n), .001, .06) * 1.2) * .7


def scribble(d=.7):  # marker drawing
    n = hp_fast(noise(d), 2500)
    tt = t(d)
    am = .55 + .45 * np.sin(2 * np.pi * 9 * tt + 2 * np.sin(2 * np.pi * 3 * tt))
    fade = np.minimum(1, np.minimum(tt / .05, (d - tt) / .08))
    return n * am * fade * .25


def shimmer(d=1.2):  # emblem being drawn
    tt = t(d)
    out = np.zeros_like(tt)
    for i, f in enumerate([880, 1320, 1760, 2217]):
        out += np.sin(2 * np.pi * f * (1 + .02 * tt) * tt) * np.sin(np.pi * np.clip((tt - i * .12) / (d - i * .12), 0, 1)) * .12
    return out


def tick():
    d = .08
    return np.sin(2 * np.pi * 2200 * t(d)) * env(int(d * SR), .0005, .01) * .35 + hp_fast(noise(d), 3000) * env(int(d * SR), .0005, .004) * .4


def ding():  # CTA pop
    d = 1.2
    tt = t(d)
    return sum(np.sin(2 * np.pi * f * tt) * a for f, a in [(1568, .5), (2093, .3), (3136, .12)]) * env(len(tt), .002, .25) * .5


def sting(d=3.0):  # minor chord swell for the logo reveal
    tt = t(d)
    out = np.zeros_like(tt)
    for f in [110, 130.81, 164.81, 220, 261.63, 329.63]:
        for det in (-.6, .6):
            out += np.sin(2 * np.pi * (f + det) * tt + rng.uniform(0, 6))
    out *= .06 * np.minimum(1, tt / .15) * np.exp(-tt / 1.4)
    th = thud(.7)[:len(tt)]; out[:len(th)] += th * .5
    return out


def drone(d):
    tt = t(d)
    lfo = .6 + .4 * np.sin(2 * np.pi * .12 * tt)
    out = (np.sin(2 * np.pi * 55 * tt) * .5 + np.sin(2 * np.pi * 82.4 * tt) * .25 + np.sin(2 * np.pi * 110.3 * tt) * .12) * lfo
    out += lp_fast(noise(d), 200, 3) * 1.5
    # slow heartbeat pulse
    beat = np.zeros_like(tt)
    for s in np.arange(.4, d, 1.0):
        for o, g in ((0, 1), (.22, .7)):
            i = int((s + o) * SR)
            k = thud(.25)[: int(.5 * SR)] * g
            beat[i:i + len(k)] += k[: max(0, len(beat) - i)]
    out += beat * .35
    fade = np.minimum(1, np.minimum(tt / 1.0, (d - tt) / 1.2))
    return out * fade * .22


def render(total, events, path):
    buf = np.zeros(int(total * SR) + SR)
    buf[: int(total * SR)] += drone(total)
    for at, snd, gain in events:
        i = int(at * SR)
        s = snd * gain
        buf[i:i + len(s)] += s[: max(0, len(buf) - i)]
    buf = buf[: int(total * SR)]
    buf /= max(1e-9, np.max(np.abs(buf))) / .89
    # end fade
    n = int(.4 * SR); buf[-n:] *= np.linspace(1, 0, n)
    stereo = np.stack([buf, buf], 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((stereo * 32767).astype('<i2').tobytes())


def typing(start, dur, steps):
    return [(start + dur * k / steps + rng.uniform(-.008, .008), click(), .55) for k in range(steps)]


def main_promo():
    ev = []
    ev += typing(.1, 1.3, 28)
    ev += [(1.58, thud(1.2), 1.0)]
    ev += [(3.25, whoosh(.6), .9), (3.55, whoosh(.9), .8), (5.08, thud(.8), .9)]
    ev += [(7.25, whoosh(.6), .8)]
    for s in (7.8, 8.7, 9.6):
        ev += [(s - .1, whoosh(.5, False), .6), (s + .42, paper(), 1.0)]
    ev += [(10.4, scribble(.75), 1.0), (10.98, thud(.6), .8)]
    ev += [(12.25, whoosh(.6), .8)] + [(12.78 + i * .22, tick(), 1.0) for i in range(6)]
    ev += [(16.28, thud(1.0), 1.0), (16.98, thud(1.0), 1.0), (17.68, thud(1.4), 1.1)]
    ev += [(18.85, sting(3.5), 1.0), (20.95, ding(), .8)]
    return 23, ev


def case_video():
    ev = []
    ev += [(.13, thud(.7), .9), (.55, whoosh(.6), .6)]
    ev += [(3.05, whoosh(.6), .8), (3.3, shimmer(1.3), 1.0), (4.4, whoosh(.5), .5)]
    ev += [(6.05, whoosh(.6), .8), (6.72, paper(), 1.1)]
    ev += typing(6.9, 1.6, 22)
    ev += [(9.98, thud(1.3), 1.1), (10.6, tick(), 1.0)]
    ev += [(11.55, sting(2.5), 1.0), (12.75, ding(), .8)]
    return 14, ev



def shorts(kind):
    ev = []
    if kind == 'secret':
        ev += [(.1, whoosh(.5), .5), (1.08, thud(1.1), 1.0), (2.7, whoosh(.6), .7)]
        ev += [(3.02 + i * .15, tick(), 1.0) for i in range(6)]
        ev += [(4.6, shimmer(1.0), .8), (5.58, thud(1.4), 1.1), (6.3, whoosh(.5), .5), (8.3, sting(2.5), 1.0), (9.2, ding(), .8)]
        return 12, ev
    if kind == 'thief':
        ev += [(.2, tick(), 1.0), (.25, whoosh(.5), .5)] + typing(.5, 1.4, 18)
        ev += [(3.28, thud(1.3), 1.1), (4.0, whoosh(.4), .5)]
        ev += [(6.2, tick(), 1.0), (7.1, tick(), 1.0), (8.0, tick(), 1.0), (8.88, thud(1.1), 1.0)]
        ev += [(10.4, sting(2.5), 1.0), (11.3, ding(), .8)]
        return 13, ev
    if kind == 'pq':
        ev += [(.13, thud(.7), .9), (.5, whoosh(.6), .6), (2.6, whoosh(.6), .8), (3.25, paper(), 1.1)]
        ev += typing(3.3, 1.1, 14) + typing(4.6, 1.6, 20) + typing(6.2, .9, 11)
        ev += [(8.35, whoosh(.5), .6), (8.45, thud(.6), .7), (9.4, ding(), .8)]
        return 12, ev
    if kind == 'pa':
        ev += [(.08, thud(.7), .9), (.3, paper(), 1.0), (1.6, scribble(.75), 1.1), (2.28, thud(1.0), 1.0), (2.9, whoosh(.5), .6)]
        ev += [(7.1, sting(2.5), .9), (8.3, ding(), .8)]
        return 10, ev

    def finish(t0):  # end card, timed like endAnim() in shorts.html
        return [(t0 - .1, sting(2.5), 1.0), (t0 + .8, ding(), .8)]
    if kind == 'idea10':
        ev += [(.02, whoosh(.45), .6)] + [(.75 + i * .25, tick(), .6) for i in range(3)]
        ev += [(1.8, scribble(.3), 1.3), (2.7, scribble(.3), 1.3), (3.8, scribble(.3), 1.3), (3.98, thud(1.3), 1.1)]
        return 9, ev + finish(5.9)
    if kind == 'idea21':
        ev += [(.08, tick(), 1.0), (.1, whoosh(.45), .5)] + typing(.4, 1.5, 20)
        ev += [(3.18, thud(1.3), 1.1), (4.35, whoosh(.5), .6)] + [(4.75 + i * .32, tick(), 1.0) for i in range(6)] + [(4.8, shimmer(1.6), .6)]
        return 12, ev + finish(8.9)
    if kind == 'idea26':
        ev += [(.02, whoosh(.45), .6), (1.42, thud(1.1), 1.0), (3.0, whoosh(.5), .6)]
        ev += [(s, tick(), 1.0) for s in (3.45, 4.45, 5.45, 6.45)] + [(7.4, whoosh(.45), .7), (8.02, thud(1.4), 1.1)]
        return 15, ev + finish(11.6)
    if kind == 'idea15':
        ev += [(.02, whoosh(.45), .6), (2.05, whoosh(.45), .6)] + [(3.3 + i * .5, scribble(.27), 1.4) for i in range(3)]
        ev += [(5.2, whoosh(.5), .7), (6.42, whoosh(.3), .5)] + [(6.9 + i * .15, click(), .9) for i in range(4)] + [(7.72, whoosh(.3), .5), (8.0, thud(.8), .8)]
        return 12, ev + finish(9.3)
    if kind == 'idea7':
        ev += [(.28, thud(.7), .8), (.92, thud(1.2), 1.0), (2.8, whoosh(.5), .6)] + [(3.45 + i * .22, tick(), .9) for i in range(6)]
        ev += [(6.25 + i * .22, tick(), .9) for i in range(6)] + [(9.2, whoosh(.5), .6), (9.95, thud(1.4), 1.1)]
        ev += [(s + .25, paper(), 1.1) for s in (13.7, 15.1, 16.5)] + [(18.1, whoosh(.45), .5)] + typing(18.5, 1.8, 20)
        ev += [(21.3, whoosh(.45), .5)] + [(22.3 + i * .28, paper(), .7) for i in range(6)]
        ev += [(25.02, thud(1.4), 1.1), (25.8, whoosh(.5), .6)]
        return 31, ev + finish(27.7)
    if kind == 'idea2':
        ev += [(.1, whoosh(.5), .6), (1.35, tick(), .6), (2.05, tick(), .6), (2.33, click(), 1.0), (2.45, thud(1.5), 1.1)]
        ev += [(5.25, whoosh(.45), .6)] + [(5.95 + i * .2, tick(), .9) for i in range(5)] + [(7.42, thud(.6), .7)]
        return 12, ev + finish(8.9)
    if kind == 'idea25':
        ev += [(.02, whoosh(.45), .6)] + [(s + .05, tick(), 1.0) for s in (.8, 1.5, 2.2)] + [(3.25, thud(.8), .8)]
        ev += [(4.85, whoosh(.45), .6), (5.92, thud(1.4), 1.1)]
        return 10, ev + finish(7.4)


if __name__ == '__main__':
    kind, out = sys.argv[1], sys.argv[2]
    total, ev = main_promo() if kind == 'main' else case_video() if kind == 'case' else shorts(kind)
    render(total, ev, out)
    print('wrote', out)
