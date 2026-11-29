"""Hero v2: painterly mountain lake (440x200, shown at 2x) with bloom, lighting,
reflections and the CRANE sim sweep."""
import math
import random

import numpy as np

CORNER = 6  # pixel-stepped rounded corners, in art pixels

from engine import Layer, mix as hmix, mul, mask_rects, svg_doc, blink, draw_text, line
from paint import (bay, hexa, ramp, band, fbm, fbm1, mix, png_uri, pine_mask, rim, flat, blobs_field, big_pine)
from sprites import (BOAT, DRONE, ROTOR_A, ROTOR_B, ROVER2_A, ROVER2_B, ARM, LAMP, RUN_A, RUN_B, PETAL_A, PETAL_B,
                     BUOY_R, BUOY_G, BALL_Y)

W, H, HZ = 440, 200, 122

PH = {
    'dawn': dict(
        sky=['#33407e', '#5f5f9e', '#a87aa8', '#e8a0a0', '#ffc8a0', '#ffe0b0'],
        sun=(150, 74, 9, '#fff3d0'), glow='#ffc49a', glow_r=60, ldir=-1, moon=None, stars=40,
        haze='#e3a7ae', range=['#4a4a80', '#8a6f9e', '#d89aa6'],
        rock=['#3f3a6a', '#7a5a86', '#d78a8e', '#f3b39c'], snow=['#8f8cc6', '#c9b6e0', '#ffe2dc', '#fff6ee'],
        far=['#4a4a7c', '#7a6890'], forest=['#1f2546', '#3a3a62'], near=['#151a32', '#2a2c4c'],
        rimc='#ffb99a', water=['#c48aa0', '#6a5c94', '#2c2f5e'], wind='#ffd8c0',
        cloud=['#7d6fa6', '#c88cae', '#f6b6aa', '#ffe6c8'], cloud_amt=0.55,
        grass=['#26304a', '#4f5a5e', '#a98a70', '#e8b890'], house_lit=True, lamp=True,
        light=((1.0, 0.88, 0.9), '#ff9f8a', 0.14), runner=False, wash=0.35),
    'day': dict(
        sky=['#2f6fcc', '#4a8ee0', '#6fadec', '#9ccbf4', '#c6e3f8', '#e6f3fb'],
        sun=(372, 26, 8, '#fffbe8'), glow='#fff6d8', glow_r=70, ldir=1, moon=None, stars=0,
        haze='#bcd8ee', range=['#4f6a98', '#7d98c0', '#b4cce6'],
        rock=['#3d4f7c', '#5f7298', '#93a6c6', '#c2cee0'], snow=['#9fb3dc', '#c6d6f0', '#f2f7ff', '#ffffff'],
        far=['#4a7a90', '#6f9cae'], forest=['#1d4a3e', '#2f6a4c'], near=['#123326', '#24523a'],
        rimc='#e9f7b8', water=['#7cc0ea', '#3b88c8', '#1f5c9c'], wind='#e6f6ff',
        cloud=['#9cb6d8', '#cddff2', '#f2f8ff', '#ffffff'], cloud_amt=0.5,
        grass=['#24502e', '#3f7a38', '#7cb44a', '#c4e070'], house_lit=False, lamp=False,
        light=((1, 1, 1), '#ffffff', 0.0), runner=False, wash=0.22),
    'dusk': dict(
        sky=['#251d4c', '#4c2a68', '#8e3a6c', '#d65a5e', '#f6874e', '#ffc068'],
        sun=(372, 84, 10, '#fff0b8'), glow='#ffa45a', glow_r=80, ldir=1, moon=None, stars=18,
        haze='#e48a72', range=['#3a2450', '#7a3a62', '#c8606a'],
        rock=['#35204e', '#6a2c58', '#c85a5a', '#ffa070'], snow=['#7f5c9e', '#c07a9e', '#ffb894', '#ffe2b8'],
        far=['#56305e', '#8a4a66'], forest=['#22142e', '#3e2240'], near=['#150c1e', '#2a1630'],
        rimc='#ffa25a', water=['#f0905c', '#8a3e64', '#2a1a40'], wind='#ffcf90',
        cloud=['#5e3466', '#b44e6a', '#f08a62', '#ffd28a'], cloud_amt=0.6,
        grass=['#1c1424', '#3e2634', '#9a5a46', '#f0a05a'], house_lit=True, lamp=True,
        light=((1.0, 0.8, 0.7), '#ff7a3a', 0.17), runner=False, wash=0.4),
    'night': dict(
        sky=['#04061a', '#080d28', '#0f1838', '#17244a', '#1f3058', '#2a3c64'],
        sun=None, glow='#9fb4ff', glow_r=40, ldir=1, moon=(362, 36, 7, '#f6f2dc'), stars=220,
        haze='#22325a', range=['#0d1430', '#18224a', '#2a3a66'],
        rock=['#0c1230', '#182448', '#2e4070', '#4a5e90'], snow=['#2c3a68', '#4e6496', '#a6b8e4', '#dfe8ff'],
        far=['#111a3a', '#1c2a50'], forest=['#090f26', '#14203e'], near=['#05091a', '#0e1630'],
        rimc='#8fa6e6', water=['#22325e', '#121c3e', '#070c22'], wind='#4a5e9a',
        cloud=['#0c1230', '#18244a', '#2c3c6a', '#5a6ea4'], cloud_amt=0.22,
        grass=['#060c18', '#0f1a2a', '#1e3044', '#3a5470'], house_lit=True, lamp=True,
        light=((0.42, 0.48, 0.72), '#1a2a5a', 0.1), runner=False, wash=0.25),
}

SIM_BG, GRID = '#0a1020', '#14284a'
ENV, WLINE, ROBOT, RFILL = '#3ddc97', '#3a7bff', '#6ef6ff', '#16475a'
LIDAR, BOX_R, BOX_G, BOX_Y = '#ffe36e', '#ff5d73', '#4dff9a', '#ffd84a'
AX_X, AX_Y = '#ff4d4d', '#4dff6a'
AX_O, PEAK, CONTOUR, WCONT, CLOCK = '#5a8cff', '#2a8f6a', '#1f6a55', '#1d3c78', '#4aa8c0'

FUJI = (268, 38)
# CRANE sim-view palettes. 'neon' is the original; the others are minimalist Japanese treatments.
SIM_THEMES = {
    'neon': dict(SIM_BG='#0a1020', GRID='#14284a', ENV='#3ddc97', WLINE='#3a7bff', ROBOT='#6ef6ff', RFILL='#16475a',
                 LIDAR='#ffe36e', BOX_R='#ff5d73', BOX_G='#4dff9a', BOX_Y='#ffd84a', AX_X='#ff4d4d', AX_Y='#4dff6a',
                 AX_O='#5a8cff', PEAK='#2a8f6a', CONTOUR='#1f6a55', WCONT='#1d3c78', CLOCK='#4aa8c0'),
    # sumi-e: ink on washi paper; vermilion (shu) only for what the robot detects
    'sumi': dict(SIM_BG='#efe7d6', GRID='#e4dac5', ENV='#3a3734', WLINE='#7d8796', ROBOT='#1f3550', RFILL='#d9cfbb',
                 LIDAR='#b3a891', BOX_R='#c8402c', BOX_G='#c8402c', BOX_Y='#c8402c', AX_X='#c8402c', AX_Y='#3a3734',
                 AX_O='#1f3550', PEAK='#6b665e', CONTOUR='#cfc4ae', WCONT='#c9cbcc', CLOCK='#8a8276'),
    # aizome: indigo-dyed cloth with sashiko-white stitching and a little persimmon
    'aizome': dict(SIM_BG='#16223a', GRID='#1d2c4a', ENV='#d9d2c0', WLINE='#6f86b8', ROBOT='#f1ead9', RFILL='#26385c',
                   LIDAR='#8ea0c8', BOX_R='#e07a4f', BOX_G='#d9d2c0', BOX_Y='#e0b45a', AX_X='#e07a4f', AX_Y='#d9d2c0',
                   AX_O='#f1ead9', PEAK='#a9b4cc', CONTOUR='#2c3e62', WCONT='#2a3c66', CLOCK='#8ea0c8'),
    # kintsugi: charcoal lacquer with gold seams
    'kintsugi': dict(SIM_BG='#141416', GRID='#1c1c20', ENV='#c9a45a', WLINE='#7a6a48', ROBOT='#f0d79a', RFILL='#2a2620',
                     LIDAR='#8a7a58', BOX_R='#d8604a', BOX_G='#c9a45a', BOX_Y='#f0d79a', AX_X='#d8604a', AX_Y='#c9a45a',
                     AX_O='#f0d79a', PEAK='#9a8048', CONTOUR='#2e2a22', WCONT='#2a2620', CLOCK='#8a7a58'),
}
# tide: matched to the seabed and the quiet-tide cards: seabed navy, aqua linework, blossom detections
SIM_THEMES['tide'] = dict(SIM_BG='#10223c', GRID='#16304f', ENV='#9fd6d2', WLINE='#5f8fb8', ROBOT='#eafcf8', RFILL='#1d3a5a',
                          LIDAR='#6fbcb6', BOX_R='#f2b3c6', BOX_G='#9fd6d2', BOX_Y='#f2b3c6', AX_X='#f2b3c6', AX_Y='#9fd6d2',
                          AX_O='#eafcf8', PEAK='#7fb8b4', CONTOUR='#1c3756', WCONT='#1a3658', CLOCK='#6fbcb6')
SIM_THEME = 'neon'
GRADE = 0.3
LIVE_SIM = 'tide'   # sensor-view palette used for the published hero   # 0..1: a navy grade over the lower lake that ties it to the seabed scene


# RoboBoat livery: o = hull stripe, m = tag on the electronics box, t = the box's bottom trim
BOAT_LIVERIES = {
    'classic': dict(o='#ff7a2f', m='#ff7a2f', t='#3f6aa8'),   # orange stripe under a navy box
    'navy': dict(o='#3f6aa8', m='#eef1f5', t='#3f6aa8'),      # stripe in the box's navy, white tag
    'trim': dict(o='#ff7a2f', m='#ff7a2f', t='#ff7a2f'),      # orange stripe echoed by an orange box trim
    'ink': dict(o='#2d4a7a', m='#ff7a2f', t='#2d4a7a'),       # dark navy stripe and trim, one orange tag
}


def set_livery(name):
    BOAT.pal.update(BOAT_LIVERIES[name])


def set_sim_theme(name):
    """Rebind the sim-view colour globals (and the buoy box colours) to one of SIM_THEMES."""
    global BUOYS, SIM_THEME
    globals().update(SIM_THEMES[name])
    SIM_THEME = name
    BUOYS = [(spr, x, y, {'RED': BOX_R, 'GRN': BOX_G, 'OBS': BOX_Y}[lab], lab) for spr, x, y, _, lab in BUOYS]


BOAT_XY = (116, 137)          # waterline at y=158
DRONES = [(64, 50, 0.0), (196, 72, 0.7)]
BUOYS = [(BUOY_R, 84, 146, BOX_R, 'RED'), (BUOY_G, 100, 166, BOX_G, 'GRN'),
         (BUOY_R, 206, 148, BOX_R, 'RED'), (BUOY_G, 222, 170, BOX_G, 'GRN'),
         (BALL_Y, 172, 184, BOX_Y, 'OBS')]
PIER_Y = 150


_HN = fbm1(W, [23, 9, 4], 101)
_BN = fbm1(H, [17, 7, 3], 103)


def hill_top(x):
    """Grassy terrace: a soft shoulder rising from the water, a knoll, an uneven top."""
    x = int(min(W - 1, max(0, x)))
    if x < 346:
        base = 122 - 18 * (1 - math.cos(math.pi * min(1, (x - 324) / 22))) / 2
    else:
        base = 104 - (x - 346) * 0.02
    knoll = 3.5 * math.exp(-((x - 334) / 6) ** 2)
    return base - knoll + (_HN[x] - 0.5) * (2.5 if x > 346 else 3.5)


def bank_x(y):
    """Shoreline below the terrace: a small cove, a point, and noisy edges."""
    y = int(min(H - 1, max(0, y)))
    t = (y - HZ) / 78
    return (328 - 30 * t ** 1.5 + 7 * math.sin(t * 5.5 + 0.6) * (0.4 + t)
            + (_BN[y] - 0.5) * 6)


def lighter(P):
    m, tc, ta = P['light']

    def f(c):
        return hmix(mul(c, m), tc, ta)
    return f


def paint(phase, seed=4):
    P = PH[phase]
    rng = np.random.default_rng(seed)
    prnd = random.Random(seed)
    b = bay(H, W)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    img = np.zeros((H, W, 3))
    ids = np.zeros((H, W), np.int8)      # 0 sky 1 range 2 fuji 3 forest 4 shore 5 pier 6 house 7 fg 8 water
    emis = np.zeros((H, W))              # bloom source strength
    ecol = np.zeros((H, W, 3))
    ldir = P['ldir']
    light_src = P['sun'] or P['moon']
    lx, ly = light_src[0], light_src[1]

    def emit(mask, col, s=1.0):
        emis[mask] = np.maximum(emis[mask], s)
        ecol[mask] = hexa(col)

    # ---------------- sky
    t = (yy / HZ) ** 0.85
    img[:] = ramp(P['sky'], band(t, 26, b))
    d = np.hypot(xx - lx, (yy - ly) * 1.25)
    g = np.exp(-d / P['glow_r']) * 0.85 + np.exp(-d / (P['glow_r'] * 0.25)) * 0.5
    img = mix(img, hexa(P['glow']), band(np.clip(g, 0, 1) * 0.9, 10, b))
    # stars (and a milky way at night)
    if P['stars']:
        mw = np.zeros((H, W))
        if phase == 'night':
            n = fbm(H, W, [(30, 30), (10, 10), (4, 4)], 21)
            band_d = np.abs((yy - 0.42 * xx - 10)) / 26
            mw = np.clip(1 - band_d, 0, 1) * n
            img = mix(img, hexa('#3a4a86'), band(mw * 0.55, 6, b))
        for _ in range(P['stars']):
            x, y = int(rng.integers(0, W)), int(rng.integers(0, 100))
            if rng.random() < 0.6 + mw[y, x]:
                c = '#ffffff' if rng.random() < 0.7 else '#ffe6b0'
                img[y, x] = mix(img[y, x], hexa(c), 0.55 + 0.45 * rng.random())
    # sun / moon disc
    if P['sun']:
        sx, sy, r, c = P['sun']
        disc_ = np.hypot(xx - sx, yy - sy) <= r
        img[disc_] = hexa(c)
        emit(disc_, c, 1.0)
        halo = (np.hypot(xx - sx, yy - sy) <= r + 3) & ~disc_
        img[halo] = mix(img[halo], hexa(c), 0.5)
        emit(halo, P['glow'], 0.5)
    if P['moon']:
        mx, my, r, c = P['moon']
        md = np.hypot(xx - mx, yy - my)
        disc_ = md <= r
        crater = fbm(H, W, [(3, 3)], 5)
        img[disc_] = mix(hexa(c), hexa('#b8b6a4'), (crater[disc_] > 0.62) * 0.6)
        emit(disc_, c, 0.9)
        halo = (md <= r + 2) & ~disc_
        img[halo] = mix(img[halo], hexa('#8fa0d8'), 0.4)

    # ---------------- clouds: clustered puffs / long streaks, lit from the light source
    if P['cloud_amt']:
        blobs = []
        crng = random.Random(seed + 3)
        if phase == 'day':
            for cx, cy, n in ((78, 44, 12), (190, 22, 9), (318, 60, 8), (412, 36, 9), (236, 88, 6)):
                for _ in range(n):
                    blobs.append((cx + crng.uniform(-30, 30), cy + crng.uniform(-9, 2), crng.uniform(5, 11),
                                  crng.uniform(4, 8), crng.uniform(.5, .9), cy + 5))
        else:
            n_str = {'dawn': 11, 'dusk': 13, 'night': 6}[phase]
            for _ in range(n_str):
                cy = crng.uniform(14, 100)
                cx = crng.uniform(-20, W + 20)
                for _ in range(crng.randint(2, 4)):
                    blobs.append((cx + crng.uniform(-30, 30), cy + crng.uniform(-2, 2), crng.uniform(22, 60),
                                  crng.uniform(2.2, 4.5), crng.uniform(.6, 1.0), None))
        f = blobs_field(H, W, blobs) + (fbm(H, W, [(6, 10), (3, 4)], 7) - 0.5) * 0.25
        cl = (f > 0.5) & (yy < HZ - 6)
        vx, vy = lx - xx, ly - yy
        nv = np.hypot(vx, vy) + 1e-6
        sxs = np.clip(np.round(xx + 4 * vx / nv), 0, W - 1).astype(int)
        sys_ = np.clip(np.round(yy + 4 * vy / nv), 0, H - 1).astype(int)
        lit = 0.45 + (f - f[sys_, sxs]) * 2.2 * -1
        below = np.zeros_like(f); below[:-3] = f[3:]
        lit -= np.clip(f - below, 0, 1) * 1.2
        lit += 0.45 * np.exp(-np.hypot(xx - lx, yy - ly) / 110)
        ccol = ramp(P['cloud'], flat(np.clip(lit, 0, 1), 4))
        img[cl] = ccol[cl]
        ids[cl] = 0

    # ---------------- far range (left and behind)
    ridge = 98 - 26 * fbm1(W, [90, 30, 11, 4], 3) ** 1.2 - np.clip((180 - np.arange(W)) / 180, 0, 1) * 6
    slope = np.gradient(ridge)
    facet = fbm(H, W, [(10, 6), (4, 3)], 13)
    rm = yy >= ridge[None, :]
    sh = 0.5 + np.tanh(-slope * ldir * 1.6)[None, :] * 0.35 + (facet - 0.5) * 0.5
    sh = sh - (yy - ridge[None, :]) / 60
    col = ramp(P['range'], flat(np.clip(sh, 0, 1), 5))
    img[rm] = mix(col, hexa(P['haze']), 0.35)[rm]
    ids[rm] = 1

    # ---------------- the peak
    ax, ay = FUJI
    dx = np.abs(xx - ax)
    prof = ay + 1.1 * np.clip(dx - 6, 0, None) ** 0.83 + (fbm1(W, [8, 3], 17)[None, :] - 0.5) * 1.5
    fm = yy >= prof
    ang = np.arctan2(xx - ax, (yy - ay) + 14)
    gn = fbm(H, W, [(12, 4), (4, 2)], 19)
    streak = np.sin(ang * 46 + gn * 4)
    side = np.tanh((xx - ax) * ldir / 10)
    sh = 0.5 + side * 0.32 + streak * 0.16 - (yy - ay) / 260
    angn = fbm(H, W, [(40, 6), (12, 3)], 29)             # varies gully length per ridge
    snowline = (ay + 20 + 8 * fbm1(W, [16, 6, 2], 23)[None, :]
                + 26 * np.clip(streak, 0, 1) ** 3 * (0.35 + angn) * np.clip(1 - dx / 135, 0, 1)
                - 5 * np.clip(-streak, 0, 1) ** 2)
    patches = (yy < snowline + 14) & (streak > 0.55) & (gn > 0.62)
    snow = fm & ((yy < snowline) | patches)
    rock = fm & ~snow
    rc = ramp(P['rock'], flat(np.clip(sh, 0, 1), 6))
    sc = ramp(P['snow'], flat(np.clip(sh + 0.12, 0, 1), 5))
    hz = np.clip(0.12 + 0.55 * ((yy - ay) / 82) ** 2, 0, 0.75)
    img[rock] = mix(rc, hexa(P['haze']), hz)[rock]
    img[snow] = mix(sc, hexa(P['haze']), hz * 0.6)[snow]
    # sunlit summit rim
    top_edge = fm & ~np.roll(fm, 1, 0)
    lit_edge = top_edge & ((xx - ax) * ldir > -4) & (dx < 46)
    img[lit_edge] = mix(img[lit_edge], hexa(P['rimc']), 0.6)
    ids[fm] = 2

    # ---------------- far forest along the far shore
    trees = []
    x = 0
    while x < W:
        trees.append((x + prnd.uniform(-1, 1), HZ + 1, prnd.uniform(5, 13)))
        x += prnd.uniform(2.5, 5)
    fmask = pine_mask(H, W, trees, prnd) | ((yy >= HZ - 3) & (yy < HZ))
    fr = rim(fmask, ldir)
    fcol = ramp(P['far'], band(np.clip(0.3 + (fbm(H, W, [(3, 3)], 31) - .5), 0, 1), 3, b))
    fcol = mix(fcol, hexa(P['haze']), 0.25)
    img[fmask] = fcol[fmask]
    img[fr] = mix(img[fr], hexa(P['rimc']), 0.18 if phase == 'night' else 0.35)
    ids[fmask] = 3

    # ---------------- right hill + boathouse (above waterline, so it reflects)
    hm = np.zeros((H, W), bool)
    for x in range(322, W):
        hm[int(hill_top(x)):HZ, x] = True
    gn2 = fbm(H, W, [(5, 9), (2, 3)], 41)
    gsh = 0.55 + (gn2 - 0.5) * 0.6 - (yy - 100) / 40 + (0.15 if ldir > 0 else -0.1)
    img[hm] = ramp(P['grass'], flat(np.clip(gsh, 0, 1), 5))[hm]
    he = rim(hm, ldir)
    img[he] = mix(img[he], hexa(P['rimc']), 0.5)
    ids[hm] = 4
    # a few hill pines
    ht = [(334, 115, 13), (328, 119, 9)]
    hp = pine_mask(H, W, ht, prnd)
    hcol = ramp(P['forest'], band(np.clip(0.4 + (fbm(H, W, [(2, 2)], 43) - .5) * .8, 0, 1), 3, b))
    img[hp] = hcol[hp]
    hr = rim(hp, ldir)
    img[hr] = mix(img[hr], hexa(P['rimc']), 0.55)
    ids[hp] = 3
    L = lighter(P)
    # ---- workshop: board-and-batten walls, curved tiled roof, shoji windows, lantern
    hx0, hx1, gy = 390, 416, 103          # wall span and ground line
    cxh = (hx0 + hx1) / 2
    found = (xx >= hx0 - 1) & (xx <= hx1 + 1) & (yy >= gy - 1) & (yy <= gy)
    img[found] = ramp([L('#4a4a52'), L('#7a7a84'), L('#a4a4ac')], flat(fbm(H, W, [(2, 3)], 91), 3))[found]
    wall = (xx >= hx0) & (xx <= hx1) & (yy >= 91) & (yy < gy - 1)
    batten = ((xx - hx0) % 3 == 0)
    wsh = 0.55 + ldir * (xx - cxh) / 60
    wcol = ramp([L('#4a2e1e'), L('#7a4e32'), L('#a56c44')], flat(np.clip(wsh, 0, 1), 3))
    img[wall] = np.where(batten[..., None], wcol * 0.72, wcol)[wall]
    for by_ in (91, 96):
        beam = (xx >= hx0) & (xx <= hx1) & (yy == by_)
        img[beam] = hexa(L('#3a2418'))
    door = (xx >= hx0 + 2) & (xx <= hx0 + 7) & (yy >= 93) & (yy < gy - 1)
    img[door] = hexa(L('#2e1c12'))
    img[door & ((xx - hx0) % 2 == 0)] = hexa(L('#3e2618'))
    for wx in (hx0 + 10, hx0 + 18):
        win = (xx >= wx) & (xx <= wx + 6) & (yy >= 92) & (yy <= 99)
        frame = win & ((xx == wx) | (xx == wx + 6) | (yy == 92) | (yy == 99) | (xx == wx + 3) | (yy == 95) | (yy == 96))
        paper = win & ~frame
        if P['house_lit']:
            img[paper] = hexa('#ffd98a')
            emit(paper, '#ffb84a', 0.85)
        else:
            img[paper] = hexa(L('#efe6d0'))
        img[frame] = hexa(L('#3a2418'))
    # curved roof with eaves, tile rows and an upturned ridge
    roof = np.zeros((H, W), bool)
    for y in range(80, 91):
        k = (y - 80) / 10
        half = 5 + k * 10 + k ** 3 * 4
        roof[y, int(round(cxh - half)):int(round(cxh + half)) + 1] = True
    for dx_ in (-6, 6):
        roof[79, int(cxh + dx_)] = True
    tile = ((yy - 80) % 2 == 0) | (((xx + (yy // 2)) % 3) == 0)
    rsh = 0.5 + ldir * (xx - cxh) / 40 - (yy - 80) / 30
    rcol = ramp([L('#1e2230'), L('#353b50'), L('#555e7a'), L('#7d88a8')], flat(np.clip(rsh, 0, 1), 4))
    img[roof] = np.where(tile[..., None], rcol * 0.85, rcol)[roof]
    ridge = roof & (yy <= 80)
    img[ridge] = hexa(L('#1a1d28'))
    eave = (xx >= cxh - 16) & (xx <= cxh + 16) & (yy == 91)
    img[eave] = mix(img[eave], hexa('#000000'), 0.45)
    re_ = rim(roof, ldir)
    img[re_] = mix(img[re_], hexa(P['rimc']), 0.55)
    # paper lantern by the door
    lan = (xx >= hx0 - 3) & (xx <= hx0 - 2) & (yy >= 93) & (yy <= 95)
    img[lan] = hexa('#ff6a4a') if P['house_lit'] else hexa(L('#e0483a'))
    if P['house_lit']:
        emit(lan, '#ff7a4a', 0.9)
    ids[wall | roof | found | door | lan] = 6
    # the modular fleet on the terrace: two rovers docked magnet-to-magnet, one carrying the arm
    for spr, rx, ry in ((ROVER2_A, 344, 92), (ROVER2_B, 364, 92), (ARM, 369, 81)):
        stamp(img, ids, spr, rx, ry, L, P, 4)
    dock = np.zeros((H, W), bool)
    dock[96:99, 363:365] = True
    emit(dock, '#7df9ff', 0.8)

    # ---------------- water: mirrored scene with ripple, tint and wind lines
    above = img.copy()
    wn = fbm(H, W, [(2, 30), (1, 9)], 51)
    tint_t = np.clip((yy - HZ) / (H - HZ), 0, 1)
    for y in range(HZ, H):
        k = y - HZ
        src = HZ - 1 - k * 0.92
        sy_ = int(np.clip(src, 0, HZ - 1))
        amp = 0.5 + k * 0.035
        off = np.round(np.sin(xx[y] * 0.15 + y * 0.9) * amp * (wn[y] - 0.3)).astype(int)
        srcx = np.clip(xx[y].astype(int) + off, 0, W - 1)
        row = above[sy_, srcx]
        wcol = ramp(P['water'], np.full(W, tint_t[y, 0]))
        fres = 0.30 + 0.45 * tint_t[y, 0]
        img[y] = row * (1 - fres) * 0.92 + wcol * fres
        ids[y] = 8
    # wind streaks / calm lines
    streaks = (wn > 0.68) & (yy >= HZ) & ((yy - HZ) % 3 != 1)
    img[streaks] = mix(img[streaks], hexa(P['wind']), 0.28)
    img[HZ] = mix(img[HZ], hexa(P['wind']), 0.35)
    # glitter path below the light source
    gl = np.zeros((H, W), bool)
    if light_src:
        spread = 2 + (yy - HZ) * (0.3 if P['sun'] else 0.18)
        cand = (yy > HZ) & (np.abs(xx - lx) < spread) & (wn > 0.45) & (((xx + yy * 3).astype(int) % 5) < 2)
        gl = cand & (rng.random((H, W)) < 0.4)
        gc = P['sun'][3] if P['sun'] else '#dfe6ff'
        img[gl] = mix(img[gl], hexa(gc), 0.75)
        emit(gl, gc, 0.55)
    # quantise water a touch for the pixel look
    wq = (yy >= HZ)
    img[wq] = np.round(img[wq] / 6) * 6

    # ---------------- reflections of things painted after the mirror
    def reflect(mask, colors, base):
        ys, xs = np.nonzero(mask)
        for y, x in zip(ys, xs):
            ry = 2 * base - y
            if base <= ry < H:
                img[ry, x] = mix(colors[y, x], img[ry, x], 0.45) * 0.85

    # near-left shore with darker pines (in front of the lake)
    nt = []
    x = 0
    while x < 70:
        nt.append((x, 128, prnd.uniform(18, 36) * (1 - x / 140)))
        x += prnd.uniform(4, 8)
    nm = pine_mask(H, W, nt, prnd) | ((yy >= 124) & (yy < 129) & (xx < 74 - (yy - 124) * 2))
    ncol = ramp(P['near'], band(np.clip(0.4 + (fbm(H, W, [(2, 2)], 61) - .5), 0, 1), 3, b))
    nr = rim(nm, ldir)
    tmp = img.copy()
    tmp[nm] = ncol[nm]
    tmp[nr] = mix(tmp[nr], hexa(P['rimc']), 0.4)
    reflect(nm, tmp, 128)
    img[nm] = tmp[nm]
    ids[nm] = 3

    # ---------------- right bank below the waterline
    bm = (yy >= HZ) & (xx >= np.array([bank_x(y) for y in range(H)])[:, None])
    dab = fbm(H, W, [(2, 7), (1, 3)], 71)
    bsh = 0.72 - np.clip((yy - HZ) / 78, 0, None) ** 1.1 * 0.6 + np.where(dab > 0.66, 0.12, np.where(dab < 0.3, -0.1, 0))
    img[bm] = ramp(P['grass'], flat(np.clip(bsh, 0, 1), 5))[bm]
    btop = bm & ~np.roll(bm, 1, 1)
    img[btop] = mix(img[btop], hexa(P['rimc']), 0.35)
    wet = bm & (xx < np.array([bank_x(y) for y in range(H)])[:, None] + 3)
    img[wet] = mix(img[wet], hexa(P['water'][2]), 0.45)
    # rocks and a broken foam line along the waterline
    rr = random.Random(seed + 21)
    for _ in range(16):
        ry = rr.randint(HZ + 2, H - 4)
        rx = int(bank_x(ry)) + rr.randint(-3, 1)
        rw, rh = rr.uniform(2, 4.5), rr.uniform(1.5, 3)
        rock = (np.hypot((xx - rx) / rw, (yy - ry) / rh) <= 1) & (yy <= ry + 1)
        rsh_ = np.clip(0.75 - (yy - ry + rh) / (2 * rh) + ldir * (xx - rx) / 12, 0, 1)
        img[rock] = ramp([L('#2a2e38'), L('#5a6070'), L('#9aa2b2')], flat(rsh_, 3))[rock]
        ids[rock] = 4
    for y in range(HZ + 1, H):
        bx_ = int(bank_x(y))
        for dx_ in range(-3, 0):
            if (y * 7 + dx_ * 3) % 5 < 2 and ids[y, bx_ + dx_] == 8:
                img[y, bx_ + dx_] = mix(img[y, bx_ + dx_], hexa(P['wind']), 0.55)
    ids[bm] = 4
    # pier with posts and their reflections
    wood, wood_d = hexa(L('#a8723e')), hexa(L('#6a4424'))
    for x in range(246, int(bank_x(PIER_Y)) + 2):
        img[PIER_Y, x] = wood if x % 4 else wood_d
        img[PIER_Y + 1, x] = wood_d
        ids[PIER_Y:PIER_Y + 2, x] = 5
        if P['ldir'] > 0:
            img[PIER_Y - 0, x] = mix(img[PIER_Y, x], hexa(P['rimc']), 0.3)
    for px_ in range(250, int(bank_x(PIER_Y)), 12):
        for y in range(PIER_Y + 2, PIER_Y + 9):
            img[y, px_] = wood_d
            img[y, px_ + 1] = wood
            ids[y, px_:px_ + 2] = 5
        for y in range(PIER_Y + 9, PIER_Y + 15):
            if y % 2:
                img[y, px_] = mix(img[y, px_], wood_d, 0.5)
    stamp(img, ids, LAMP, 247, PIER_Y - 14, L, P, 5)
    if P['lamp']:
        lm = np.zeros((H, W), bool)
        lm[PIER_Y - 14, 248:251] = True
        img[lm] = hexa('#fff0b8')
        emit(lm, '#ffd27a', 1.0)
        # lamp reflection: broken warm dashes on the water
        for k, y in enumerate(range(PIER_Y + 3, PIER_Y + 30, 2)):
            w_ = 1 + k // 3
            for x in range(249 - w_, 250 + w_):
                if (x + k) % 3 and ids[y, x] == 8:
                    img[y, x] = mix(img[y, x], hexa('#ffd27a'), 0.55 - k * 0.03)

    # buoys with reflections
    for spr, bx_, by_, _, _ in BUOYS:
        m = np.zeros((H, W), bool)
        tmp = img.copy()
        stamp(tmp, ids, spr, bx_, by_, L, P, 0, mask=m)
        reflect(m, tmp, by_ + spr.h)
        img[m] = tmp[m]

    # ---------------- foreground: framing pines left and right, a blossom branch, reeds
    fg = np.zeros((H, W), bool)
    frng = random.Random(seed + 9)
    fg |= big_pine(H, W, 10, -6, frng, lean=0.01, reach=0.9, side_bias=0.3)
    fg |= big_pine(H, W, 449, 2, frng, lean=-0.01, reach=0.9, side_bias=0.0)
    for k in range(46):
        rx = frng.uniform(0, 64)
        rh = frng.uniform(5, 15)
        lean_k = frng.choice([-0.18, 0.08, 0.22])
        for y in range(int(H - rh), H):
            xq = int(rx + (H - y) * lean_k)
            if 0 <= xq < W:
                fg[y, xq] = True
    core = fg.copy()
    for sh_ in ((0, 1), (0, -1), (1, 0), (-1, 0), (0, 2)):
        core &= np.roll(np.roll(fg, sh_[0], 1), sh_[1], 0)
    tone = np.where(core, 0.15, 0.55) + (fbm(H, W, [(3, 3)], 81) - .5) * .35
    fgc = ramp(P['near'], flat(np.clip(tone, 0, 1), 3)) * 0.8
    img[fg] = fgc[fg]
    fr2 = rim(fg, ldir) & (xx > 2) & (xx < W - 2)
    img[fr2] = mix(img[fr2], hexa(P['rimc']), 0.4)
    ids[fg] = 7
    # ---- sakura branch: gnarled tapering limb, twigs, shaded five-petal clusters, buds
    br = np.zeros((H, W), bool)
    pts = []
    for i in range(165):
        x = 12 + i
        y = 4 + 9 * math.sin(i / 55) + i * 0.07 + 1.1 * math.sin(i / 6.5)
        pts.append((x, y))
        t_ = 2.8 * (1 - i / 165) ** 0.8 + 0.5
        for d in range(-int(t_), int(t_) + 1):
            if 0 <= int(y + d) < H:
                br[int(y + d), x] = True
    flowers, buds = [], []
    for i in range(8, 160, 10):
        x0, y0 = pts[i]
        L2 = frng.uniform(7, 17) * (1 - i / 260)
        sg = 1 if frng.random() < 0.7 else -1
        tw = []
        for j in range(int(L2)):
            x = x0 + j * 0.8
            y = y0 + sg * j * 0.42 + (j / L2) ** 2 * 3.5
            tw.append((x, y))
            if 0 <= int(y) < H:
                br[int(y), int(x)] = True
        ex, ey = tw[-1]
        flowers.append((ex, ey + 1))
        if frng.random() < 0.7:
            mx_, my_ = tw[len(tw) // 2]
            flowers.append((mx_ + frng.uniform(-1, 1), my_ + 2.5))
        if frng.random() < 0.6:
            buds.append((ex + 2, ey - 1))
    for i in range(30, 150, 34):
        flowers.append((pts[i][0], pts[i][1] + 2.5))
    img[br] = hexa('#21161a') * np.array(P['light'][0])
    bre = rim(br, ldir) | (br & ~np.roll(br, 1, 0))
    img[bre] = mix(img[bre], hexa(P['rimc']), 0.35)
    ids[br] = 7
    pal_f = [hexa(L(c)) for c in ('#f08fb0', '#ffbcd2', '#ffe3ec', '#ffffff')]
    for fx, fy in flowers:
        for _ in range(frng.choice([1, 1, 2])):
            cx_ = int(round(fx + frng.uniform(-2.2, 2.2)))
            cy_ = int(round(fy + frng.uniform(-1.6, 1.6)))
            for dx_ in range(-2, 3):
                for dy_ in range(-2, 3):
                    if abs(dx_) + abs(dy_) > 3 or (abs(dx_) == 2 and abs(dy_) == 2):
                        continue
                    if not (0 <= cy_ + dy_ < H and 0 <= cx_ + dx_ < W):
                        continue
                    lit_ = 1.5 - (dx_ * ldir * -0.25 + dy_ * 0.4)
                    if abs(dx_) + abs(dy_) == 3:
                        lit_ -= 0.7         # notched petal tips
                    c = pal_f[int(np.clip(round(lit_), 0, 2))]
                    if dx_ == 0 and dy_ == 0:
                        c = hexa(L('#c83c6a'))
                    elif dy_ == -1 and dx_ == -1:
                        c = pal_f[3] * 0.9 + c * 0.1
                    img[cy_ + dy_, cx_ + dx_] = c
                    ids[cy_ + dy_, cx_ + dx_] = 7
    for bx_, by_ in buds:
        for dx_, dy_ in ((0, 0), (1, 0), (0, -1)):
            if 0 <= int(by_) + dy_ < H:
                img[int(by_) + dy_, int(bx_) + dx_] = hexa(L('#e2557e' if dy_ == 0 else '#ff9ab8'))
    blossom_spots = flowers
    # wildflowers on the bank
    for k in range(70):
        y = int(prnd.uniform(178, 199))
        x = int(prnd.uniform(bank_x(y) + 6, W - 16))
        c = prnd.choice(['#ffffff', '#ffd6e8', '#ffe08a', '#c8b8ff'])
        img[y, x] = mix(hexa(L(c)), img[y, x], 0.2)

    occl = np.isin(ids, (1, 2, 3, 4, 7))
    emis[occl] = 0
    gl = gl & (ids == 8)
    return dict(img=img, ids=ids, emis=emis, ecol=ecol, P=P, L=L, gl=gl, flowers=blossom_spots)


def stamp(img, ids, spr, x, y, L, P, ident, mask=None):
    """Draw an ASCII sprite into the raster with phase lighting + rim + bottom shade."""
    cells = {(i, j): ch for i, j, ch in spr.cells()}
    for (i, j), ch in cells.items():
        X, Y = x + i, y + j
        if not (0 <= X < W and 0 <= Y < H):
            continue
        c = spr.pal[ch]
        col = hexa(c) if ch in spr.emissive else hexa(L(c))
        if ch not in spr.emissive:
            if (i, j - 1) not in cells or (i + P['ldir'], j) not in cells:
                col = mix(col, hexa(P['rimc']), 0.4)
            elif (i, j + 1) not in cells:
                col = col * 0.78
        img[Y, X] = col
        if ident:
            ids[Y, X] = ident
        if mask is not None:
            mask[Y, X] = True


def sprite_layer(spr, x, y, L, P, refl=False, wl=None):
    """Lit vector version of a sprite (for animated parts); optional water reflection."""
    lay = Layer()
    cells = {(i, j): ch for i, j, ch in spr.cells()}
    for (i, j), ch in cells.items():
        c = spr.pal[ch]
        if ch in spr.emissive:
            col = c
        else:
            col = L(c)
            if (i, j - 1) not in cells or (i + P['ldir'], j) not in cells:
                col = hmix(col, P['rimc'], 0.4)
            elif (i, j + 1) not in cells:
                col = mul(col, (0.78, 0.78, 0.78))
        lay.set(x + i, y + j, col)
    ref = Layer()
    if refl:
        wcol = P['water'][1]
        for (i, j), ch in cells.items():
            ry = 2 * wl - (y + j)
            if ry >= wl and ry < H and (ry % 3 != 2):
                c = L(spr.pal[ch]) if ch not in spr.emissive else spr.pal[ch]
                ref.set(x + i + (1 if (ry // 2) % 2 else 0), ry, hmix(c, wcol, 0.55))
    return lay, ref


def sim_static(ids):
    s = Layer()
    cls = {1: PEAK, 2: ENV, 3: ENV, 4: ENV, 5: ROBOT, 6: ROBOT, 7: PEAK}
    h, w = ids.shape
    for y in range(h):
        for x in range(w):
            i = int(ids[y, x])
            if i in (0, 8):
                continue
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w and 0 <= ny < h:
                    j = int(ids[ny, nx])
                    if j != i:
                        if j == 8 and ny > y and i in (3, 4):
                            pass
                        s.set(x, y, cls[i])
                        break
    for x in range(0, W, 2):
        s.set(x, HZ, WLINE)
    # topographic contours on the peak and ridges
    for y in range(FUJI[1] + 6, HZ, 7):
        for x in range(W):
            if ids[y, x] in (1, 2) and (x + y) % 2 == 0:
                s.set(x, y, CONTOUR)
    for y in (128, 136, 146, 158, 172, 188):
        for x in range(0, W, 3 + (y - HZ) // 20):
            if ids[y, x] == 8:
                s.set(x, y, WCONT)
    return s


def sim_overlay():
    o = Layer()
    bx, by = BOAT_XY
    lx, ly = bx + 24, by + 4
    for spr, x, y, box, label in BUOYS:
        cx, cy = x + spr.w // 2, y + spr.h // 2
        for k, (px_, py_) in enumerate(line(lx, ly, cx, cy)):
            if k % 3 == 0 and k > 2:
                o.set(px_, py_, LIDAR)
    conf = {'RED': ['.98', '.96'], 'GRN': ['.97', '.94'], 'OBS': ['.91']}
    for spr, x, y, box, label in BUOYS:
        x0, y0, x1, y1 = x - 2, y - 2, x + spr.w + 1, y + spr.h + 1
        for xx in range(x0, x1 + 1):
            o.set(xx, y0, box); o.set(xx, y1, box)
        for yy in range(y0, y1 + 1):
            o.set(x0, yy, box); o.set(x1, yy, box)
        draw_text(o, x0, y0 - 6, label + conf[label].pop(0), box, font='3')

    def axes(x, y, name):
        for k in range(7):
            o.set(x + k, y, AX_X)
            o.set(x, y - k, AX_Y)
        o.set(x, y, AX_O)
        draw_text(o, x + 2, y + 2, name, ROBOT, font='3')
    axes(bx + 28, by + 16, 'BASE_LINK')
    for i, (x, y, _) in enumerate(DRONES):
        axes(x + 8, y + 3, 'DRONE_%d' % (i + 1))
    axes(374, 86, 'ARM')
    axes(352, 99, '')
    draw_text(o, 368, 8, 'CRANE', ROBOT, font='5', scale=2)
    draw_text(o, 368, 25, 'SIM  60 HZ', ROBOT, font='3')
    draw_text(o, 368, 32, 'T+ 0412.880', CLOCK, font='3')
    for (cx, cy, dx, dy) in ((2, 2, 1, 1), (W - 3, 2, -1, 1), (2, H - 3, 1, -1), (W - 3, H - 3, -1, -1)):
        for k in range(7):
            o.set(cx + k * dx, cy, ROBOT)
            o.set(cx, cy + k * dy, ROBOT)
    return o


def render(phase, variant='dither', style='wire', sim_only=False):
    if SIM_THEME == 'neon' and LIVE_SIM != 'neon':
        set_sim_theme(LIVE_SIM)
    S = paint(phase)
    S['P'] = PH[phase]
    P, L, img = S['P'], S['L'], S['img']
    css = []
    rnd = random.Random(9)

    # ---------- real layers
    base = '<image width="%d" height="%d" href="%s" style="image-rendering:pixelated"/>' % (W, H, png_uri(img))
    e = S['emis']
    bloom_src = png_uri(S['ecol'], alpha=e)
    bloom = ('<image width="%d" height="%d" href="%s" filter="url(#b1)" style="mix-blend-mode:screen" opacity=".9"/>'
             '<image width="%d" height="%d" href="%s" filter="url(#b2)" style="mix-blend-mode:screen" opacity=".75"/>'
             ) % (W, H, bloom_src, W, H, bloom_src)
    anim = []
    # water glints (twinkle)
    gl = [Layer(), Layer(), Layer()]
    ys, xs = np.nonzero(S['gl'])
    pts = list(zip(xs.tolist(), ys.tolist()))
    rnd.shuffle(pts)
    wc = P['sun'][3] if P['sun'] else '#e6ecff'
    for k, (x, y) in enumerate(pts[:90]):
        gl[k % 3].set(x, y, wc)
    wn_pts = [(rnd.randrange(60, 300), rnd.randrange(HZ + 2, H - 4)) for _ in range(50)]
    for k, (x, y) in enumerate(wn_pts):
        gl[k % 3].set(x, y, hmix(P['wind'], P['water'][0], .3))
    anim.append(''.join(g.svg('class="g%d"' % i) for i, g in enumerate(gl)))
    # night: twinkling stars
    if phase in ('night', 'dusk'):
        tw = [Layer(), Layer()]
        for k in range(30 if phase == 'night' else 8):
            x, y = rnd.randrange(60, W), rnd.randrange(2, 70)
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                tw[k % 2].set(x + dx, y + dy, '#ffffff' if (dx, dy) == (0, 0) else '#9fb0e8')
        anim.append(tw[0].svg('class="t0"') + tw[1].svg('class="t1"'))
    # drones
    leds = Layer()
    for x, y, delay in DRONES:
        body, _ = sprite_layer(DRONE, x, y + 1, L, P)
        ra, _ = sprite_layer(ROTOR_A, x, y, L, P)
        rb, _ = sprite_layer(ROTOR_B, x, y, L, P)
        anim.append('<g class="hov" style="animation-delay:%gs">%s%s%s</g>' % (
            -delay, body.paths(), ra.svg('class="ra"'), rb.svg('class="rb"')))
        for dx in (7, 8, 9):
            leds.set(x + dx, y + 4, '#7dfcff')
    # boat + reflection + wake
    bx, by = BOAT_XY
    wl = by + 21
    boat, bref = sprite_layer(BOAT, bx, by, L, P, refl=True, wl=wl)
    wake = [Layer(), Layer()]
    for f in range(2):
        for k in range(1, 64):
            x = bx - k
            spread = k * 0.14
            for yy, side in ((wl - 1 - int(spread * .5), 0), (wl + 1 + int(spread), 1)):
                if (k + f * 3 + side * 2) % 6 < (3 if k < 25 else 2):
                    wake[f].set(x, yy, hmix(L('#ffffff'), P['water'][1], min(.85, k / 60)))
    status = Layer()
    for dy in (8, 9):
        status.set(bx + 32, by + dy, '#3bff7a')
    lid = Layer()
    for dx in (1, 2, 3):
        lid.set(bx + 22 + dx, by + 4, '#ff4d4d')
    anim.append(wake[0].svg('class="fa"') + wake[1].svg('class="fb"'))
    anim.append('<g class="bob">%s%s%s%s</g>' % (bref.svg('opacity=".8"'), boat.paths(), status.svg('class="sl"'),
                                                  lid.svg('class="ra"')))
    # runner on the terrace at dawn/dusk
    runner = ''
    if P['runner']:
        ra, _ = sprite_layer(RUN_A, 336, 95, L, P)
        rb, _ = sprite_layer(RUN_B, 336, 95, L, P)
        runner = '<g class="run">%s%s</g>' % (ra.svg('class="ra"'), rb.svg('class="rb"'))
        css.append('@keyframes run{from{transform:translate(0,0)}to{transform:translate(50px,0)}}'
                   '.run{animation:run 10s steps(50) infinite}')
    # falling sakura petals: each drifts down-wind with a sway, flipping between two shapes
    prn = random.Random(17)
    petals = []
    spots = S['flowers']
    for k in range(16):
        fx, fy = spots[prn.randrange(len(spots))]
        dur = prn.uniform(9, 16)
        drift = prn.uniform(40, 110) * (1 if P['ldir'] > 0 else 0.8)
        fall = prn.uniform(110, 190)
        sway = prn.uniform(4, 9)
        pa, _ = sprite_layer(PETAL_A, int(fx), int(fy), L, P)
        pb, _ = sprite_layer(PETAL_B, int(fx), int(fy), L, P)
        kf = '@keyframes pf%d{' % k
        for q in range(0, 101, 10):
            t_ = q / 100
            kf += '%d%%{transform:translate(%.0fpx,%.0fpx);opacity:%g}' % (
                q, drift * t_ + sway * math.sin(t_ * 6.3 + k), fall * t_ ** 1.1,
                0 if q in (0, 100) else (1 if q < 90 else 0.6))
        kf += '}'
        css.append(kf + '.pf%d{animation:pf%d %.1fs steps(60) infinite;animation-delay:-%.1fs}' % (k, k, dur, prn.uniform(0, dur)))
        petals.append('<g class="pf%d">%s%s</g>' % (k, pa.svg('class="pa"'), pb.svg('class="pb"')))
    css += [blink('pa', 0.9, 0, 50), blink('pb', 0.9, 50, 100)]
    anim.append(''.join(petals))
    led_bloom = leds.svg('filter="url(#b1)" class="ra"') + status.svg('filter="url(#b1)" class="sl"')
    # global light wash + vignette
    lx, ly = (P['sun'] or P['moon'])[:2]
    wash = ('<rect width="%d" height="%d" fill="url(#wash)" style="mix-blend-mode:screen" opacity="%g"/>'
            '<rect width="%d" height="%d" fill="url(#vig)"/>') % (W, H, P['wash'], W, H)
    real = base + ''.join(anim) + runner + bloom + led_bloom + wash
    if GRADE:
        real += '<rect width="%d" height="%d" fill="url(#grade)"/>' % (W, H)

    # ---------- sim layers
    st = sim_static(S['ids'])
    sim_anim = []
    for x, y, delay in DRONES:
        dl = Layer()
        DRONE.draw_sim(dl, x, y + 1, ROBOT, RFILL)
        ROTOR_A.draw_sim(dl, x, y, ROBOT, RFILL)
        sim_anim.append('<g class="hov" style="animation-delay:%gs">%s</g>' % (-delay, dl.paths()))
    bl = Layer()
    BOAT.draw_sim(bl, bx, by, ROBOT, RFILL)
    sim_anim.append('<g class="bob">%s</g>' % bl.paths())
    sl = Layer()
    for spr, x, y in ((ROVER2_A, 344, 92), (ROVER2_B, 364, 92), (ARM, 369, 81), (LAMP, 247, PIER_Y - 14)):
        spr.draw_sim(sl, x, y, ROBOT, RFILL)
    for spr, x, y, box, _ in BUOYS:
        spr.draw_sim(sl, x, y, box, '#2a1a2a')
    sim = ('<rect width="%d" height="%d" fill="%s"/><rect width="%d" height="%d" fill="url(#grid)"/>'
           % (W, H, SIM_BG, W, H) + st.svg() + sl.svg() + ''.join(sim_anim) + sim_overlay().svg())
    if style != 'wire':
        from sim_styles import render_sim
        sim = render_sim(style, S, phase, dict(
            W=W, H=H, HZ=HZ, BOAT=BOAT, DRONE=DRONE, ROTOR_A=ROTOR_A, BOAT_XY=BOAT_XY, DRONES=DRONES, BUOYS=BUOYS,
            STATIC_ROBOTS=((ROVER2_A, 344, 92), (ROVER2_B, 364, 92), (ARM, 369, 81), (LAMP, 247, PIER_Y - 14))))

    if sim_only:
        return svg_doc(W, H, sim, corner=CORNER)
    css += [
        '@keyframes bob{0%{transform:translateY(0)}50%{transform:translateY(1px)}}.bob{animation:bob 1.8s step-end infinite}',
        '@keyframes hov{0%{transform:translateY(0)}50%{transform:translateY(-1px)}}.hov{animation:hov 1.2s step-end infinite}',
        blink('ra', 0.24, 0, 50), blink('rb', 0.24, 50, 100), blink('fa', 0.7, 0, 50), blink('fb', 0.7, 50, 100),
        blink('sl', 1.0, 0, 50), blink('g0', 2.1, 0, 34), blink('g1', 2.1, 33, 67), blink('g2', 2.1, 66, 100),
        blink('t0', 3.3, 0, 50), blink('t1', 2.7, 40, 90)]
    sweep_vals = '%d;%d;0;0;%d;%d' % (W, W, W, W)
    kt = '0;0.52;0.60;0.68;0.90;1'
    dur = '15s'
    glow = P['sun'][3] if P['sun'] else '#9fb4ff'
    defs = ('<filter id="b1" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="2.5"/></filter>'
            '<filter id="b2" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="9"/></filter>'
            '<radialGradient id="wash" cx="%g" cy="%g" r="%g" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="%s" stop-opacity="1"/><stop offset=".45" stop-color="%s" stop-opacity=".25"/>'
            '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="vig" cx=".5" cy=".45" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#000" stop-opacity=".35"/></radialGradient>'
            '<pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse">'
            '<path d="M10 .5H.5V10" stroke="%s"/></pattern>'
            '<linearGradient id="grade" x1="0" y1="0" x2="0" y2="1"><stop offset=".35" stop-color="#0d1c34" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#0d1c34" stop-opacity="%g"/></linearGradient>'
            '<clipPath id="realclip"><rect x="0" y="0" width="%d" height="%d">'
            '<animate attributeName="width" values="%s" keyTimes="%s" dur="%s" repeatCount="indefinite"/>'
            '</rect></clipPath>') % (lx, ly, 260, P['glow'], P['glow'], P['glow'], GRID, GRADE, W, H, sweep_vals, kt, dur)
    scan = ('<g opacity="0"><animateTransform attributeName="transform" type="translate" values="%s" keyTimes="%s" '
            'dur="%s" repeatCount="indefinite"/>'
            '<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.515;0.52;0.895;0.90;1" dur="%s" repeatCount="indefinite"/>'
            '<rect x="-4" width="3" height="%d" fill="%s" opacity=".25" filter="url(#b1)"/>'
            '<rect x="-1" width="1" height="%d" fill="#e8ffff"/>'
            '<rect x="0" width="2" height="%d" fill="%s" opacity=".45"/></g>') % (
        ';'.join('%s 0' % v for v in sweep_vals.split(';')), kt, dur, dur, H, ROBOT, H, H, ROBOT)
    if variant == 'sweep':
        body = '<g>%s</g><g clip-path="url(#realclip)">%s</g>%s' % (sim, real, scan)
    else:
        tdefs, overlay = transition(variant, dur)
        defs += tdefs
        body = '<g>%s</g><g mask="url(#rm)">%s</g>%s' % (sim, real, overlay)
    return svg_doc(W, H, body, style=''.join(css), defs=defs, corner=CORNER,
                   title='Liam Bray: a pixel mountain lake that sweeps between simulation and reality')



VARIANTS = ('sweep', 'pulse', 'buckets', 'dither')
STYLES = ('wire', 'lidar', 'thermal', 'seg')


def transition(variant, dur):
    """Alternative sim<->real transitions sharing the 15 s timeline:
    real until 52 %, into sim by 60-62 %, hold, back to real between 68 % and 90 %."""
    D = float(dur.rstrip('s'))
    head = '<mask id="rm" maskUnits="userSpaceOnUse" x="0" y="0" width="%d" height="%d"><rect width="%d" height="%d" fill="#fff"/>' % (W, H, W, H)
    if variant == 'pulse':
        # a lidar ping from the boat turns the world into its point cloud; a warm return ping restores it
        cx, cy = BOAT_XY[0] + 24, BOAT_XY[1] + 4
        R = int(math.hypot(max(cx, W - cx), max(cy, H - cy))) + 4
        a1 = ('values="0;0;%d;%d" keyTimes="0;0.52;0.62;1"' % (R, R))
        a2 = ('values="0;0;%d;%d" keyTimes="0;0.68;0.86;1"' % (R, R))
        defs = (head + '<circle cx="%d" cy="%d" r="0" fill="#000"><animate attributeName="r" %s dur="%gs" repeatCount="indefinite"/></circle>'
                '<circle cx="%d" cy="%d" r="0" fill="#fff"><animate attributeName="r" %s dur="%gs" repeatCount="indefinite"/></circle></mask>'
                ) % (cx, cy, a1, D, cx, cy, a2, D)
        ring = ('<circle cx="%d" cy="%d" r="0" fill="none" stroke="%s" stroke-width="2" stroke-dasharray="3 2" shape-rendering="crispEdges" opacity="0">'
                '<animate attributeName="r" %s dur="%gs" repeatCount="indefinite"/>'
                '<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;%g;%g;%g;%g;1" dur="%gs" repeatCount="indefinite"/></circle>')
        overlay = (ring % (cx, cy, ROBOT, a1, D, 0.519, 0.52, 0.615, 0.62, D) +
                   ring % (cx, cy, '#ffd27a', a2, D, 0.679, 0.68, 0.855, 0.86, D))
        return defs, overlay
    if variant == 'buckets':
        # a renderer's buckets: tiles drop out to the wireframe, then render back in, row by row
        T = 20
        tiles = [(tx, ty) for ty in range(0, H, T) for tx in range(0, W, T)]
        cx, cy = BOAT_XY[0] + 28, BOAT_XY[1] + 10
        rnd = random.Random(4)
        out_order = sorted(tiles, key=lambda t: math.hypot(t[0] + T / 2 - cx, t[1] + T / 2 - cy) + rnd.uniform(0, 30))
        in_order = sorted(tiles, key=lambda t: (t[1], t[0]))
        t_off = {t: 0.52 + 0.08 * i / len(tiles) for i, t in enumerate(out_order)}
        t_on = {t: 0.68 + 0.22 * i / len(tiles) for i, t in enumerate(in_order)}
        rects, marks = [], []
        for t in tiles:
            a, b_ = t_off[t], t_on[t]
            rects.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#fff"><animate attributeName="opacity" '
                         'values="1;0;1" keyTimes="0;%.4f;%.4f" calcMode="discrete" dur="%gs" repeatCount="indefinite"/></rect>'
                         % (t[0], t[1], T, T, a, b_, D))
            x0, y0, x1, y1 = t[0] + 1, t[1] + 1, t[0] + T - 1, t[1] + T - 1
            br = ('M%d %dh4M%d %dv4M%d %dh-4M%d %dv4M%d %dh4M%d %dv-4M%d %dh-4M%d %dv-4'
                  % (x0, y0, x0, y0, x1, y0, x1, y0, x0, y1, x0, y1, x1, y1, x1, y1))
            pre = max(0.0, b_ - 0.03)
            marks.append('<path d="%s" stroke="#ffb04a" stroke-width="1" fill="none" opacity="0"><animate attributeName="opacity" '
                         'values="0;1;0" keyTimes="0;%.4f;%.4f" calcMode="discrete" dur="%gs" repeatCount="indefinite"/></path>'
                         % (br, pre, b_, D))
        defs = head.replace('<rect width="%d" height="%d" fill="#fff"/>' % (W, H), '') + ''.join(rects) + '</mask>'
        return defs, '<g>%s</g>' % ''.join(marks)
    if variant == 'dither':
        # ordered-dither dissolve: reality breaks into the point cloud a Bayer cell at a time, then fills back in
        from engine import BAYER
        pats, rects = [], []
        cells = sorted(((BAYER[y][x], x, y) for y in range(4) for x in range(4)))
        for i, (_, x, y) in enumerate(cells):
            pats.append('<pattern id="dz%d" width="4" height="4" patternUnits="userSpaceOnUse"><rect x="%d" y="%d" width="1" height="1" fill="#000"/></pattern>' % (i, x, y))
            on = 0.52 + 0.08 * i / 16
            off = 0.70 + 0.20 * (15 - i) / 16
            rects.append('<rect width="%d" height="%d" fill="url(#dz%d)" opacity="0"><animate attributeName="opacity" values="0;1;0" '
                         'keyTimes="0;%.4f;%.4f" calcMode="discrete" dur="%gs" repeatCount="indefinite"/></rect>' % (W, H, i, on, off, D))
        return ''.join(pats) + head + ''.join(rects) + '</mask>', ''
    raise ValueError(variant)


if __name__ == '__main__':
    import sys
    for ph in (sys.argv[1:] or PH):
        s = render(ph)
        open('../assets/hero-%s.svg' % ph, 'w').write(s)
        print(ph, len(s) // 1024, 'KB')
