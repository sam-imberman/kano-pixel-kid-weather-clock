# 7x8 weather icons, drawn from palette strings, with simple animation.
import pixelkit as pk

PALETTE = {
    "Y": (255, 200, 0),  # sun
    "O": (255, 90, 0),  # sun rays
    "W": (220, 230, 255),  # cloud
    "G": (110, 120, 150),  # grey cloud
    "D": (60, 60, 90),  # storm cloud
    "B": (0, 110, 255),  # rain
    "C": (170, 240, 255),  # snow
    "L": (255, 255, 60),  # lightning
    "M": (255, 230, 140),  # moon
    "S": (160, 160, 255),  # star
}

ICON_W = 7

SUN = [
    "O..O..O",
    ".OYYYO.",
    ".YYYYY.",
    "OYYYYYO",
    ".YYYYY.",
    ".OYYYO.",
    "O..O..O",
    ".......",
]

MOON = [
    "..MMM..",
    ".MM...S",
    "MM.....",
    "MM...S.",
    "MM.....",
    ".MM....",
    "..MMM.S",
    ".......",
]

PARTLY_DAY = [
    "...O.O.",
    "....YY.",
    "...YYYO",
    ".WW.YY.",
    "WWWW...",
    "WWWWWW.",
    ".WWWWW.",
    ".......",
]

PARTLY_NIGHT = [
    "....MM.",
    "...M..S",
    "...M...",
    ".WW.MM.",
    "WWWW...",
    "WWWWWW.",
    ".WWWWW.",
    ".......",
]

CLOUD = [
    ".......",
    "..WW...",
    ".WWWWW.",
    "WWWWWWW",
    "WWWWWWW",
    ".WWWWW.",
    ".......",
    ".......",
]

FOG = [
    ".......",
    "GGGGG..",
    ".......",
    "..GGGGG",
    ".......",
    "GGGGG..",
    ".......",
    "..GGGGG",
]

RAIN_CLOUD = [
    "..GG...",
    ".GGGGG.",
    "GGGGGGG",
    ".GGGGG.",
]

STORM_CLOUD = [
    "..DD...",
    ".DDDDD.",
    "DDDDDDD",
    ".DDDDD.",
]

# Falling precipitation patterns (rows 4-7), scrolled downward over time.
RAIN_DROPS = [
    ".B...B.",
    "...B...",
    "B....B.",
    "..B....",
]

SNOW_FLAKES = [
    "C...C..",
    "..C...C",
    ".C..C..",
    "...C..C",
]

BOLT = [
    "...L...",
    "..L....",
    "...L...",
    "..L....",
]


def _draw_rows(rows, x0, y0):
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                pk.set(x0 + x, y0 + y, PALETTE[c])


def _twinkle(rows, frame):
    # Dim some stars on alternate phases so they twinkle.
    out = []
    for y, row in enumerate(rows):
        if (frame // 6 + y) % 3 == 0:
            row = row.replace("S", ".")
        out.append(row)
    return out


def _falling(pattern, frame, speed):
    n = len(pattern)
    off = (frame // speed) % n
    return [pattern[(i - off) % n] for i in range(n)]


def kind_for(code, is_day):
    """Map a WMO weather code (Open-Meteo) to an icon kind."""
    if code in (0, 1):
        return "sun" if is_day else "moon"
    if code == 2:
        return "partly_day" if is_day else "partly_night"
    if code == 3:
        return "cloud"
    if code in (45, 48):
        return "fog"
    if 51 <= code <= 67 or 80 <= code <= 82:
        return "rain"
    if 71 <= code <= 77 or code in (85, 86):
        return "snow"
    if 95 <= code <= 99:
        return "storm"
    return "cloud"


def draw(kind, x0, y0, frame):
    if kind == "sun":
        rows = SUN
        if (frame // 10) % 2:  # pulse the rays
            rows = [r.replace("O", ".") for r in rows]
        _draw_rows(rows, x0, y0)
    elif kind == "moon":
        _draw_rows(_twinkle(MOON, frame), x0, y0)
    elif kind == "partly_day":
        _draw_rows(PARTLY_DAY, x0, y0)
    elif kind == "partly_night":
        _draw_rows(_twinkle(PARTLY_NIGHT, frame), x0, y0)
    elif kind == "cloud":
        # bob gently up and down
        _draw_rows(CLOUD, x0, y0 + (1 if (frame // 20) % 2 else 0))
    elif kind == "fog":
        rows = FOG if (frame // 15) % 2 == 0 else [r[2:] + r[:2] for r in FOG]
        _draw_rows(rows, x0, y0)
    elif kind == "rain":
        _draw_rows(_falling(RAIN_DROPS, frame, 3), x0, y0 + 4)
        _draw_rows(RAIN_CLOUD, x0, y0)
    elif kind == "snow":
        _draw_rows(_falling(SNOW_FLAKES, frame, 8), x0, y0 + 4)
        _draw_rows(RAIN_CLOUD, x0, y0)
    elif kind == "storm":
        _draw_rows(_falling(RAIN_DROPS, frame, 3), x0, y0 + 4)
        if (frame // 4) % 6 == 0:  # occasional flash
            _draw_rows(BOLT, x0, y0 + 4)
        _draw_rows(STORM_CLOUD, x0, y0)
    else:
        _draw_rows(CLOUD, x0, y0)
