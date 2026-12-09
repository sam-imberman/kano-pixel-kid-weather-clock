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


def temperature(t, cold, mild, hot):
    """Colour for temperature t on a rainbow gradient:
    deep blue at `cold`, icy cyan at 0 C, yellow at `mild`, red at `hot`."""
    stops = ((cold, 230), (0, 190), (mild, 52), (hot, 0))  # (temp C, hue)
    if t <= stops[0][0]:
        return hsv(stops[0][1], 1.0)
    for (t0, h0), (t1, h1) in zip(stops, stops[1:]):
        if t <= t1:
            return hsv(h0 + (h1 - h0) * (t - t0) / (t1 - t0), 1.0)
    return hsv(stops[-1][1], 1.0)
