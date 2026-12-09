# Kid-friendly clock + Montreal weather + bedtime night-light for the Kano Pixel Kit.
#
#   Dial to the left  -> 24h clock (joystick: left/right = hue, up/down = saturation,
#                        click = back to white)
#   Dial to the right -> weather icon + temperature
#   Bedtime           -> moon animation, then dim until wake time
import time
import pixelkit as pk
import timekeep
import weather
import modes
import colors
import config

FRAME_MS = 50  # ~20 fps
DIAL_MID = 2048
DIAL_HYST = 150


def minutes(hm):
    return hm[0] * 60 + hm[1]


def bedtime_phase(t):
    """'day', 'moon', or 'night' for local time tuple t."""
    if t is None:
        return "day"
    now = t[3] * 60 + t[4]
    bed = minutes(config.BEDTIME)
    wake = minutes(config.WAKE_TIME)
    since_bed = (now - bed) % 1440
    night_len = (wake - bed) % 1440
    if since_bed >= night_len:
        return "day"
    if since_bed < config.MOON_MINUTES:
        return "moon"
    return "night"


def boot_animation():
    pk.set_brightness(config.BRIGHTNESS)
    for f in range(32):
        pk.clear()
        for x in range(16):
            for y in range(8):
                if (x + y) <= f:
                    pk.set(x, y, colors.hsv((x + y) * 20 + f * 10, 1.0))
        pk.show()
        time.sleep_ms(25)


def main():
    boot_animation()
    timekeep.connect()
    clock = modes.Clock()
    mode = "clock" if pk.dial() < DIAL_MID else "weather"
    frame = 0

    while True:
        start = time.ticks_ms()
        pk.poll()
        timekeep.tick()
        weather.tick(timekeep.online())

        d = pk.dial()
        if mode == "clock" and d > DIAL_MID + DIAL_HYST:
            mode = "weather"
        elif mode == "weather" and d < DIAL_MID - DIAL_HYST:
            mode = "clock"

        t = timekeep.localtime() if timekeep.synced() else None
        phase = bedtime_phase(t)

        pk.clear()
        if phase == "moon":
            pk.set_brightness(config.BRIGHTNESS)
            modes.draw_moon(frame)
        else:
            pk.set_brightness(config.NIGHT_BRIGHTNESS if phase == "night" else config.BRIGHTNESS)
            if mode == "clock":
                clock.handle_input()
                clock.draw(t, frame)
            else:
                modes.draw_weather(weather, frame)
            if not timekeep.online():
                pk.set(15, 0, (80, 0, 0))  # tiny red dot: no WiFi
        pk.show()

        frame += 1
        elapsed = time.ticks_diff(time.ticks_ms(), start)
        if elapsed < FRAME_MS:
            time.sleep_ms(FRAME_MS - elapsed)


main()
