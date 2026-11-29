"""Pixel skill cards (142x100, shown at 2x): icon, skill, tools, and the projects it shipped in."""
from engine import Layer, svg_doc, draw_text, mix as hmix
from paint import pixel_text

W, H = 142, 114
INTER = '/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf'
SMALL = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

ICONS = {
    'sim': [  # wireframe cube
        "....##########..",
        "...#.........##.",
        "..#.........#.#.",
        ".############..#",
        ".#..........#..#",
        ".#..........#..#",
        ".#..........#..#",
        ".#..........#..#",
        ".#....#.....#..#",
        ".#...#......#.#.",
        ".#..#.......##..",
        ".############...",
    ],
    'nav': [  # route through waypoints to a flag
        "...........##...",
        "...........###..",
        "...........####.",
        "...........#....",
        "....o......#....",
        "...ooo....##....",
        "....o...##......",
        "....#.##........",
        "....##..........",
        "..##............",
        ".o..............",
        "ooo.............",
    ],
    'learn': [  # small neural net
        "o.......o.......",
        "##.....###......",
        "o.#...#.o.#....o",
        "...#.#......#.##",
        "o...#...o....#..",
        "##.#.#.###..#.##",
        "o.#...#.o.#....o",
        "...#.#......#...",
        "o...#...o....#..",
        "................",
    ],
    'control': [  # step response settling on a setpoint
        "................",
        "......##........",
        ".....#..#.......",
        "--------#-##----",
        "....#.....#.####",
        "....#...........",
        "...#............",
        "...#............",
        "..#.............",
        "##..............",
    ],
    'multi': [  # three agents linked
        ".......oo.......",
        "......oooo......",
        ".......oo.......",
        "......#..#......",
        ".....#....#.....",
        "....#......#....",
        "...#........#...",
        ".oo..........oo.",
        "oooo########oooo",
        ".oo..........oo.",
    ],
    'percept': [  # camera aperture / eye
        "................",
        ".....######.....",
        "...##......##...",
        "..#...####...#..",
        ".#...#oooo#...#.",
        "#....#oooo#....#",
        ".#...#oooo#...#.",
        "..#...####...#..",
        "...##......##...",
        ".....######.....",
    ],
    'infra': [  # stacked containers
        "....########....",
        "....#.#.#.#.#...",
        "....########....",
        "########.#######",
        "#.#.#.#..#.#.#.#",
        "########.#######",
        "................",
        "~~~~~~~~~~~~~~~~",
    ],
    'design': [  # gear
        "......##........",
        "..#..####..#....",
        "..##########....",
        "...##....##.....",
        ".###......###...",
        ".##...oo...##...",
        ".###......###...",
        "...##....##.....",
        "..##########....",
        "..#..####..#....",
        "......##........",
    ],
    'lead': [  # spark of ideas over a group
        ".......#........",
        "...#...#...#....",
        "....#.....#.....",
        "......###.......",
        ".##..#####..##..",
        "......###.......",
        "................",
        "..oo...oo...oo..",
        ".#..#.#..#.#..#.",
        ".####.####.####.",
    ],
}

GH = 'https://github.com/1unarzDev/'
CARDS = [
    dict(key='nav', title='Autonomy', accent='#4dffb0',
         tools='ROS 2 · Nav2 · MPPI · behavior trees · EKF/UKF · RTAB-Map · MAVROS · ArduPilot',
         ships=['RoboBoat', 'RoboSub'], href='https://github.com/mhseals/mhseals_testing'),
    dict(key='sim', title='Simulation', accent='#6ef6ff',
         tools='Unity 6 · PhysX · HDRP · Gazebo · MuJoCo · Fossen hydrodynamics · Bayesian system ID',
         ships=['CRANE', 'Calibrate'], href=GH + 'crane_ml'),
    dict(key='learn', title='Vision & ML', accent='#c8a6ff',
         tools='PyTorch · OpenCV · YOLO · object tracking · conformal prediction · LLM evals · MCP',
         ships=['Trustworthy AI', 'RoboBoat'], href=GH + 'crane_explain_ros'),
    dict(key='control', title='Control & theory', accent='#ff9a6e',
         tools='MPPI · thrust allocation · system ID · game theory · morphology co-design',
         ships=['Wrong Gradient', 'Co-design'], href=GH + 'the_wrong_gradient'),
    dict(key='infra', title='Infrastructure', accent='#7fb8ff',
         tools='Docker · Dev Containers · Git · pytest · Arch / Ubuntu · Neovim · tmux · SSH',
         ships=['astro_dock', 'Test console'], href=GH + 'astro_dock'),
    dict(key='design', title='Hardware', accent='#ffb0c8',
         tools='Jetson Orin · ODROID · RP2040 · flight controllers · Onshape · Fusion 360 · KiCad',
         ships=['Modular fleet', 'RoboSub'], href=GH + 'modular_robot_morphology_aware_navigation'),
]

BG, EDGE, INK, DIM = '#10141d', '#2a3244', '#eef2f8', '#8f9ab0'


def render(card):
    L = Layer()
    acc = card['accent']
    # panel with notched corners and a soft accent wash at the top
    for y in range(H):
        for x in range(W):
            if (x in (0, W - 1) and y in (0, 1, H - 2, H - 1)) or (y in (0, H - 1) and x in (0, 1, W - 2, W - 1)):
                continue
            edge = x in (0, W - 1) or y in (0, H - 1)
            if edge:
                c = EDGE
            elif y < 30:
                c = hmix(BG, acc, 0.10 * (1 - y / 30) ** 1.5 + 0.02)
            else:
                c = BG
            L.set(x, y, c)
    for x in range(2, W - 2):
        L.set(x, 1, hmix(EDGE, acc, .5))
    # icon tile
    for y in range(7, 25):
        for x in range(7, 25):
            L.set(x, y, hmix(BG, acc, .14))
    for j, row in enumerate(ICONS[card['key']]):
        for i, ch in enumerate(row):
            if ch in '#-~':
                L.set(8 + i, 9 + j, acc if ch == '#' else hmix(acc, BG, .5))
            elif ch == 'o':
                L.set(8 + i, 9 + j, '#ffffff')
    # title (wrap to two lines if needed)
    words, lines, cur = card['title'].split(), [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if len(t) > 15 and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = t
    lines.append(cur)
    for k, ln in enumerate(lines[:2]):
        pixel_text(L, ln, INTER, 10, 30, 8 + k * 11 - (5 if len(lines) == 1 else 0) + (5 if len(lines) == 1 else 0),
                   INK, tracking=0.4, shadow='#05070b')
    # tools, wrapped
    toks, tl, cur = card['tools'].split(' · '), [], ''
    for tk in toks:
        t = (cur + ' · ' + tk) if cur else tk
        if len(t) > 28 and cur:
            tl.append(cur)
            cur = tk
        else:
            cur = t
    tl.append(cur)
    for k, ln in enumerate(tl[:4]):
        pixel_text(L, ln, SMALL, 8, 8, 31 + k * 10, DIM, tracking=0.2)
    # divider + "shipped in" chips
    for x in range(8, W - 8, 2):
        L.set(x, 74, EDGE)
    draw_text(L, 8, 79, 'USED IN', acc, font='3', spacing=1)
    x, y = 8, 88
    for name in card['ships']:
        from PIL import ImageFont
        wtxt = int(ImageFont.truetype(SMALL, 8).getlength(name) + 0.2 * len(name)) + 8
        if x + wtxt > W - 7:
            x, y = 8, y + 13
        for yy in range(y, y + 11):
            for xx in range(x, x + wtxt):
                corner = (xx in (x, x + wtxt - 1)) and (yy in (y, y + 10))
                if corner:
                    continue
                edge = xx in (x, x + wtxt - 1) or yy in (y, y + 10)
                L.set(xx, yy, hmix(BG, acc, .55) if edge else hmix(BG, acc, .12))
        pixel_text(L, name, SMALL, 8, x + 4, y + 2, hmix(INK, acc, .25), tracking=0.2)
        x += wtxt + 4
    return svg_doc(W, H, L.svg(), title='%s: %s. Shipped in %s.' % (card['title'], card['tools'], ', '.join(card['ships'])))


def main():
    for c in CARDS:
        open('../assets/card-%s.svg' % c['key'], 'w').write(render(c))


if __name__ == '__main__':
    main()
