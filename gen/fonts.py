"""Find font files by name in the usual system/user font dirs (Ubuntu, Arch, ~/.local)."""
import functools, glob, os

DIRS = ['/usr/share/fonts', '/usr/local/share/fonts', os.path.expanduser('~/.local/share/fonts'),
        os.path.expanduser('~/.fonts')]


@functools.lru_cache(None)
def path(name):
    for d in DIRS:
        hits = glob.glob(os.path.join(d, '**', name), recursive=True)
        if hits:
            return sorted(hits)[0]
    raise FileNotFoundError('font %s not found in %s' % (name, DIRS))


SEMI = lambda: path('InterDisplay-SemiBold.otf')
BLACK = lambda: path('InterDisplay-Black.otf')
SMALL = lambda: path('DejaVuSans.ttf')
ITALIC = lambda: path('Lora-Italic-Variable.ttf')
CJK = lambda: path('NotoSerifCJK-Regular.ttc')
