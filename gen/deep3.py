"""Deep strip v3 (440x150, shown at 2x).

The seabed IS the contribution graph: terrain height = commits per week, and the rock
face holds the familiar 7x53 calendar as glowing crystals (brightness = commits that day).
A BlueROV2 sweeps it with sonar; as the beam passes each week, that week's crystals flare
and a "+N" return floats up. A sonar log shows the latest push."""
import fonts
import datetime as dt
import json
import math
import os
import random

import numpy as np

CORNER = 6  # pixel-stepped rounded corners, in art pixels

from engine import Layer, mix as hmix, svg_doc, blink, draw_text, text_cells, ring
from title import vector_text
from paint import pixel_text, bay, hexa, ramp, band, flat, fbm, fbm1, mix, png_uri, rim
from hero2 import PH, lighter, sprite_layer
from sprites import BLUEROV5 as BLUEROV, BR5_PROP_A as BR3_PROP_A, BR5_PROP_B as BR3_PROP_B, FISH, FISH2

W, H = 440, 150
BED = 150
GRID_Y = 119          # top row of the calendar crystals
CELL_H = 3
T_LOOP = 44.0         # seconds for one sub pass
SUB_W = BLUEROV.w

DEEP = {
    'dawn': ['#3a3a70', '#2a2a5a', '#1a1a40', '#0e0e26'],
    'day': ['#1f5c9c', '#164a84', '#0f3666', '#08223f'],
    'dusk': ['#2a1a40', '#1f1236', '#150c28', '#0a0618'],
    'night': ['#070c22', '#050919', '#040612', '#02030a'],
}
SAND = {
    'dawn': ['#1c1830', '#3e3450', '#7a6680', '#c8a0a0'],
    'day': ['#14243a', '#33464e', '#8a7c5e', '#d8c08a'],
    'dusk': ['#160c1a', '#3a2030', '#7e4440', '#d88458'],
    'night': ['#03050c', '#0a1222', '#18263e', '#2c4468'],
}
SEAGLASS = {   # four commit levels, tuned to each light
    'dawn': ['#6f7fa8', '#8fb6c8', '#c8e6d8', '#fff1e0'],
    'day': ['#3f8f84', '#5fc0a0', '#9ae6c0', '#e8fff2'],
    'dusk': ['#8a5a6a', '#d0846a', '#ffbe82', '#fff0c8'],
    'night': ['#1f6f7a', '#2fb8b0', '#7ff7e0', '#e8fff8'],
}


def load_calendar(path='../data/contrib.json'):
    """{'weeks': [{'days': [n x7], 'start': 'YYYY-MM-DD'}], 'last_push': {...}}"""
    if os.path.exists(path):
        return json.load(open(path))
    rnd = random.Random(42)
    end = dt.date(2026, 11, 29)
    weeks = []
    for i in range(53):
        start = end - dt.timedelta(weeks=52 - i)
        season = 1 + 0.7 * math.sin((start.month - 3) / 12 * 2 * math.pi)
        days = []
        for d in range(7):
            base = 2.2 * season * (0.5 if d in (0, 6) else 1.0)
            c = max(0, int(rnd.gauss(base, 2.2)))
            if rnd.random() < 0.18:
                c = 0
            if start.month in (6, 7) and rnd.random() < 0.35:
                c += rnd.randint(4, 12)
            days.append(c)
        weeks.append({'start': start.isoformat(), 'days': days})
    return {'weeks': weeks, 'sample': True,
            'last_push': {'repo': '1unarzDev/astro_dock', 'when': '2 days ago'}}


CLOCK = True       # a 24 h dial with Arlington time in the top HUD (stamped at render, hourly)
NOW = None         # override for previews/tests: a datetime in America/Chicago


def local_now():
    from zoneinfo import ZoneInfo
    return NOW or dt.datetime.now(ZoneInfo('America/Chicago'))


def clock_hud(hud, phase, lab_c, lab_r, val_c, sh_c, font):
    """Bottom-centre HUD, between STREAK and BUSIEST: a small pixel 24 h dial (midnight at the bottom,
    noon at the top, daylight arc lit, sun or moon on the hand) and 'ARLINGTON 2 PM CST'.
    The Action re-renders hourly, so the hour is the honest resolution."""
    now = local_now()
    hour = now.hour + now.minute / 60
    val = now.strftime('%-I %p ') + (now.tzname() or 'CT')
    _, lw = text_cells('ARLINGTON ', '5', spacing=2)
    _, vw = text_cells(val, '5', spacing=2)
    R = 5
    total = 2 * R + 5 + lw + vw
    cx = W // 2 - total // 2 + R
    cy = H - 9
    mid = hmix(lab_c, lab_r, .5)
    day = hmix(lab_r, '#fff1c8', .55)
    for k in range(36):
        a = k / 36 * 2 * math.pi
        h = k / 36 * 24
        hud.set(cx + round(R * math.sin(a)), cy + round(R * math.cos(a)), day if 6 <= h < 19 else hmix(mid, '#000000', .4))
    a = hour / 24 * 2 * math.pi
    for t in range(0, R - 1):
        hud.set(cx + round(t * math.sin(a)), cy + round(t * math.cos(a)), val_c)
    hud.set(cx + round((R - 1) * math.sin(a)), cy + round((R - 1) * math.cos(a)), '#fff1c8' if 6 <= hour < 19 else '#cfe0ff')
    x0 = cx + R + 5
    draw_text(hud, x0, H - 11, 'ARLINGTON', mid, font='5', spacing=2, shadow=sh_c)
    draw_text(hud, x0 + lw, H - 11, val, val_c, font='5', spacing=2, shadow=sh_c)


def cal_stats(weeks, today=None):
    """Current daily streak (alive if today or yesterday had commits) and the busiest weekday."""
    from zoneinfo import ZoneInfo
    today = today or dt.datetime.now(ZoneInfo('America/Chicago')).date()
    days = {}
    for w in weeks:
        d0 = dt.date.fromisoformat(w['start'])
        for k, c in enumerate(w['days']):
            days[d0 + dt.timedelta(days=k)] = c
    d = today if days.get(today) else today - dt.timedelta(days=1)
    streak = 0
    while days.get(d):
        streak += 1
        d -= dt.timedelta(days=1)
    per = [sum(w['days'][k] for w in weeks) for k in range(7)]  # 0 = Sunday
    names = ['SUNDAYS', 'MONDAYS', 'TUESDAYS', 'WEDNESDAYS', 'THURSDAYS', 'FRIDAYS', 'SATURDAYS']
    return streak, names[per.index(max(per))]


def levels(weeks):
    vals = sorted(c for w in weeks for c in w['days'] if c > 0)
    if not vals:
        return lambda c: 0
    q = [vals[int(len(vals) * f)] for f in (0.25, 0.5, 0.75)]
    return lambda c: 0 if c == 0 else 1 + sum(c > v for v in q)


def render(phase, cal):
    weeks = cal['weeks']
    P = PH[phase]
    L = lighter(P)
    night = phase == 'night'
    rng = np.random.default_rng(3)
    prnd = random.Random(3)
    b = bay(H, W)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    css = []
    n = len(weeks)
    step = W / n
    totals = [sum(w['days']) for w in weeks]
    mx = max(1, max(totals))
    lvl = levels(weeks)

    # water
    import deep_looks
    deep_looks.apply_palette(__import__('deep3'), deep_looks.LOOK)
    img = ramp(DEEP[phase], band((yy / H) ** 0.9, deep_looks.LOOKS[deep_looks.LOOK].get('bands', 18), b))
    c = fbm(H, W, [(3, 10), (2, 4)], 5)
    caus = (np.abs(c - 0.5) < 0.02) & (yy > 14) & (yy < 28) & (rng.random((H, W)) < 0.5 * (1 - (yy - 14) / 14))
    img[caus] = mix(img[caus], hexa(P['wind']), 0.3)
    img[0] = mix(img[0], hexa(P['wind']), 0.5)
    for _ in range(140 if night else 60):
        x, y = int(rng.integers(0, W)), int(rng.integers(16, 100))
        img[y, x] = mix(img[y, x], hexa('#ffffff'), 0.22)

    # terrain from weekly totals
    cols = [40 + 32 * (t / mx) ** 0.65 for t in totals]
    hs = np.zeros(W)
    for x in range(W):
        f = (x + 0.5) / step - 0.5
        i = max(0, min(n - 1, int(math.floor(f))))
        j = min(n - 1, i + 1)
        t = min(1.0, max(0.0, f - i))
        t = t * t * (3 - 2 * t)
        hs[x] = cols[i] + (cols[j] - cols[i]) * t
    hs += (fbm1(W, [9, 3], 7) - 0.5) * 2.5
    top = (BED - hs).astype(int)
    bed = yy >= top[None, :]
    depth_in = yy - top[None, :]
    slope = np.gradient(hs)
    sh = 0.85 - depth_in / 30 + np.tanh(slope * 0.6)[None, :] * 0.2 + (fbm(H, W, [(3, 6), (1, 2)], 11) - 0.5) * 0.25
    img[bed] = ramp(SAND[phase], flat(np.clip(sh, 0, 1), 5))[bed]
    strata = bed & (((yy + (fbm(H, W, [(6, 20)], 17) * 6)).astype(int) % 7) == 0) & (depth_in > 5)
    img[strata] = mix(img[strata], hexa(SAND[phase][0]), 0.5)
    r_ = rim(bed, 1) & (depth_in < 2)
    img[r_] = mix(img[r_], hexa(P['wind'] if not night else '#3a5a8a'), 0.35)

    # the calendar as sea-glass pebbles in the sediment: one column per week, seven
    # layers per column (Sun..Sat) that follow the seabed's contour; colour = commits that day
    emis = np.zeros((H, W))
    ecol = np.zeros((H, W, 3))
    glass = SEAGLASS[phase]
    prng = random.Random(5)
    pos = {}
    for i, w in enumerate(weeks):
        x0 = int(i * step) + 1
        surf = int(np.min(top[x0:min(W, x0 + 6)]))
        for d, cnt in enumerate(w['days']):
            lv = lvl(cnt)
            pw = 4 + (1 if lv >= 3 else 0)
            ph = 3 if lv >= 2 else 2
            y0 = surf + 6 + d * 4 + prng.choice([0, 0, 1])
            xo = x0 + prng.choice([0, 0, 1]) - (1 if pw == 5 else 0)
            pos[(i, d)] = (xo, y0, pw, ph)
            for dx in range(pw):
                for dy in range(ph):
                    if (dx in (0, pw - 1)) and (dy in (0, ph - 1)) and ph > 2:
                        continue            # rounded corners
                    X, Y = xo + dx, y0 + dy
                    if not (0 <= X < W and 0 <= Y < H):
                        continue
                    if lv == 0:
                        if dy == 0:
                            img[Y, X] = mix(img[Y, X], hexa(SAND[phase][2]), 0.35)
                        else:
                            img[Y, X] = mix(img[Y, X], hexa(SAND[phase][0]), 0.45)
                        continue
                    col = hexa(glass[lv - 1])
                    if dy == 0:
                        col = mix(col, hexa('#ffffff'), 0.3)
                    elif dy == ph - 1:
                        col = col * 0.72
                    img[Y, X] = col
                    if lv >= 2:
                        emis[Y, X] = (lv - 1) * (0.3 if night else 0.16)
                        ecol[Y, X] = hexa(glass[min(3, lv)])
    # life grows where you shipped: kelp forests on the busiest weeks, sea fans on good
    # weeks, sea-grass tufts elsewhere. Each plant sways on its own slow, eased rhythm.
    plants = []
    life = Layer()
    prr = random.Random(9)
    _lk = deep_looks.LOOKS[deep_looks.LOOK]
    kelp_pal = [L(c) for c in _lk.get('kelp', ('#4a3c1c', '#6e5a28', '#93783a', '#b89a52'))]
    grass_pal = [L(c) for c in _lk.get('grass', ('#2e4a2a', '#4a6e36', '#6e9048'))]
    rock_pal = [L(c) for c in ('#2c2c34', '#4a4a54', '#6e6e7a')]

    def sway(layer, x0, y0, amp, dur, delay):
        css.append('')
        return ('<g style="transform-box:fill-box;transform-origin:50%% 100%%;'
                'animation:sw %.1fs ease-in-out %.1fs infinite alternate;--a:%gdeg">%s</g>') % (dur, -delay, amp, layer.paths())
    for i, tot in enumerate(totals):
        cx = int((i + 0.5) * step)
        tp = int(top[min(W - 1, cx)])
        lv = tot / mx
        if lv > 0.55:
            # kelp: 2-3 wavy stipes, long drooping blades at irregular spacing, a float at the tip
            for s_ in range(prr.choice([2, 3])):
                kl = Layer()
                hgt = int(16 + 30 * lv * prr.uniform(0.65, 1.0))
                bx = cx + s_ * 3 - 3
                nxt = prr.randint(3, 6)
                side = prr.choice([-1, 1])
                for k in range(hgt):
                    off = round(math.sin(k / 7 + s_ * 1.7) * 1.5)
                    x = bx + off
                    y = tp - 1 - k
                    kl.set(x, y, kelp_pal[1] if (k // 2) % 2 else kelp_pal[0])
                    if k == nxt and k < hgt - 3:
                        ln = prr.randint(4, 7)
                        for j in range(1, ln):
                            yy_ = y - int(j * 0.55) + int((j / ln) ** 2 * 3)
                            kl.set(x + side * j, yy_, kelp_pal[2] if j < ln - 2 else kelp_pal[3])
                            if j < ln - 1:
                                kl.set(x + side * j, yy_ + 1, kelp_pal[1])
                        side = -side
                        nxt = k + prr.randint(4, 7)
                tipx = bx + round(math.sin((hgt - 1) / 7 + s_ * 1.7) * 1.5)
                kl.set(tipx, tp - hgt - 1, kelp_pal[3])
                kl.set(tipx + 1, tp - hgt, kelp_pal[2])
                plants.append(sway(kl, bx, tp, prr.uniform(3, 5), prr.uniform(6, 9), prr.uniform(0, 9)))
        elif lv > 0.3:
            # eelgrass meadow: a dense clump of long, softly curving blades
            gl_ = Layer()
            for bl in range(prr.randint(4, 7)):
                hb = prr.randint(6, 12)
                lean = prr.choice([-1, 1]) * prr.uniform(0.15, 0.45)
                bx = cx + bl - 3
                for k in range(hb):
                    xq = int(round(bx + lean * k * (k / hb)))
                    gl_.set(xq, tp - 1 - k, grass_pal[min(2, k * 3 // hb)])
            plants.append(sway(gl_, cx, tp, prr.uniform(3, 5), prr.uniform(6, 9), prr.uniform(0, 8)))
        elif tot > 0:
            gl_ = Layer()
            for bl in range(prr.randint(2, 4)):
                hb = prr.randint(3, 6)
                lean = prr.choice([-1, 1]) * prr.uniform(0.1, 0.35)
                for k in range(hb):
                    gl_.set(int(round(cx + bl - 1 + lean * k)), tp - 1 - k, grass_pal[min(2, k * 3 // hb)])
            plants.append(sway(gl_, cx, tp, prr.uniform(3, 6), prr.uniform(4.5, 7), prr.uniform(0, 6)))
        else:
            # a quiet week: a weathered rock, sometimes with a sea star
            for dx in range(-2, 3):
                for dy in range(0, 3):
                    if abs(dx) + dy <= 3 and not (dy == 2 and abs(dx) == 2):
                        life.set(cx + dx, tp - 1 - (2 - dy), rock_pal[2 if dy == 0 and dx < 1 else 1 if dy < 2 else 0])
            if prr.random() < 0.5:
                for (dx, dy) in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
                    life.set(cx + 1 + dx, tp - 3 + dy, L('#d8743a') if (dx, dy) != (0, 0) else L('#f0a060'))
    css.append('@keyframes sw{from{transform:skewX(calc(var(--a) * -1))}to{transform:skewX(var(--a))}}')

    # shafts of light
    shafts = ''
    if not night:
        polys = []
        for k in range(6):
            x0 = 30 + k * 72 + prnd.uniform(-12, 12)
            wdt = prnd.uniform(6, 16)
            polys.append('<polygon points="%g,0 %g,0 %g,%d %g,%d"/>' % (x0, x0 + wdt, x0 + wdt + 40, 120, x0 + 34, 120))
        shafts = '<g fill="url(#shaft)" style="mix-blend-mode:screen" opacity="%g">%s</g>' % (
            (0.45 if phase == 'day' else 0.3) * deep_looks.LOOKS[deep_looks.LOOK].get('shafts', 1.0), ''.join(polys))
    motes = [Layer(), Layer(), Layer()]
    for k in range(70 if night else 22):
        x, y = prnd.randrange(W), prnd.randrange(16, 96)
        motes[k % 3].set(x, y, '#7ff7e0' if night else hmix(DEEP[phase][0], '#ffffff', .5))

    fish = []
    for k, (spr, y, nf, dur) in enumerate(((FISH, 30, 6, 80), (FISH2, 70, 5, 58))):
        fl = Layer()
        for j in range(nf):
            x = 40 + j * 9 + (j % 2) * 3 + k * 180
            for off in (0, W):
                lay, _ = sprite_layer(spr.flipped(), x + off, y + (j % 3) * 3, L, P)
                fl.px.update(lay.px)
        css.append('@keyframes f%d{to{transform:translateX(-%dpx)}}.f%d{animation:f%d %ds steps(%d) infinite}'
                   % (k, W, k, k, dur, W))
        fish.append(fl.svg('class="f%d"' % k))

    # ---- the BlueROV2, its DVL / multibeam fan, and the lit seabed swath
    sx, sy = 0, 30
    rov, _ = sprite_layer(BLUEROV, sx, sy, L, P)
    pa_, _ = sprite_layer(BR3_PROP_A, sx, sy, L, P)
    pb_, _ = sprite_layer(BR3_PROP_B, sx, sy, L, P)
    lights = Layer()
    for (x, y) in ((52, 3), (52, 23)):
        lights.set(sx + x, sy + y, '#fffbe0')
    thr = [Layer(), Layer()]
    for f in range(2):
        for k in range(1, 10):
            if (k + f) % 3 == 0:
                thr[f].set(sx + 3 - k, sy + 16 + (k % 2), hmix('#ffffff', DEEP[phase][1], .45 + k * 0.05))
    tethers = []
    for fi, (sag, sw_) in enumerate(((10, 18), (11.5, 19.5), (9, 17))):
        tl_ = Layer()
        for k in range(240):
            t_ = k / 239
            x = sx + 1 - 70 * t_ - sw_ * math.sin(t_ * math.pi)
            y = sy + 12 - (sy + 12) * t_ + sag * math.sin(t_ * math.pi) + 1.2 * math.sin(t_ * 9 + fi * 2.1) * t_
            tl_.set(int(round(x)), int(round(y)), hmix('#d8d2b8', DEEP[phase][1], 0.25 + 0.5 * t_))
        tethers.append(tl_)
    css.append(blink('te0', 6.0, 0, 25) + blink('te2', 6.0, 50, 75) +
               '@keyframes te1{0%{opacity:0}25%{opacity:1}50%{opacity:0}75%{opacity:1}100%{opacity:1}}'
               '.te1{animation:te1 6s step-end infinite;opacity:0}')
    tether_svg = ''.join(t.svg('class="te%d"' % i) for i, t in enumerate(tethers))
    ax_, ay_ = sx + 26, sy + 25                   # DVL transducer, under the frame
    fan_h = BED - ay_
    spread = 46
    # pixel fan: ordered-dither density falls off with depth, brighter edges
    cone_l = Layer()
    for y in range(ay_ + 1, ay_ + fan_h + 1):
        k = (y - ay_) / fan_h
        half = spread * k
        dens = 0.42 * (1 - k) ** 1.2 + 0.06
        for x in range(int(ax_ - half), int(ax_ + half) + 1):
            edge = abs(abs(x - ax_) - half) < 1
            if edge and (y % 2 == 0):
                cone_l.set(x, y, '#9ffcff')
            elif b[y % H, x % W] < dens:
                cone_l.set(x, y, '#5fe8f0')
    # sweeping ping: 9 pixel rays, played back and forth in steps
    rays = []
    angs = [-20, -15, -10, -5, 0, 5, 10, 15, 20]
    seq = list(range(9)) + list(range(7, 0, -1))
    for ri, ang in enumerate(angs):
        rl = Layer()
        a_ = math.radians(ang)
        for k in range(fan_h):
            x = int(round(ax_ + math.tan(a_) * k))
            y = ay_ + 1 + k
            if k % 3 != 2:
                rl.set(x, y, '#e8ffff' if k < fan_h * 0.6 else '#9ffcff')
        slots = [si for si, v in enumerate(seq) if v == ri]
        n = len(seq)
        kf = '@keyframes sw%d{0%%{opacity:0}' % ri
        for si in slots:
            kf += '%.2f%%{opacity:1}%.2f%%{opacity:0}' % (si / n * 100, (si + 1) / n * 100)
        kf += '100%{opacity:0}}'
        css.append(kf + '.sw%d{animation:sw%d 2.4s step-end infinite;opacity:0}' % (ri, ri))
        rays.append(rl.svg('class="sw%d"' % ri))
    apex = Layer()
    for (x, y) in ((ax_, ay_), (ax_ + 1, ay_), (ax_, ay_ + 1), (ax_ + 1, ay_ + 1)):
        apex.set(x, y, '#e8ffff')
    cone = cone_l.svg('opacity=".55"') + ''.join(rays) + apex.svg() + apex.svg('filter="url(#b1)"')
    pings = []
    for r_i, r in enumerate((6, 12, 18, 24)):
        pl = Layer()
        for x, y in ring(sx + 53, sy + 11, r):
            if x > sx + 52:
                pl.set(x, y, '#9ffcff')
        # split each ring into 3 pixel groups that fade out at staggered times: the ping dissolves
        grp = [Layer(), Layer(), Layer()]
        for (x, y), c in pl.px.items():
            grp[(x * 7 + y * 13 + r_i * 5) % 3].set(x, y, c)
        pings.append(''.join(g.svg('class="p%d g%d"' % (r_i, gi)) for gi, g in enumerate(grp)))
    head = ''
    if night or phase in ('dusk', 'dawn'):
        hl = Layer()
        for ly0 in (sy + 3, sy + 23):
            for x in range(sx + 53, sx + 111):
                k = x - sx - 53
                spr_ = k * 0.2
                for y in range(int(ly0 - spr_), int(ly0 + spr_) + 1):
                    if 0 <= y < H and b[y, x % W] < 0.55 * (1 - k / 58):
                        hl.set(x, y, '#fff6c8')
        head = hl.svg('opacity=".42" filter="url(#b1)"')
    travel = W + 62
    sub_motion = ('<animateTransform attributeName="transform" type="translate" calcMode="discrete" values="%s" '
                  'dur="%gs" repeatCount="indefinite"/>') % (';'.join('%d 0' % (-58 + k) for k in range(travel)), T_LOOP)
    css.append('@keyframes sb{0%{transform:translateY(0)}50%{transform:translateY(1px)}}.sb{animation:sb 2.4s step-end infinite}')
    # the swath the multibeam paints on the seabed: bright under the fan, fading behind it
    swath = Layer()
    for x in range(W):
        t0 = int(top[x])
        swath.set(x, t0 - 1, '#9ffcff')
        swath.set(x, t0, '#e8ffff')
        for yk in range(1, 5):
            if (x + yk) % 2 == 0:
                swath.set(x, t0 + yk, '#5fe8f0')
    water_clip = ''.join('<rect x="%d" y="0" width="1" height="%d"/>' % (x, int(top[x]) - 1) for x in range(W))
    sweep_defs = ('<clipPath id="wc">%s</clipPath>'
                  '<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7df9ff" stop-opacity=".55"/>'
                  '<stop offset=".6" stop-color="#7df9ff" stop-opacity=".16"/><stop offset="1" stop-color="#7df9ff" stop-opacity=".05"/></linearGradient>'
                  '<linearGradient id="swg" x1="0" y1="0" x2="1" y2="0">'
                  '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".3" stop-color="#fff" stop-opacity="0"/>'
                  '<stop offset=".3" stop-color="#fff" stop-opacity=".15"/><stop offset=".5" stop-color="#fff" stop-opacity=".15"/>'
                  '<stop offset=".5" stop-color="#fff" stop-opacity=".4"/><stop offset=".7" stop-color="#fff" stop-opacity=".4"/>'
                  '<stop offset=".7" stop-color="#fff" stop-opacity="1"/><stop offset=".92" stop-color="#fff" stop-opacity="1"/>'
                  '<stop offset=".92" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                  '<mask id="swm" maskUnits="userSpaceOnUse" x="0" y="0" width="%d" height="%d">'
                  '<rect x="-190" y="0" width="240" height="%d" fill="url(#swg)">'
                  '<animateTransform attributeName="transform" type="translate" values="%s" dur="%gs" calcMode="discrete" repeatCount="indefinite"/>'
                  '</rect></mask>') % (water_clip, W, H, H, ';'.join('%d 0' % (-58 + 26 + k) for k in range(W + 62)), T_LOOP)
    swath_svg = ('<g mask="url(#swm)">%s%s</g>' % (swath.svg('filter="url(#b1)" opacity=".5"'), swath.svg()))

    # ---- sonar returns, synchronised with the sub's pass over each week
    css.append('@keyframes ret{0%{opacity:0;transform:translateY(0)}1%{opacity:1}4%{opacity:1;transform:translateY(-4px)}'
               '5.5%{opacity:0;transform:translateY(-5px)}100%{opacity:0}}'
               '@keyframes flare{0%{opacity:0}1%{opacity:1}6%{opacity:0}100%{opacity:0}}')
    returns = []
    ranked = sorted(range(n), key=lambda i: -totals[i])
    best = set(ranked[:4])
    med = sorted(totals)[len(totals) // 2]
    cand = sorted(set(i for i in range(n) if totals[i] >= med and i % 3 == 0) | best, key=lambda i: -totals[i])
    labelled = set()
    for i in cand:
        if all(abs(i - j) > 2 for j in labelled):
            labelled.add(i)
    for i, w in enumerate(weeks):
        cx = (i + 0.5) * step
        t_i = (cx - 26 + 58) * T_LOOP / travel
        fl = Layer()
        for dd in range(7):
            xo, y0, pw, ph = pos[(i, dd)]
            for dx in range(pw):
                for dy in range(ph):
                    fl.set(xo + dx, y0 + dy, '#f2fffb' if w['days'][dd] else '#5a8a90')
        tp = int(top[min(W - 1, int(cx))])
        for y in range(tp - 1, pos[(i, 0)][1]):
            if y % 2 == 0:
                fl.set(int(cx), y, '#9ffcff')
        lab = Layer()
        if totals[i] and i in labelled:
            ly = tp - 14 - (i % 3) * 6 - (4 if i in best else 0)
            pixel_text(lab, '+%d' % totals[i], fonts.SEMI(), 10,
                       int(cx), ly, '#fff3c8' if i in best else '#d8fff6', align='center', tracking=0.5,
                       shadow=hmix(DEEP[phase][-1], '#000000', .4))
        s0 = (t_i / T_LOOP - 0.02) % 1.0

        def window(s, ln):
            e = s + ln
            if e <= 1:
                return 'values="0;1;0" keyTimes="0;%.4f;%.4f"' % (max(s, 1e-4), e)
            return 'values="1;0;1" keyTimes="0;%.4f;%.4f"' % (e - 1, s)
        ani = '<animate attributeName="opacity" calcMode="discrete" %s dur="%gs" repeatCount="indefinite"/>'
        rise = ''
        if s0 + 0.06 < 1:
            ks = [0] + [s0 + 0.011 * j for j in range(1, 5)] + [s0 + 0.06]
            rise = ('<animateTransform attributeName="transform" type="translate" calcMode="discrete" '
                    'values="0 0;0 -1;0 -2;0 -3;0 -4;0 0" keyTimes="%s" dur="%gs" repeatCount="indefinite"/>'
                    % (';'.join('%.4f' % k for k in ks), T_LOOP))
        returns.append('<g opacity="0" filter="url(#b1)">%s%s</g><g opacity="0">%s%s</g><g opacity="0">%s%s%s</g>' % (
            ani % (window(s0, 0.05), T_LOOP), fl.paths(), ani % (window(s0, 0.05), T_LOOP), fl.paths(),
            ani % (window(s0, 0.055), T_LOOP), rise, lab.paths() if lab.px else ''))

    # sonar pings: each ring flashes on as the wave reaches it, then dissipates pixel-group by pixel-group
    for i in range(4):
        st, peak = i * 12, 1.0 - 0.2 * i
        for g in range(3):
            end = st + 16 + 9 * g
            css.append('@keyframes p%dg%d{0%%{opacity:0}%g%%{opacity:0}%g%%{opacity:%g}%g%%{opacity:0}100%%{opacity:0}}'
                       '.p%d.g%d{animation:p%dg%d 2s linear infinite;opacity:0}'
                       % (i, g, st, st + 1.5, peak, end, i, g, i, g))
    css += [blink('pa', .16, 0, 50), blink('pb', .16, 50, 100), blink('ta', .3, 0, 50), blink('tb', .3, 50, 100),
            blink('m0', 2.9, 0, 55), blink('m1', 2.1, 25, 80), blink('m2', 3.7, 45, 95),
            '@keyframes beam{0%{opacity:0}10%{opacity:.5}60%{opacity:.22}100%{opacity:0}}.beam{animation:beam 2s linear infinite}']

    # ---- HUD in hard-edged pixel type (Inter for values, DejaVu for small labels)
    INTER = fonts.SEMI()
    lp = cal.get('last_push', {})
    total = sum(totals)
    lab_c, val_c = '#7df9ff', hmix(DEEP[phase][0], '#ffffff', .85)
    lab_r = deep_looks.LOOKS[deep_looks.LOOK].get('hud_r', lab_c)   # right-hand labels
    dim_c = hmix(DEEP[phase][0], '#ffffff', .5)
    sh_c = hmix(DEEP[phase][-1], '#000000', .5)
    hud = Layer()
    draw_text(hud, 7, 5, 'SONAR LOG', lab_c, font='5', spacing=2)
    pixel_text(hud, 'Last push \u00b7 %s \u00b7 %s' % (lp.get('repo', '').split('/')[-1], lp.get('when', '')),
               INTER, 10, 7, 16, val_c, tracking=0.5, shadow=sh_c)
    _, tw_ = text_cells('THIS YEAR', '5', spacing=2)
    draw_text(hud, W - 7 - tw_, 5, 'THIS YEAR', lab_r, font='5', spacing=2)
    pixel_text(hud, '%s commits \u00b7 best week %d' % (format(total, ','), max(totals)),
               INTER, 10, W - 7, 16, val_c, align='right', tracking=0.5, shadow=sh_c)
    if CLOCK:
        clock_hud(hud, phase, lab_c, lab_r, val_c, sh_c, INTER)
    streak, busiest = cal_stats(weeks)
    for txt, val, right in (('STREAK', '%d DAY%s' % (streak, '' if streak == 1 else 'S'), False),
                            ('BUSIEST', busiest, True)):
        _, lw = text_cells(txt + ' ', '5', spacing=2)
        _, vw = text_cells(val, '5', spacing=2)
        x0 = W - 7 - lw - vw if right else 7
        draw_text(hud, x0, H - 11, txt, lab_r if right else lab_c, font='5', spacing=2, shadow=sh_c)
        draw_text(hud, x0 + lw, H - 11, val, val_c, font='5', spacing=2, shadow=sh_c)
    hud_svg = '<rect x="0" y="0" width="%d" height="26" fill="url(#hudfade)"/>' % W + hud.svg()

    look_svg = deep_looks.extras(deep_looks.LOOK, phase, W, H, top, totals, step, DEEP[phase][1], css)
    bloom_src = png_uri(ecol, alpha=emis)
    bloom = ('<image width="%d" height="%d" href="%s" filter="url(#b1)" style="mix-blend-mode:screen" opacity="%g"/>'
             '<image width="%d" height="%d" href="%s" filter="url(#b2)" style="mix-blend-mode:screen" opacity="%g"/>'
             ) % (W, H, bloom_src, 0.9 if night else 0.6, W, H, bloom_src, 0.7 if night else 0.4)
    body = ('<image width="%d" height="%d" href="%s" style="image-rendering:pixelated"/>' % (W, H, png_uri(img)) +
            shafts + ''.join(fish) + ''.join(m.svg('class="m%d"' % i) for i, m in enumerate(motes)) +
            ''.join(plants) + life.svg() + look_svg + bloom +
            swath_svg +
            '<g clip-path="url(#wc)"><g>%s<g class="sb">%s</g></g></g>' % (sub_motion, cone) +
            '<g>' + sub_motion + '<g class="sb">%s%s%s%s%s%s%s%s%s%s</g></g>' % (
                head, tether_svg, thr[0].svg('class="ta"'), thr[1].svg('class="tb"'), rov.paths(),
                pa_.svg('class="pa"'), pb_.svg('class="pb"'),
                lights.svg(), lights.svg('filter="url(#b1)"'), ''.join(pings)) +
            ''.join(returns) + hud_svg +
            '<rect width="%d" height="%d" fill="url(#vig)"/>' % (W, H))
    defs = sweep_defs + ('<linearGradient id="hudfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".35"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>' +
            '<filter id="b1" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2"/></filter>'
            '<filter id="b2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>'
            '<linearGradient id="shaft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6dc" stop-opacity=".55"/>'
            '<stop offset="1" stop-color="#fff6dc" stop-opacity="0"/></linearGradient>'
            '<radialGradient id="vig" cx=".5" cy=".35" r=".85"><stop offset=".6" stop-color="#000" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#000" stop-opacity=".35"/></radialGradient>')
    doc = svg_doc(W, H, body, style=''.join(css), defs=defs, corner=CORNER,
                   title='My GitHub contributions as a seabed, scanned by a BlueROV2')
    return deep_looks.recolor(deep_looks.LOOK, doc)


if __name__ == '__main__':
    import sys
    cal = load_calendar()
    for ph in (sys.argv[1:] or PH):
        s = render(ph, cal)
        open('../assets/deep-%s.svg' % ph, 'w').write(s)
        print(ph, len(s) // 1024, 'KB')
