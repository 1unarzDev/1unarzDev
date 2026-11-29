from engine import Sprite, F3

F3['·'] = '000 000 010 000 000'

BOAT = Sprite([
    "........................y",
    ".......................ddd...............k",
    "......................dDDDd..............k",
    "......................kkkkk..............k",
    "......................DyyyD.....R........k",
    "......................kkkkk.....R........k",
    ".......................ddd......Y.......kkk",
    "........................d.......Y........d",
    "........................d.......N........d....ccccc",
    "........................d.......N........d....cCCyc",
    "...........bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbdd",
    "...........bBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBb",
    "...........bBBmmmBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBb.kkk",
    "...........bttttttttttttttttttttttttttttttttttttbkd",
    "........gggggggggggggggggggggggggggggggggggggggggggg",
    ".........d.....d.....................d.....d",
    "........d.......d...................d.......d",
    ".......d.........d.................d.........d",
    "......d...........d...............d...........d",
    "...wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww",
    ".wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww",
    "wooooooooooooooooooooooooooooooooooooooooooooooooooooow",
    ".gggggggggggggggggggggggggggggggggggggggggggggggggggggg",
    "...gggggggggggggggggggggggggggggggggggggggggggggggggg",
], {'k': '#1c1f26', 'd': '#4a5160', 'D': '#6b7385', 'g': '#9aa3b2', 'w': '#eef1f5', 'o': '#3f6aa8',
    'm': '#eef1f5', 't': '#3f6aa8',  # m: tag on the electronics box, t: the box's bottom trim
    'b': '#2d4a7a', 'B': '#3f6aa8', 'y': '#ffe066', 'c': '#20242c', 'C': '#5a6478',
    'R': '#ff4040', 'Y': '#ffcf33', 'N': '#3bff7a'}, emissive='yRYN')

DRONE = Sprite([
    "...k.........k...",
    "..kkkkwwwwwkkkk..",
    "......wbbbw......",
    "......kyyyk......",
    ".....k.....k.....",
    "....kk.....kk....",
], {'k': '#1c1f26', 'w': '#e8ecf2', 'b': '#3f6aa8', 'y': '#7dfcff'}, emissive='y')
ROTOR_A = Sprite(["rrrrrr.....rrrrrr"], {'r': '#d5dde8'})
ROTOR_B = Sprite([".rrrr.......rrrr."], {'r': '#aab6c6'})

SUB = Sprite([
    "........kkk..............kkk......",
    "........kdk..............kdk......",
    "...dddddddddddddddddddddddddddd...",
    "..dwwwwwwwwwwwwwwwwwwwwwwwwwwwwd..",
    ".dwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwcc",
    ".dwoooooooooooooooooooooooooooowcy",
    ".dwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwcc",
    "..dwwwwwwwwwwwwwwwwwwwwwwwwwwwwd..",
    "...dddddddddddddddddddddddddddd...",
    ".....kdk..................kdk.....",
    "....kkkkk................kkkkk....",
], {'k': '#1c1f26', 'd': '#3a4150', 'w': '#cfe6f0', 'o': '#ffb02e', 'c': '#20242c', 'y': '#fff27a'},
    emissive='y')
PROP_A = Sprite(["k", ".", "k"], {'k': '#1c1f26'})
PROP_B = Sprite([".", "k", "."], {'k': '#1c1f26'})


def rover(body, light):
    return Sprite([
        "...y..........",
        "...d..........",
        ".tttttttttttt.",
        ".tTTTTTTTTTTtm",
        ".tTcTTTTTTTTtm",
        ".tttttttttttt.",
        "dkkkdddddkkkd.",
        ".kgk.....kgk..",
        "..k.......k...",
    ], {'y': '#7dfcff', 'd': '#4a5160', 't': body, 'T': light, 'c': '#1c1f26', 'm': '#c0c6d0',
        'k': '#1c1f26', 'g': '#9aa3b2'}, emissive='y')


ROVER_A = rover('#2fa597', '#5fd6c6')
ROVER_B = rover('#e0664f', '#ff9479').flipped()

ARM = Sprite([
    ".......k.k..",
    "......kook..",
    "......oo....",
    ".....oo.....",
    "....oo......",
    "...koOk.....",
    "...oo.......",
    "...oo.......",
    "...oo.......",
    "..koOk......",
    "..dddd......",
    ".dddddd.....",
], {'k': '#1c1f26', 'o': '#ff8c3a', 'O': '#c9561a', 'd': '#4a5160'})

LAMP = Sprite([".yyy.", "kkkkk"] + ["..k.."] * 12, {'y': '#ffe9a8', 'k': '#2a2420'}, emissive='y')

RUN_A = Sprite([
    "..hh..",
    "..hs..",
    ".rrr..",
    "s.rr.s",
    "..rr..",
    "..pp..",
    ".p..p.",
    "s....s",
    "w....w",
], {'h': '#1e1a1a', 's': '#e8b48a', 'r': '#ff5a4f', 'p': '#2b2f3a', 'w': '#f4f4f4'})
RUN_B = Sprite([
    "..hh..",
    "..hs..",
    "..rr..",
    ".srrs.",
    "..rr..",
    "..pp..",
    "..pp..",
    "..ss..",
    "..ww..",
], RUN_A.pal)


def buoy(main, hi):
    return Sprite([
        "..k..",
        ".kRk.",
        ".RrR.",
        "RRrRR",
        "RwwwR",
        "RRRRR",
        ".kkk.",
    ], {'k': '#1c1f26', 'R': main, 'r': hi, 'w': '#f3f3f3'})


BUOY_R = buoy('#e8343a', '#ff8a8a')
BUOY_G = buoy('#1fae5b', '#7ff0a8')
BALL_Y = Sprite([".YYY.", "YyYYY", "YYYYY", ".YYY."], {'Y': '#ffc928', 'y': '#fff1a8'})

FISH = Sprite(["..ff.", "fffFe", "..ff."], {'f': '#ff9b4a', 'F': '#ffd07a', 'e': '#1c1f26'})
FISH2 = Sprite([".pp..", "pPppe", ".pp.."], {'p': '#7ad7ff', 'P': '#c8f1ff', 'e': '#1c1f26'})

# 11x11 kanji for the hanko
TERA = [
    ".....#.....",
    "..#######..",
    ".....#.....",
    "###########",
    "........#..",
    "###########",
    "........#..",
    "..#.....#..",
    "...#....#..",
    "........#..",
    "......###..",
]
I_WELL = [
    "...#...#...",
    "...#...#...",
    "###########",
    "...#...#...",
    "...#...#...",
    "...#...#...",
    "###########",
    "...#...#...",
    "..#....#...",
    ".#.....#...",
    "#......#...",
]


def bluerov2():
    """Side view of a BlueROV2-style vehicle facing right: black HDPE frame, blue fairings
    over buoyancy foam, clear 4" electronics tube with aluminium caps and camera dome,
    3" battery tube below, T200 thrusters, lights, ballast."""
    w, h = 46, 24
    g = [['.'] * w for _ in range(h)]

    def rect(x0, y0, x1, y1, ch):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < w and 0 <= y < h:
                    g[y][x] = ch
    # blue fairings (two, with a seam)
    rect(9, 0, 21, 0, 'f'); rect(24, 0, 36, 0, 'f')
    rect(8, 1, 22, 2, 'F'); rect(23, 1, 37, 2, 'F')
    rect(8, 3, 22, 3, 'B'); rect(23, 3, 37, 3, 'B')
    # frame side panel
    rect(5, 4, 40, 20, 'K')
    rect(5, 4, 40, 4, 'k')
    # cut-outs revealing the tubes
    rect(8, 6, 36, 11, '_')
    rect(11, 14, 32, 17, '_')
    # 4" main tube: caps, acrylic, electronics, dome + camera
    rect(8, 6, 9, 11, 'A'); rect(8, 11, 9, 11, 'a')
    rect(10, 6, 35, 11, 'T'); rect(10, 6, 35, 6, 'W'); rect(10, 11, 35, 11, 't')
    rect(13, 8, 22, 9, 'G'); rect(24, 8, 27, 9, 'g')
    g[8][30] = 'y'; g[9][32] = 'y'
    rect(36, 6, 37, 11, 'A')
    rect(38, 6, 40, 11, 'D'); g[6][40] = '.'; g[11][40] = '.'
    g[8][39] = 'c'; g[9][39] = 'c'
    # 3" battery tube
    rect(11, 14, 12, 17, 'A'); rect(13, 14, 30, 17, 'T'); rect(13, 14, 30, 14, 'W'); rect(13, 17, 30, 17, 't')
    rect(31, 14, 32, 17, 'A')
    # lights at the front
    rect(41, 5, 42, 6, 'L'); rect(41, 12, 42, 13, 'L')
    # vertical T200s poking through the top
    for x0 in (13, 30):
        rect(x0, 2, x0 + 3, 5, 'P'); rect(x0 + 1, 3, x0 + 2, 4, 'p')
    # rear horizontal T200s (angled ducts)
    rect(1, 6, 4, 9, 'P'); rect(2, 7, 3, 8, 'p'); g[6][0] = 'P'
    rect(1, 14, 4, 17, 'P'); rect(2, 15, 3, 16, 'p'); g[17][0] = 'P'
    # bottom panel, ballast and skids
    rect(5, 20, 40, 21, 'K')
    for x0 in (9, 16, 23, 30):
        rect(x0, 19, x0 + 3, 19, 's')
    rect(7, 22, 9, 23, 'K'); rect(36, 22, 38, 23, 'K')
    # open frame: big cut-outs in the side panel show the water through it
    rect(8, 12, 39, 13, '.')
    rect(7, 14, 10, 17, '.'); rect(33, 14, 39, 17, '.')
    rows = [''.join(r).replace('_', 'o') for r in g]
    pal = {'f': '#5aa0ff', 'F': '#1f6fd6', 'B': '#164e9e', 'K': '#17191e', 'k': '#2f333c', 'o': '#0b2a3a',
           'A': '#c8ccd4', 'a': '#8a909a', 'T': '#9fd2e6', 'W': '#e6f7ff', 't': '#5f9ab4', 'G': '#2fae5b',
           'g': '#d0a53a', 'y': '#7dfcff', 'D': '#e8f6ff', 'c': '#20242c', 'L': '#fffbe0', 'P': '#101215',
           'p': '#4a5060', 's': '#9aa3b2'}
    return Sprite(rows, pal, emissive='yL')


BLUEROV = bluerov2()


def docking_rover(body, top, dock_right=True):
    """Side view of a modular docking rover (20x12): lidar puck, camera, LED mast,
    two big wheels, and a glowing magnetic dock face on one side."""
    rows = [
        "......y.............",
        "......d....kkkk.....",
        "......d...kLrrLk....",
        "..TTTTTTTTTTTTTTTT..",
        ".TBBBBBBBBBBBBBBBBTm",
        ".TBccBBBBBBBBBBBBTTM",
        ".TBccBBBBBBBBBBBBBTm",
        ".kkkkkkkkkkkkkkkkkk.",
        "..WWWW.......WWWW...",
        ".WWhhWW.....WWhhWW..",
        ".WWhhWW.....WWhhWW..",
        "..WWWW.......WWWW...",
    ]
    spr = Sprite(rows, {'y': '#7dfcff', 'd': '#4a5160', 'k': '#1c1f26', 'L': '#3a3f4a', 'r': '#ff5a4a',
                        'T': top, 'B': body, 'c': '#162030', 'm': '#c0c6d0', 'M': '#9ffcff',
                        'W': '#1a1c22', 'h': '#9aa3b2'}, emissive='yrM')
    return spr if dock_right else spr.flipped()


ROVER2_A = docking_rover('#2fa597', '#7fe0d2', dock_right=True)
ROVER2_B = docking_rover('#e0664f', '#ffb09c', dock_right=False)
PETAL_A = Sprite(["Pp", ".p"], {'P': '#ffe3ec', 'p': '#f6a6c0'})
PETAL_B = Sprite(["p.", "pP"], {'P': '#ffe3ec', 'p': '#f6a6c0'})


def bluerov2_v2():
    """BlueROV2, side view facing right (52x26). Identity cues: bright blue fairings with
    rounded tops, black HDPE side panel with big cut-outs, clear 4" tube full of
    electronics ending in a hemispherical camera dome that juts past the frame, 3" battery
    tube below, Lumen lights on the front, 45-degree corner thrusters, vertical thruster."""
    w, h = 54, 26
    g = [['.'] * w for _ in range(h)]

    def put(x, y, ch):
        if 0 <= x < w and 0 <= y < h:
            g[y][x] = ch

    def rect(x0, y0, x1, y1, ch):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                put(x, y, ch)
    # fairings: rear and front blocks with rounded tops
    for (a, b_) in ((6, 25), (28, 47)):
        rect(a + 2, 0, b_ - 2, 0, 'f')
        rect(a + 1, 1, b_ - 1, 1, 'f')
        rect(a, 2, b_, 4, 'F')
        rect(a + 1, 2, a + 3, 3, 'f')
        rect(a, 5, b_, 5, 'B')
    # vertical thruster in the gap
    rect(25, 1, 28, 6, 'P'); rect(26, 2, 27, 5, 'p'); rect(25, 1, 28, 1, 'k')
    # side panel with cut-outs
    rect(5, 6, 48, 22, 'K')
    rect(5, 6, 48, 6, 'k')
    rect(8, 9, 45, 15, '.')
    rect(12, 18, 40, 20, '.')
    # 4" electronics tube
    rect(7, 9, 9, 15, 'A'); rect(7, 15, 9, 15, 'a')
    rect(10, 9, 44, 15, 'T'); rect(10, 9, 44, 9, 'W'); rect(10, 15, 44, 15, 't')
    rect(14, 11, 27, 13, 'G'); rect(16, 12, 20, 12, 'g'); rect(29, 11, 33, 13, 'N')
    rect(35, 12, 40, 12, 'r'); put(23, 10, 'y'); put(31, 10, 'y')
    rect(45, 9, 46, 15, 'A')
    for y, x1 in ((9, 48), (10, 49), (11, 50), (12, 50), (13, 50), (14, 49), (15, 48)):
        rect(47, y, x1, y, 'D')
    put(48, 11, 'c'); put(49, 12, 'c'); put(48, 12, 'C'); put(48, 13, 'c')
    # penetrators + cables out the back
    for y in (10, 12, 14):
        put(6, y, 'k'); put(5, y, 'k')
    # 3" battery tube
    rect(12, 18, 13, 20, 'A'); rect(14, 18, 38, 20, 'T'); rect(14, 18, 38, 18, 'W'); rect(14, 20, 38, 20, 't')
    rect(39, 18, 40, 20, 'A')
    # Lumen lights on the front
    rect(49, 6, 51, 7, 'L'); rect(48, 6, 48, 7, 'k')
    rect(49, 20, 51, 21, 'L'); rect(48, 20, 48, 21, 'k')
    # 45-degree corner thrusters (ducts)
    for (cx, cy, sx) in ((2, 7, 1), (2, 20, 1), (50, 16, -1)):
        for i in range(4):
            put(cx + i * sx, cy + i - 1, 'P'); put(cx + i * sx, cy + i, 'P'); put(cx + i * sx, cy + i + 1, 'P')
        put(cx + sx, cy + 1, 'p'); put(cx + 2 * sx, cy + 2, 'p')
    # open frame: the panel is mostly a border, so the tubes read through it
    rect(8, 16, 45, 17, '.')
    rect(8, 18, 11, 20, '.'); rect(41, 18, 45, 20, '.')
    rect(8, 7, 45, 7, '.')
    # bottom panel, ballast, skids
    rect(5, 22, 48, 22, 'k')
    for x0 in (10, 18, 26, 34):
        rect(x0, 23, x0 + 4, 23, 's')
    rect(7, 23, 8, 25, 'K'); rect(44, 23, 45, 25, 'K')
    pal = {'f': '#62a8ff', 'F': '#1d6fe0', 'B': '#1452a8', 'K': '#15171c', 'k': '#30343e', 'A': '#c9ced6',
           'a': '#8a909a', 'T': '#a6d8ea', 'W': '#eefaff', 't': '#6aa4be', 'G': '#2aa457', 'g': '#d9b23f',
           'N': '#2c5fd0', 'r': '#e0503a', 'y': '#7dfcff', 'D': '#e6f6ff', 'c': '#1a1d24', 'C': '#5ad0ff',
           'L': '#fffbe0', 'P': '#0e1013', 'p': '#5a6070', 's': '#a6aeba'}
    return Sprite([''.join(r) for r in g], pal, emissive='yLC')


BLUEROV2 = bluerov2_v2()


def bluerov2_v3():
    """BlueROV2 (Heavy-style) side view facing right, from the reference photo: black
    hexagonal HDPE side plate with big window cut-outs, matte blue fairings riding on top,
    black thrusters with blue props visible through the windows, clear camera dome up
    front, corner Lumen lights, silver ballast underneath. Returns (body, propsA, propsB)."""
    import math as _m
    w, h = 58, 27
    g = [['.'] * w for _ in range(h)]

    def put(x, y, ch):
        if 0 <= x < w and 0 <= y < h:
            g[y][x] = ch

    def inside_hex(x, y, x0, x1, y0, y1, ch):
        # hexagon with chamfered corners (the BlueROV2 side-plate silhouette)
        if not (y0 <= y <= y1):
            return False
        c = 5
        if y < y0 + c:
            d = y0 + c - y
            return x0 + d <= x <= x1 - d
        if y > y1 - c:
            d = y - (y1 - c)
            return x0 + d <= x <= x1 - d
        return x0 <= x <= x1
    # matte blue fairings (drawn first, the side plate overlaps their lower edge)
    for (a, b_) in ((11, 27), (31, 46)):
        for y in range(0, 7):
            for x in range(a, b_ + 1):
                if y == 0 and (x < a + 2 or x > b_ - 2):
                    continue
                if y == 1 and (x < a + 1 or x > b_ - 1):
                    continue
                ch = 'F'
                if y <= 1 or x <= a + 1:
                    ch = 'f'
                if x >= b_ - 1 or y >= 5:
                    ch = 'B'
                put(x, y, ch)
    # side plate: hexagonal outline, 3px border, two window cut-outs and a centre web
    for y in range(h):
        for x in range(w):
            if inside_hex(x, y, 4, 53, 5, 24, 'K'):
                put(x, y, 'K')
    for y in range(9, 21):
        for x in range(9, 49):
            if 24 <= x <= 31:
                continue
            if inside_hex(x, y, 9, 23, 9, 20, '.') or inside_hex(x, y, 32, 48, 9, 20, '.'):
                put(x, y, 'i')
    # rim light on the plate's top and front edges
    for y in range(h):
        for x in range(w):
            if g[y][x] == 'K' and (y == 0 or g[y - 1][x] not in 'Kk') :
                put(x, y, 'k')
    # slots and bolts on the web
    for y in (10, 11, 12, 13, 14):
        put(27, y, 'i'); put(28, y, 'i')
    for (x, y) in ((25, 8), (30, 8), (25, 21), (30, 21), (7, 12), (50, 12), (16, 22), (40, 22)):
        put(x, y, 's')
    # thruster ducts seen through the windows
    for (cx, cy) in ((16, 15), (40, 15)):
        for y in range(cy - 5, cy + 6):
            for x in range(cx - 5, cx + 6):
                d = _m.hypot(x - cx, y - cy)
                if 3.4 <= d <= 4.6 and g[y][x] == 'i':
                    put(x, y, 'P')
                elif d < 1.2:
                    put(x, y, 'h')
    # clear camera dome at the front, between/under the front fairing
    for y in range(3, 12):
        for x in range(48, 57):
            d = _m.hypot((x - 50.5) / 1.0, (y - 7.5) / 1.0)
            if d <= 4.3 and x >= 50:
                put(x, y, 'D' if d > 3.2 else 'd')
    put(52, 7, 'c'); put(53, 7, 'c'); put(52, 8, 'c'); put(53, 8, 'C')
    # Lumen lights: black housings with bright lenses at the front corners
    for (lx, ly) in ((49, 1), (50, 22)):
        for y in range(ly, ly + 3):
            for x in range(lx, lx + 4):
                put(x, y, 'P')
        put(lx + 3, ly + 1, 'L'); put(lx + 3, ly, 'l'); put(lx + 3, ly + 2, 'l')
    # bottom bar and silver ballast
    for x in range(8, 50):
        put(x, 24, 'K')
    for x0 in (11, 25, 39):
        for x in range(x0, x0 + 7):
            put(x, 25, 'S'); put(x, 26, 's')
    pal = {'f': '#86aef5', 'F': '#5b8be6', 'B': '#3d68bf', 'K': '#121418', 'k': '#3a404c', 'i': '#0c1220',
           'P': '#0a0b0e', 'h': '#1c1f26', 's': '#9aa3b2', 'S': '#d2d8e0', 'D': '#bfe3f5', 'd': '#7fb8d8',
           'c': '#0f1116', 'C': '#5ad0ff', 'L': '#fffbe0', 'l': '#e9f4ff'}
    body = Sprite([''.join(r) for r in g], pal, emissive='LC')

    def props(phase_deg):
        rows = [['.'] * w for _ in range(h)]
        for (cx, cy) in ((16, 15), (40, 15)):
            for k in range(3):
                a = _m.radians(phase_deg + k * 120)
                for r in (1.6, 2.4, 3.1):
                    x, y = int(round(cx + r * _m.cos(a))), int(round(cy + r * _m.sin(a)))
                    rows[y][x] = 'b' if r < 3 else 'p'
        return Sprite([''.join(r) for r in rows], {'b': '#3f78e0', 'p': '#2c5cb8'})
    return body, props(90), props(150)


BLUEROV3, BR3_PROP_A, BR3_PROP_B = bluerov2_v3()


def bluerov2_v4():
    """BlueROV2 side view (60x28), drawn in depth layers like the reference photo:
    far frame (dim) -> fairings, acrylic tube + dome, thrusters, battery can -> near frame
    bars on top. The side plate is an open hexagonal frame, so water shows through."""
    import math as _m
    w, h = 62, 29
    g = [['.'] * w for _ in range(h)]

    def put(x, y, ch):
        if 0 <= x < w and 0 <= y < h:
            g[y][x] = ch

    def hexframe(x0, x1, y0, y1, c, bar, ch_out, ch_top):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dy_top, dy_bot = y - y0, y1 - y
                inset = max(0, c - dy_top, c - dy_bot)
                if x < x0 + inset or x > x1 - inset:
                    continue
                inner = (x0 + inset + bar <= x <= x1 - inset - bar) and (y0 + bar <= y <= y1 - bar)
                if not inner:
                    put(x, y, ch_top if dy_top < 1 else ch_out)
    # 1. far-side frame, offset up/right, dim
    hexframe(5, 59, 5, 25, 6, 2, 'q', 'q')
    # 2. matte blue fairings with rounded tops
    for (a, b_) in ((13, 29), (33, 49)):
        for y in range(0, 8):
            for x in range(a, b_ + 1):
                r = 3 if y == 0 else 2 if y == 1 else 1 if y == 2 else 0
                if x < a + r or x > b_ - r:
                    continue
                ch = 'F'
                if y <= 1:
                    ch = 'f'
                elif x <= a + 2:
                    ch = 'e'
                if x >= b_ - 1:
                    ch = 'B'
                if y >= 6:
                    ch = 'B' if y == 6 else 'u'
                put(x, y, ch)
    # 3. 4" acrylic tube with electronics, ending in the hemispherical dome
    for y in range(9, 16):
        for x in range(15, 50):
            ch = 'T'
            if y == 9:
                ch = 'W'
            elif y == 10 and x % 7 < 4:
                ch = 'V'
            elif y == 15:
                ch = 't'
            put(x, y, ch)
    for x in range(19, 31):
        put(x, 12, 'G'); put(x, 13, 'G')
    for x in range(33, 38):
        put(x, 12, 'N'); put(x, 13, 'N')
    put(22, 11, 'y'); put(40, 12, 'r'); put(41, 12, 'r'); put(42, 13, 'r')
    for y in range(9, 16):
        put(14, y, 'A'); put(15, y, 'a')
    for y in range(6, 19):
        for x in range(49, 58):
            d = _m.hypot(x - 49.5, (y - 12.0) * 1.05)
            if d <= 6.4:
                ch = 'D' if d > 5.2 else 'd'
                put(x, y, ch)
    for (x, y) in ((51, 8), (52, 8), (53, 9), (54, 10)):
        put(x, y, 'W')                      # specular arc on the dome
    put(52, 11, 'c'); put(53, 11, 'c'); put(52, 12, 'c'); put(53, 12, 'C'); put(52, 13, 'c'); put(53, 13, 'c')
    for y in range(8, 17):
        put(48, y, 'A')
    # 4. black battery can, end-on, at the bottom centre
    for y in range(17, 25):
        for x in range(25, 37):
            d = _m.hypot((x - 30.5) / 1.4, (y - 21.0))
            if d <= 4.2:
                put(x, y, 'X' if d > 3.4 else 'x')
    put(28, 19, 's'); put(33, 19, 's'); put(28, 23, 's'); put(33, 23, 's')
    # 5. angled T200 thrusters (elliptical ducts, blue props, black nose cones)
    thr_c = ((10, 19), (51, 21))
    for (cx, cy) in thr_c:
        for y in range(cy - 6, cy + 7):
            for x in range(cx - 6, cx + 7):
                d = _m.hypot((x - cx) / 0.8, (y - cy))
                if 3.8 <= d <= 5.2:
                    put(x, y, 'P' if (y - cy) > -2 else 'O')
                elif d < 1.3:
                    put(x, y, 'h')
    # 6. near-side frame bars on top (bevelled)
    hexframe(2, 56, 6, 26, 6, 2, 'K', 'k')
    for y in range(6, 27):
        put(29, y, 'K'); put(30, y, 'K')
    put(29, 6, 'k'); put(30, 6, 'k')
    for x in range(8, 51):
        put(x, 16, 'K')                 # mid rail
    put(29, 16, 'k')
    for (x, y) in ((5, 10), (5, 21), (53, 10), (53, 21), (29, 9), (30, 23), (16, 25), (44, 25), (16, 7), (44, 7)):
        put(x, y, 's')
    # 7. Lumen lights at the front corners
    for (lx, ly) in ((55, 2), (55, 24)):
        for y in range(ly, ly + 3):
            for x in range(lx, lx + 4):
                put(x, y, 'P')
        put(lx + 3, ly, 'l'); put(lx + 3, ly + 1, 'L'); put(lx + 3, ly + 2, 'l'); put(lx, ly, 'k')
    # 8. silver ballast
    for x0 in (12, 26, 40):
        for x in range(x0, x0 + 8):
            put(x, 27, 'S'); put(x, 28, 's')
    pal = {'q': '#1c2230', 'f': '#9cc0ff', 'e': '#78a2f2', 'F': '#5b8be6', 'B': '#3e69c0', 'u': '#22314f',
           'T': '#7fb6d2', 'W': '#e8fbff', 'V': '#b8e2f2', 't': '#4f86a6', 'G': '#2f9a58', 'N': '#3a66c8',
           'y': '#7dfcff', 'r': '#e0503a', 'A': '#262a32', 'a': '#3a404c', 'D': '#bfe6f8', 'd': '#8cc6e0',
           'c': '#0f1116', 'C': '#5ad0ff', 'X': '#14161b', 'x': '#24282f', 's': '#aab2be', 'P': '#0b0c0f',
           'O': '#30343c', 'h': '#181b22', 'K': '#161a21', 'k': '#4b5466', 'L': '#fffbe0', 'l': '#dff0ff',
           'S': '#d6dce4'}
    body = Sprite([''.join(r) for r in g], pal, emissive='yLC')

    def props(deg):
        rows = [['.'] * w for _ in range(h)]
        for (cx, cy) in thr_c:
            for k in range(3):
                a = _m.radians(deg + k * 120)
                for r in (1.6, 2.4, 3.2):
                    x, y = int(round(cx + 0.8 * r * _m.cos(a))), int(round(cy + r * _m.sin(a)))
                    if g[y][x] in 'PO':
                        continue
                    rows[y][x] = 'b' if r < 3 else 'p'
        return Sprite([''.join(r) for r in rows], {'b': '#4a86f0', 'p': '#2c5cb8'})
    return body, props(90), props(150)


BLUEROV4, BR4_PROP_A, BR4_PROP_B = bluerov2_v4()


def bluerov2_v5():
    """BlueROV2 side view (53x27), built around a ramp of blacks: near side-plate with a
    big window, a darker far plate seen through it, smoked acrylic tube and dome, deep
    blue fairings, black ducts with blue props, corner lights, silver ballast."""
    import math as _m
    w, h = 54, 27
    g = [['.'] * w for _ in range(h)]

    def put(x, y, ch, only=None):
        if 0 <= x < w and 0 <= y < h and (only is None or g[y][x] in only):
            g[y][x] = ch

    def poly_in(px, py, pts):
        c = False
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
            if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1 + 1e-9) + x1:
                c = not c
        return c
    outer = [(5, 5), (45, 5), (49.5, 9.5), (49.5, 18), (45, 22.5), (5, 22.5), (0.5, 18), (0.5, 9.5)]
    inner = [(8, 8.5), (42, 8.5), (45.5, 12), (45.5, 15.5), (42, 19.5), (8, 19.5), (4.5, 15.5), (4.5, 12)]
    # far plate (seen through the window): offset up/right, darker
    for y in range(h):
        for x in range(w):
            if poly_in(x - 2.5, y + 1.5, outer) and not poly_in(x - 2.5, y + 1.5, inner):
                put(x, y, '1')
    # smoked 4" tube with a soft specular streak and faint electronics
    for y in range(9, 14):
        for x in range(7, 45):
            put(x, y, 'h' if y == 9 else 'g')
    for x in range(10, 34, 2):
        put(x, 10, 'i')
    for x in (16, 17, 18, 30, 31):
        put(x, 11, 'e')
    put(24, 12, 'r')
    for y in range(9, 14):
        put(6, y, '3'); put(7, y, '2')
    # thrusters: black ducts, blue props, dark hubs
    thr = ((11, 16.5), (39, 16.5))
    for cx, cy in thr:
        for y in range(h):
            for x in range(w):
                d = _m.hypot((x - cx) / 0.75, y - cy)
                if 2.6 <= d <= 3.8:
                    put(x, y, '0')
                elif d < 0.9:
                    put(x, y, '2')
    # near side plate (fill), then its window and centre strut
    for y in range(h):
        for x in range(w):
            if poly_in(x + 0.5, y + 0.5, outer) and not poly_in(x + 0.5, y + 0.5, inner):
                put(x, y, '2')
    for y in range(9, 20):
        for x in (24, 25, 26):
            put(x, y, '2')
    # plate shading: lit top edges, shadowed undersides, inner window lips
    snap = [row[:] for row in g]
    for y in range(h):
        for x in range(w):
            if snap[y][x] != '2':
                continue
            above = snap[y - 1][x] if y > 0 else '.'
            below = snap[y + 1][x] if y < h - 1 else '.'
            if above != '2':
                g[y][x] = '4'
            elif below != '2':
                g[y][x] = '1'
    for x in range(6, 48):
        if g[5][x] == '4':
            put(x, 6, '3', only='2')
    for y in range(h):
        for x in range(w):
            if g[y][x] == '2' and x > 0 and g[y][x - 1] == '.' and x < 10:
                g[y][x] = '3'           # rear edge catches a little light
    for (x, y) in ((3, 12), (3, 16), (47, 12), (47, 16), (25, 7), (25, 21), (14, 21), (36, 21), (14, 7), (36, 7)):
        put(x, y, '5', only='234')
    # deep blue fairings riding on the top bar
    for a, b_ in ((7, 22), (28, 43)):
        for y in range(0, 6):
            for x in range(a, b_ + 1):
                r = 2 if y == 0 else 1 if y == 1 else 0
                if x < a + r or x > b_ - r:
                    continue
                ch = 'b'
                if y == 0 or (y == 1 and x < (a + b_) // 2):
                    ch = 'd'
                elif y <= 2 and x < a + 4:
                    ch = 'c'
                if x >= b_ - 1:
                    ch = 'a'
                if y == 5:
                    ch = 'a'
                put(x, y, ch)
    # vertical thruster between the fairings
    for y in range(1, 6):
        for x in range(23, 27):
            put(x, y, '0')
    put(24, 2, 'p'); put(25, 3, 'q')
    # smoked camera dome at the front
    for y in range(5, 18):
        for x in range(44, 54):
            d = _m.hypot(x - 45.5, (y - 11) * 1.1)
            if d <= 5.4 and x >= 46:
                put(x, y, 'h' if d > 4.4 else 'g')
    for (x, y) in ((47, 7), (48, 7), (49, 8), (50, 9)):
        put(x, y, 'w')
    put(48, 11, '0'); put(49, 11, '0'); put(48, 12, '0'); put(49, 12, 'C')
    # lights on the front corners
    for lx, ly in ((48, 2), (48, 22)):
        for y in range(ly, ly + 3):
            for x in range(lx, lx + 4):
                put(x, y, '0')
        put(lx, ly, '3')
        put(lx + 4, ly + 1, 'L'); put(lx + 4, ly, 'l'); put(lx + 4, ly + 2, 'l')
    # ballast and skids
    for x0 in (9, 22, 35):
        for x in range(x0, x0 + 7):
            put(x, 23, 'S'); put(x, 24, 's')
    for x in (6, 7, 43, 44):
        for y in range(23, 26):
            put(x, y, '1')
    pal = {'0': '#07080a', '1': '#101217', '2': '#1a1d24', '3': '#2a2e37', '4': '#454c5a', '5': '#7d8696',
           'a': '#163677', 'b': '#1f52b4', 'c': '#2c67d2', 'd': '#5a8fe8', 'g': '#1c2833', 'h': '#33495c',
           'i': '#4f6a80', 'w': '#d4ecf8', 'e': '#2f7a4a', 'r': '#a8382a', 'C': '#5ad0ff', 'L': '#fffbe0',
           'l': '#a9b6c4', 'p': '#2f6fe0', 'q': '#1d4aa8', 's': '#7e8794', 'S': '#bfc6cf'}
    body = Sprite([''.join(r) for r in g], pal, emissive='LC')

    def props(deg):
        rows = [['.'] * w for _ in range(h)]
        for cx, cy in thr:
            for k in range(3):
                a = _m.radians(deg + k * 120)
                for r in (1.3, 2.1):
                    x, y = int(round(cx + 0.75 * r * _m.cos(a))), int(round(cy + r * _m.sin(a)))
                    if g[y][x] == '.' or g[y][x] in 'gh1':
                        rows[y][x] = 'p' if r < 2 else 'q'
        return Sprite([''.join(r) for r in rows], {'p': '#3a7cf0', 'q': '#2457c0'})
    return body, props(90), props(150)


BLUEROV5, BR5_PROP_A, BR5_PROP_B = bluerov2_v5()
