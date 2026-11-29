"""Alternative CRANE 'sim views' for the hero: what the robots' sensors see.
lidar    : depth-coloured point cloud on black, scan rings on the water
thermal  : ironbow infrared camera, hot motors and lights, cold snow
seg      : semantic segmentation, flat class colours, outlines and detections
Each returns an SVG fragment the same size as the scene; the real scene dissolves into it."""
import math

import numpy as np

from engine import Layer, draw_text, text_cells, mix as hmix
from paint import bay, hexa, ramp, band, flat, fbm, mix, png_uri

TURBO = ['#30123b', '#4662d7', '#36aaf9', '#1ae4b6', '#72fe5e', '#c8ef34', '#faba39', '#f66b19', '#ca2a04']
IRON = ['#00000a', '#1a0042', '#4a0a78', '#8a1478', '#c8305a', '#ee6428', '#ffa31a', '#ffd95a', '#fffbe0']
SEG = {0: '#1f3f78', 1: '#4a3f7a', 2: '#7a5aa8', 'snow': '#c6b8f0', 3: '#2e8a4e', 4: '#a8963c', 5: '#b8642c',
       6: '#d0504a', 7: '#145a34', 8: '#1a6ab0', 'robot': '#ff5ad8', 'buoy': '#ffd23a', 'boat': '#ff5ad8',
       'drone': '#ff9a2a'}


def depth_map(ids, W, H, HZ):
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    d = np.full((H, W), np.nan)
    d[ids == 1] = 0.95
    d[ids == 2] = 0.85 + (yy[ids == 2] - 40) / 900
    far_forest = (ids == 3) & (yy > HZ - 16) & (xx > 70)
    d[far_forest] = 0.7
    near_forest = (ids == 3) & ~far_forest
    d[near_forest] = 0.22
    d[ids == 4] = 0.42 - np.clip(yy[ids == 4] - HZ, 0, None) / 260
    d[ids == 5] = 0.38
    d[ids == 6] = 0.4
    d[ids == 7] = 0.04
    w = ids == 8
    d[w] = 0.78 - (yy[w] - HZ) / (H - HZ) * 0.7
    return d


def sprite_mask(spr, x, y, mask):
    for i, j, ch in spr.cells():
        if 0 <= y + j < mask.shape[0] and 0 <= x + i < mask.shape[1]:
            mask[y + j, x + i] = True


def hud(layer, W, title, sub, col):
    _, w1 = text_cells(title, '5')
    draw_text(layer, W - 8 - w1, 7, title, col, font='5')
    _, w2 = text_cells(sub, '3')
    draw_text(layer, W - 8 - w2, 17, sub, hmix(col, '#000000', .3), font='3')
    for (cx, cy, dx, dy) in ((2, 2, 1, 1), (W - 3, 2, -1, 1), (2, 197, 1, -1), (W - 3, 197, -1, -1)):
        for k in range(7):
            layer.set(cx + k * dx, cy, col)
            layer.set(cx, cy + k * dy, col)


def render_sim(style, S, phase, consts):
    W, H, HZ = consts['W'], consts['H'], consts['HZ']
    ids, img = S['ids'], S['img']
    BOAT, DRONE, ROTOR_A = consts['BOAT'], consts['DRONE'], consts['ROTOR_A']
    bx, by = consts['BOAT_XY']
    b = bay(H, W)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    lum = img.mean(axis=2) / 255.0
    robots = np.zeros((H, W), bool)
    for spr, x, y in consts['STATIC_ROBOTS']:
        sprite_mask(spr, x, y, robots)
    buoys = np.zeros((H, W), bool)
    for spr, x, y, *_ in consts['BUOYS']:
        sprite_mask(spr, x, y, buoys)
    depth = depth_map(ids, W, H, HZ)
    depth[robots] = 0.36
    depth[buoys] = 0.5
    over = Layer()
    anim = []

    def animated(paint_fn):
        """paint_fn(layer, sprite, x, y) for drones (hovering) and the boat (bobbing)."""
        for x, y, delay in consts['DRONES']:
            dl = Layer()
            paint_fn(dl, DRONE, x, y + 1, 'drone')
            paint_fn(dl, ROTOR_A, x, y, 'drone')
            anim.append('<g class="hov" style="animation-delay:%gs">%s</g>' % (-delay, dl.paths()))
        bl = Layer()
        paint_fn(bl, BOAT, bx, by, 'boat')
        anim.append('<g class="bob">%s</g>' % bl.paths())

    if style == 'lidar':
        out = np.zeros((H, W, 3)) + hexa('#04060b')
        alpha = np.ones((H, W))
        has = ~np.isnan(depth)
        dd = np.nan_to_num(depth, nan=1.0)
        # scan lines: denser rows far away, sparser up close; vertical faces sampled in columns
        rowstep = np.where(dd < 0.3, 4, np.where(dd < 0.6, 3, 2))
        pts = has & ((yy.astype(int) % rowstep) == 0) & ((xx.astype(int) + (yy.astype(int) // rowstep)) % 2 == 0)
        pts |= (robots | buoys) & ((xx + yy).astype(int) % 2 == 0)
        col = ramp(TURBO[::-1], np.clip(dd, 0, 1))
        out[pts] = col[pts] * (0.55 + 0.45 * (1 - dd[pts]))[:, None]
        # range rings on the water around the boat's lidar
        lx, ly = bx + 24, by + 4
        rr = np.hypot((xx - lx) / 1.0, (yy - ly) * 3.2)
        rings = (ids == 8) & (np.abs((rr % 26) - 13) > 12.2) & ((xx.astype(int)) % 2 == 0)
        out[rings] = mix(out[rings], hexa('#36aaf9'), 0.55)
        base = '<image width="%d" height="%d" href="%s" style="image-rendering:pixelated"/>' % (W, H, png_uri(out))

        def pf(layer, spr, x, y, kind):
            for i, j, ch in spr.cells():
                if (i + j) % 2 == 0:
                    layer.set(x + i, y + j, TURBO[-2] if kind == 'boat' else TURBO[-3])
        animated(pf)
        hud(over, W, 'CRANE  LIDAR', '32 CH  /  10 HZ  /  1.2M PTS', '#36aaf9')
        return base + ''.join(anim) + over.svg()

    if style == 'thermal':
        t = np.zeros((H, W))
        sky = ids == 0
        t[sky] = 0.06 + 0.1 * (yy[sky] / HZ)
        src = S['P']['sun'] or S['P']['moon']
        if S['P']['sun']:
            sx_, sy_ = src[0], src[1]
            g = np.exp(-np.hypot(xx - sx_, yy - sy_) / 9)
            t = np.where(sky, np.maximum(t, g * 1.05), t)
        day = phase == 'day'
        t[ids == 1] = 0.16
        fuji = ids == 2
        t[fuji] = np.where(lum[fuji] > 0.62, 0.03, 0.22 + (0.12 if day else 0))
        t[ids == 3] = 0.34
        t[ids == 4] = 0.56 if day else 0.4 if phase != 'night' else 0.3
        t[ids == 5] = 0.42
        t[ids == 6] = 0.48
        t[ids == 7] = 0.3
        w = ids == 8
        t[w] = 0.24 + (fbm(H, W, [(2, 14), (1, 5)], 3)[w] - 0.5) * 0.06
        t[robots] = 0.72
        t[buoys] = 0.3
        hot = S['emis'] > 0.6
        t[hot & ~sky] = 0.96
        t += (fbm(H, W, [(3, 3)], 8) - 0.5) * 0.05
        out = ramp(IRON, band(np.clip(t, 0, 1), 18, b))
        base = '<image width="%d" height="%d" href="%s" style="image-rendering:pixelated"/>' % (W, H, png_uri(out))

        def pf(layer, spr, x, y, kind):
            for i, j, ch in spr.cells():
                hotness = 0.9 if ch in 'yLRNrkd' else 0.78
                if kind == 'boat' and j >= 13:
                    hotness = 0.7
                c = ramp(IRON, np.array([hotness]))[0]
                layer.set(x + i, y + j, '#%02x%02x%02x' % tuple(int(v) for v in c))
        animated(pf)
        # crosshair + spot temperature on the boat
        cx, cy = bx + 28, by + 10
        for k in range(-6, 7):
            if abs(k) > 2:
                over.set(cx + k, cy, '#ffffff')
                over.set(cx, cy + k, '#ffffff')
        draw_text(over, cx + 5, cy - 9, '41.6C', '#ffffff', font='3')
        # temperature scale
        for i in range(60):
            c = ramp(IRON, np.array([i / 59]))[0]
            for k in range(3):
                over.set(W - 70 + i, 26 + k, '#%02x%02x%02x' % tuple(int(v) for v in c))
        draw_text(over, W - 70, 31, '-4C', '#c8c8c8', font='3')
        draw_text(over, W - 22, 31, '58C', '#c8c8c8', font='3')
        hud(over, W, 'CRANE  THERMAL', 'LWIR 7.5-14 UM  /  IRONBOW', '#ffd95a')
        return base + ''.join(anim) + over.svg()

    if style == 'seg':
        cls = np.zeros((H, W), object)
        out = np.zeros((H, W, 3))
        for k in (0, 1, 3, 4, 5, 6, 7, 8):
            out[ids == k] = hexa(SEG[k])
        fuji = ids == 2
        out[fuji] = hexa(SEG[2])
        out[fuji & (lum > 0.62)] = hexa(SEG['snow'])
        out[robots] = hexa(SEG['robot'])
        out[buoys] = hexa(SEG['buoy'])
        # class outlines
        key = (out[..., 0] * 65536 + out[..., 1] * 256 + out[..., 2])
        edge = np.zeros((H, W), bool)
        edge[:, 1:] |= key[:, 1:] != key[:, :-1]
        edge[1:, :] |= key[1:, :] != key[:-1, :]
        out[edge] = out[edge] * 0.55
        base = '<image width="%d" height="%d" href="%s" style="image-rendering:pixelated"/>' % (W, H, png_uri(out))

        def pf(layer, spr, x, y, kind):
            cells = set((i, j) for i, j, _ in spr.cells())
            for i, j in cells:
                c = SEG[kind]
                if any(n not in cells for n in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1))):
                    c = hmix(c, '#000000', .45)
                layer.set(x + i, y + j, c)
        animated(pf)

        def box(x0, y0, x1, y1, col, label):
            for x in range(x0, x1 + 1):
                if (x - x0) % 2 == 0:
                    over.set(x, y0, col); over.set(x, y1, col)
            for y in range(y0, y1 + 1):
                if (y - y0) % 2 == 0:
                    over.set(x0, y, col); over.set(x1, y, col)
            _, wl = text_cells(label, '3')
            for x in range(x0, x0 + wl + 3):
                for y in range(y0 - 7, y0):
                    over.set(x, y, col)
            draw_text(over, x0 + 2, y0 - 6, label, '#000000', font='3')
        box(bx - 2, by - 2, bx + BOAT.w + 1, by + BOAT.h + 1, SEG['boat'], 'USV .99')
        for i, (x, y, _) in enumerate(consts['DRONES']):
            box(x - 2, y - 2, x + DRONE.w + 1, y + DRONE.h + 2, SEG['drone'], 'UAV .9%d' % (7 - i))
        for spr, x, y, *_ in consts['BUOYS']:
            box(x - 1, y - 1, x + spr.w, y + spr.h, SEG['buoy'], 'BUOY')
        box(343, 79, 385, 104, SEG['robot'], 'UGV X2 .96')
        # legend on a dark strip
        for x in range(4, 300):
            for y in range(H - 15, H - 4):
                over.set(x, y, '#0a0e18')
        lx = 8
        for name, c in (('SKY', SEG[0]), ('TERRAIN', SEG[2]), ('VEGETATION', SEG[3]), ('WATER', SEG[8]),
                        ('STRUCTURE', SEG[6]), ('ROBOT', SEG['robot'])):
            for x in range(lx, lx + 5):
                for y in range(H - 12, H - 7):
                    over.set(x, y, c)
            lx += 7 + draw_text(over, lx + 7, H - 12, name, '#e8ecf2', font='3') + 6
        hud(over, W, 'CRANE  SEGMENTATION', 'PER-PIXEL CLASSES  /  LIVE', '#ff5ad8')
        return base + ''.join(anim) + over.svg()
    raise ValueError(style)
