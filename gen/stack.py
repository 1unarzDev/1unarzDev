"""Tech stack panel: languages, frameworks and tools, as pixel chips grouped by category.
Edit STACK to add or remove items; everything re-lays itself out."""
import fonts
from PIL import ImageFont
from engine import Layer, svg_doc, draw_text, text_cells, mix as hmix
from paint import pixel_text

W = 440
FONT = fonts.SEMI()
BG, EDGE, INK = '#10141d', '#2a3244', '#eef2f8'

# Grounded in Liam's resumes and GitHub language stats (Nov 2026). JS is implied by TypeScript.
STACK = [
    ('LANGUAGES', '#ffd27a', ['Python', 'C#', 'C++', 'Rust', 'TypeScript', 'Java', 'HLSL / GLSL', 'LaTeX']),
    ('WEB', '#b6f08a', ['Vue', 'React', 'Three.js', 'Astro', 'Postgres']),
]


def render(show_unconfirmed=True):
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
            L.set(xx, yy, EDGE if (xx in (0, W - 1) or yy in (0, H - 1)) else BG)
    for i, (cat, acc, y0, chips) in enumerate(rows):
        if i:
            for xx in range(10, W - 10, 2):
                L.set(xx, y0 - 6, EDGE)
        for k in range(3):
            for kk in range(3):
                L.set(12 + k, y0 + 5 + kk, acc)
        draw_text(L, 20, y0 + 4, cat, acc, font='5', spacing=0)
        for it, x, ry, w in chips:
            for yy in range(ry, ry + 15):
                for xx in range(x, x + w):
                    if (xx in (x, x + w - 1)) and (yy in (ry, ry + 14)):
                        continue
                    edge = xx in (x, x + w - 1) or yy in (ry, ry + 14)
                    L.set(xx, yy, hmix(BG, acc, .5) if edge else hmix(BG, acc, .1 if yy > ry + 2 else .2))
            pixel_text(L, it, FONT, 10, x + 4, ry + 3, hmix(INK, acc, .15), tracking=0.2)
    alt = '; '.join('%s: %s' % (c.title(), ', '.join(i.rstrip('?') for i in its)) for c, _, its in STACK)
    return svg_doc(W, H, L.svg(), title='Tech stack. ' + alt)


def main():
    open('../assets/stack.svg', 'w').write(render())


if __name__ == '__main__':
    main()
