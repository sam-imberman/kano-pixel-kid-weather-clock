# The three screens: clock, weather, and bedtime moon.
import json
import time
import random
import pixelkit as pk
import font
import icons
import colors
import config

PREFS_FILE = "prefs.json"
HUE_STEP = 8  # degrees per joystick step
SAT_STEP = 0.1


# --- Clock ------------------------------------------------------------------

class Clock:
    def __init__(self):
        self.hue = 200.0
        self.sat = 0.0  # start white
        self._dirty_at = None
        try:
            with open(PREFS_FILE) as f:
                p = json.load(f)
            self.hue = p.get("hue", self.hue)
            self.sat = p.get("sat", self.sat)
        except (OSError, ValueError):
            pass

    def color(self):
        return colors.hsv(self.hue, self.sat)

    def handle_input(self):
        changed = False
        if pk.pressed("left"):
            self.hue = (self.hue - HUE_STEP) % 360
            changed = True
        if pk.pressed("right"):
            self.hue = (self.hue + HUE_STEP) % 360
            changed = True
        if pk.pressed("up"):
            self.sat = min(1.0, self.sat + SAT_STEP)
            changed = True
        if pk.pressed("down"):
            self.sat = max(0.0, self.sat - SAT_STEP)
            changed = True
        if pk.pressed("click"):
            self.sat = 0.0  # back to white
            changed = True
        if changed:
            self._dirty_at = time.ticks_ms()
        # Save 3s after the last change, to spare the flash.
        if self._dirty_at is not None and time.ticks_diff(time.ticks_ms(), self._dirty_at) > 3000:
            self._dirty_at = None
            try:
                with open(PREFS_FILE, "w") as f:
                    json.dump({"hue": self.hue, "sat": self.sat}, f)
            except OSError as e:
                print("prefs save error:", e)

    def draw(self, t, frame):
        """t: local time tuple or None if the clock isn't set yet."""
        c = self.color()
        y = 1
        # Layout (16 columns): H H : M M  ->  0-2, 4-6, colon 7, 9-11, 13-15
        if t is None:
            for x in (0, 4, 9, 13):
                font.draw(x, y, "-", c)
            colon_on = True
        else:
            hh = "%02d" % t[3]
            mm = "%02d" % t[4]
            font.draw(0, y, hh[0], c)
            font.draw(4, y, hh[1], c)
            font.draw(9, y, mm[0], c)
            font.draw(13, y, mm[1], c)
            colon_on = t[5] % 2 == 0
        if colon_on:
            pk.set(7, y + 1, c)
            pk.set(7, y + 3, c)
        # A little dot that walks along the bottom row once a minute.
        if t is not None:
            dim = (c[0] // 4, c[1] // 4, c[2] // 4)
            pk.set(t[5] * 16 // 60, 7, dim)


# --- Weather ----------------------------------------------------------------

def draw_weather(wx, frame):
    if wx.temperature is None:
        icons.draw("cloud", 0, 0, frame)
        font.draw(12, 1, "?", (120, 120, 150))
        return

    icons.draw(icons.kind_for(wx.code, wx.is_day), 0, 0, frame)

    t = int(round(wx.temperature))
    c = colors.temperature(t, config.COLD_TEMP, config.MILD_TEMP, config.HOT_TEMP)
    s = "%d°" % t
    region = 9  # columns 7..15
    if font.width(s) > region:
        s = "%d" % t
    w = font.width(s)
    x = 16 - w
    if x < 7:
        # "-12" style needs 10 columns: crop the icon to 5 columns plus a gap.
        for yy in range(8):
            pk.set(x - 1, yy, (0, 0, 0))
            pk.set(x, yy, (0, 0, 0))
    font.draw(x, 1, s, c)


# --- Bedtime moon -------------------------------------------------------------

MOON = [
    "..MMM...",
    ".MM.....",
    "MM......",
    "MM......",
    "MM......",
    ".MM.....",
    "..MMM...",
]
MOON_COLOR = (255, 220, 120)

_stars = None


def draw_moon(frame):
    global _stars
    if _stars is None:
        _stars = [(random.randint(0, 15), random.randint(0, 7), random.randint(0, 40))
                  for _ in range(9)]
    # Stars twinkle at their own pace.
    for x, y, phase in _stars:
        v = (frame + phase) % 40
        level = v * 6 if v < 20 else (40 - v) * 6
        level = 30 + level
        pk.set(x, y, (level, level, min(255, level + 60)))
    # The moon sways gently.
    ox = 5 + (1 if (frame // 30) % 2 else 0)
    for y, row in enumerate(MOON):
        for x, ch in enumerate(row):
            if ch == "M":
                pk.set(ox + x, y, MOON_COLOR)
    # Sleepy "z" floats up beside the moon.
    zf = (frame // 8) % 8
    zx, zy = 11 + zf // 3, 6 - zf
    if zy >= 0:
        pk.set(zx, zy, (150, 150, 255))
