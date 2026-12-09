# Tiny 3x5 pixel font. Each glyph is a list of 5 row strings.
import pixelkit as pk

GLYPHS = {
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "2": ["###", "..#", "###", "#..", "###"],
    "3": ["###", "..#", ".##", "..#", "###"],
    "4": ["#.#", "#.#", "###", "..#", "..#"],
    "5": ["###", "#..", "###", "..#", "###"],
    "6": ["###", "#..", "###", "#.#", "###"],
    "7": ["###", "..#", ".#.", ".#.", ".#."],
    "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "###"],
    "-": ["..", "..", "##", "..", ".."],
    ":": [".", "#", ".", "#", "."],
    " ": [".", ".", ".", ".", "."],
    "°": ["##", "##", "..", "..", ".."],
    "?": ["###", "..#", ".##", "...", ".#."],
}


def width(s, spacing=1):
    w = 0
    for ch in s:
        w += len(GLYPHS[ch][0]) + spacing
    return w - spacing if s else 0


def draw(x, y, s, rgb, spacing=1):
    """Draw string s with its top-left corner at (x, y). Returns end x."""
    for ch in s:
        g = GLYPHS[ch]
        for gy, row in enumerate(g):
            for gx, c in enumerate(row):
                if c == "#":
                    pk.set(x + gx, y + gy, rgb)
        x += len(g[0]) + spacing
    return x - spacing
