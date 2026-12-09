BLUE = (40, 120, 255)
YELLOW = (255, 200, 0)
RED = (255, 30, 10)
WHITE = (255, 255, 255)


def hsv(h, s, v=1.0):
    """h in 0..360, s and v in 0..1 -> (r, g, b) 0..255"""
    h = h % 360
    c = v * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = v - c
    if h < 60:
        r, g, b = c, x, 0
    elif h < 120:
        r, g, b = x, c, 0
    elif h < 180:
        r, g, b = 0, c, x
    elif h < 240:
        r, g, b = 0, x, c
    elif h < 300:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    return (int((r + m) * 255), int((g + m) * 255), int((b + m) * 255))


def temperature(t, cold_max, hot_min):
    if t <= cold_max:
        return BLUE
    if t >= hot_min:
        return RED
    return YELLOW
