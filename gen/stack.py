"""Tech stack panel: languages, frameworks and tools, as pixel chips grouped by category.
Edit STACK to add or remove items; everything re-lays itself out."""
import fonts
from PIL import ImageFont
from engine import Layer, svg_doc, draw_text, text_cells, mix as hmix
from paint import pixel_text
import field

W = 440
FONT = fonts.SEMI()
THEMES = {'dark': dict(bg='#10141d', edge='#2a3244', ink='#eef2f8', deepen=0.0, wash=1.0),
          'light': dict(bg='#f6f8fa', edge='#d0d7de', ink='#1f2328', deepen=0.45, wash=1.8)}

# Tools I use, grouped like the resume; row colours match the skill cards below (which list methods).
STACK = [
    ('LANGUAGES', '#ffd27a', ['Python', 'C#', 'C++', 'TypeScript', 'Java', 'HLSL / GLSL', 'LaTeX']),
    ('ROBOTICS', '#4dffb0', ['ROS 2', 'Nav2', 'Unity', 'Gazebo', 'ArduPilot', 'PX4', 'MAVLink', 'WPILib']),
    ('ML / AI', '#c8a6ff', ['PyTorch', 'OpenCV', 'NumPy', 'Hugging Face', 'vLLM', 'Ollama', 'MCP']),
    ('INFRA', '#7fb8ff', ['Docker', 'Git', 'GitHub Actions', 'Linux', 'Cloudflare', 'pytest', 'Neovim']),
    ('WEB', '#b6f08a', ['Vue', 'React', 'Three.js', 'GSAP', 'Postgres']),
    ('HARDWARE', '#ffb0c8', ['Jetson Orin', 'ESP32', 'RP2040', 'KiCad', 'Onshape', 'Fusion 360']),
]


FIELD = False  # True: colour by position in the shared gradient (field.py)
CHIPS = None  # a neutral hex to draw chips without the row accent (set by schemes.py)


def render(show_unconfirmed=True, theme='dark'):
    T = THEMES[theme]
    BG, EDGE, INK, k = T['bg'], T['edge'], T['ink'], T['wash']
    font = ImageFont.truetype(FONT, 10)
    rows = []
    y = 10
    for cat, acc, items in STACK:
        items = [i.rstrip('?') for i in items if show_unconfirmed or not i.endswith('?')]
        x, ry = 84, y
        chips = []
        for it in items:
            w = int(font.getlength(it) + 0.2 * len(it)) + 8
            if x + w > W - 10:
                x, ry = 84, ry + 18
            chips.append((it, x, ry, w))
            x += w + 4
        rows.append((cat, acc, y, chips))
        y = ry + 24
    H = y - 4
    L = Layer()
    for yy in range(H):
        for xx in range(W):
            if (xx in (0, W - 1) and yy in (0, 1, H - 2, H - 1)) or (yy in (0, H - 1) and xx in (0, 1, W - 2, W - 1)):
                continue
            if xx in (0, W - 1) or yy in (0, H - 1):
                L.set(xx, yy, EDGE)
            elif FIELD and not CHIPS and yy < 22:   # pixel-gradient wash along the top, continued by the cards
                L.set(xx, yy, hmix(BG, field.stepped(field.stack_t(xx, yy, W, H), xx, yy), k * (0.10 * (1 - yy / 22) ** 1.5 + 0.02)))
            else:
                L.set(xx, yy, BG)
    if FIELD:
        for xx in range(2, W - 2):
            L.set(xx, 1, hmix(EDGE, hmix(field.stepped(field.stack_t(xx, 1, W, H), xx, 1), INK, T['deepen']), .5))
    for i, (cat, tint, y0, chips) in enumerate(rows):
        if FIELD:
            tint = field.flat(field.stack_t(14, y0 + 6, W, H))
        acc = hmix(tint, INK, T['deepen'])
        ctint = CHIPS or tint
        cacc = hmix(ctint, INK, T['deepen'])
        if i:
            for xx in range(10, W - 10, 2):
                L.set(xx, y0 - 6, EDGE)
        for k in range(3):
            for kk in range(3):
                L.set(12 + k, y0 + 5 + kk, acc)
        draw_text(L, 20, y0 + 4, cat, acc, font='5', spacing=0)
        for it, x, ry, w in chips:
            if FIELD:
                ctint = CHIPS or field.flat(field.stack_t(x + w / 2, ry + 7, W, H))
                cacc = hmix(ctint, INK, T['deepen'])
            for yy in range(ry, ry + 15):
                for xx in range(x, x + w):
                    if (xx in (x, x + w - 1)) and (yy in (ry, ry + 14)):
                        continue
                    edge = xx in (x, x + w - 1) or yy in (ry, ry + 14)
                    L.set(xx, yy, hmix(BG, cacc, .5) if edge else hmix(BG, ctint, k * (.1 if yy > ry + 2 else .2)))
            pixel_text(L, it, FONT, 10, x + 4, ry + 3, hmix(INK, cacc, .15), tracking=0.2)
    alt = '; '.join('%s: %s' % (c.title(), ', '.join(i.rstrip('?') for i in its)) for c, _, its in STACK)
    return svg_doc(W, H, L.svg(), title='Tech stack. ' + alt)


def main():
    for theme in THEMES:
        svg = render(theme=theme)
        open('../assets/stack%s.svg' % ('' if theme == 'dark' else '-light'), 'w').write(svg)


if __name__ == '__main__':
    main()
