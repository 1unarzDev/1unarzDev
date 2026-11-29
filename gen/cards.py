"""Pixel skill cards (142x100, shown at 2x): icon, skill, tools, and the projects it shipped in."""
import fonts
from engine import Layer, svg_doc, draw_text, mix as hmix
from paint import pixel_text

W, H = 142, 114
INTER = fonts.SEMI()
SMALL = fonts.SMALL()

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
         tools='ROS 2 · Nav2 · MPPI · behavior trees · dual-EKF · RTK GNSS · RTAB-Map SLAM · MAVROS / ArduPilot',
         ships=['RoboBoat', 'RoboSub'], href='https://github.com/MHSeals/mhseals_nav'),
    dict(key='sim', title='Simulation', accent='#6ef6ff',
         tools='Unity 6 · PhysX · Gazebo · Fossen hydrodynamics · 6-DoF drone dynamics · RK4 · Bayesian system ID',
         ships=['CRANE', 'Co-design'], href=GH + 'crane_ml'),
    dict(key='learn', title='Vision & ML', accent='#c8a6ff',
         tools='PyTorch · OpenCV · RL (PPO) · CNN detection · 3D tracking · conformal prediction · LLM evals · MCP',
         ships=['RoboBoat', 'LLM safety'], href=GH + 'crane_explain_ros'),
    dict(key='control', title='Control & math', accent='#ff9a6e',
         tools='linear dynamical systems · underactuated control · thrust allocation · game theory · co-design',
         ships=['Wrong Gradient', 'Swarm'], href=GH + 'the_wrong_gradient'),
    dict(key='infra', title='Systems & networks', accent='#7fb8ff',
         tools='Docker · Dev Containers · Linux admin · mesh networks · reverse-proxy tunnels · compute clusters · pytest',
         ships=['astro_dock', 'cx'], href=GH + 'cx'),
    dict(key='design', title='Hardware', accent='#ffb0c8',
         tools='Jetson Orin · ODROID · ESP32 · RP2040 · KiCad PCBs · flight controllers · Onshape · Fusion 360',
         ships=['Modular fleet', 'RoboSub'], href=GH + 'modular_robot_morphology_aware_navigation'),
]

# dark mirrors GitHub's dark canvas; light uses GitHub's light greys, with accents deepened for contrast on white
THEMES = {'dark': dict(bg='#10141d', edge='#2a3244', ink='#eef2f8', dim='#8f9ab0', deepen=0.0, wash=1.0, hi='#ffffff', shadow='#05070b'),
          'light': dict(bg='#f6f8fa', edge='#d0d7de', ink='#1f2328', dim='#59636e', deepen=0.5, wash=1.8, hi='#1f2328', shadow=None)}


def render(card, theme='dark'):
    T = THEMES[theme]
    BG, EDGE, INK, DIM, k = T['bg'], T['edge'], T['ink'], T['dim'], T['wash']
    L = Layer()
    tint = card['accent']                       # pastel: fills and washes
    acc = hmix(tint, INK, T['deepen'])          # strong: icon, labels, chip edges
    # panel with notched corners and a soft accent wash at the top
    for y in range(H):
        for x in range(W):
            if (x in (0, W - 1) and y in (0, 1, H - 2, H - 1)) or (y in (0, H - 1) and x in (0, 1, W - 2, W - 1)):
                continue
            edge = x in (0, W - 1) or y in (0, H - 1)
            if edge:
                c = EDGE
            elif y < 30:
                c = hmix(BG, tint, k * (0.10 * (1 - y / 30) ** 1.5 + 0.02))
            else:
                c = BG
            L.set(x, y, c)
    for x in range(2, W - 2):
        L.set(x, 1, hmix(EDGE, acc, .5))
    # icon tile
    for y in range(7, 25):
        for x in range(7, 25):
            L.set(x, y, hmix(BG, tint, .14 * k))
    for j, row in enumerate(ICONS[card['key']]):
        for i, ch in enumerate(row):
            if ch in '#-~':
                L.set(8 + i, 9 + j, acc if ch == '#' else hmix(acc, BG, .5))
            elif ch == 'o':
                L.set(8 + i, 9 + j, T['hi'])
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
                   INK, tracking=0.4, shadow=T['shadow'])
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
    assert len(tl) <= 4, 'card %s tools overflow: %r' % (card['key'], tl)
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
                L.set(xx, yy, hmix(BG, acc, .55) if edge else hmix(BG, tint, .12 * k))
        pixel_text(L, name, SMALL, 8, x + 4, y + 2, hmix(INK, acc, .25), tracking=0.2)
        x += wtxt + 4
    return svg_doc(W, H, L.svg(), title='%s: %s. Shipped in %s.' % (card['title'], card['tools'], ', '.join(card['ships'])))


def main():
    for c in CARDS:
        for theme in THEMES:
            svg = render(c, theme)  # render before open(): a failed render must not truncate the asset
            suffix = '' if theme == 'dark' else '-light'
            open('../assets/card-%s%s.svg' % (c['key'], suffix), 'w').write(svg)

if __name__ == '__main__':
    main()
