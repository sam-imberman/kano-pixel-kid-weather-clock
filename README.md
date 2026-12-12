# Kano Pixel Kit: kid weather clock

MicroPython firmware for a Kano Pixel Kit (ESP32 with a 16×8 RGB LED matrix):

- **Dial turned left:** 24-hour clock.
  - Joystick ←/→ changes the hue, ↑/↓ changes the saturation, and a click resets the colour to white.
  - The colour choice survives power-off.
- **Dial turned right:** current Montreal weather. An animated icon sits beside the temperature in °C,
  on a colour gradient: deep blue at -20 °C, icy cyan at 0 °C, green, yellow
  at 10 °C, then orange to red at 25 °C (`COLD_TEMP` / `MILD_TEMP` / `HOT_TEMP`)
- **Bedtime:** at `BEDTIME` a moon and stars animation plays for `MOON_MINUTES`. After that the display dims to `NIGHT_BRIGHTNESS` until `WAKE_TIME`.
- A tiny red dot in the top-right corner means there's no WiFi.

Weather comes from [Open-Meteo](https://open-meteo.com/) (no API key needed). Time comes from NTP and is converted to Eastern time, with daylight saving handled.

## Setup

```sh
make venv                     # .venv with esptool + mpremote
cp src/config.example.py src/config.py   # then add WiFi details and bedtime
```

### One-time flashing

```sh
make info      # detect the chip and flash size
make backup    # saves backup/kano-original-firmware.bin (+ .sha256)
# Download the ESP32_GENERIC .bin from https://micropython.org/download/ESP32_GENERIC/
# into firmware/
make flash
```

To go back to the stock Kano firmware: `make restore-kano`.

An off-machine copy of the backup is kept at `smb://files/backups/sami/kano-pixel/`.
Check it with `shasum -a 256 -c kano-original-firmware.bin.sha256`. The dump includes
the WiFi credentials the Kano firmware had saved, so keep it private.

## Day-to-day

```sh
make deploy          # copy src/*.py to the board and restart it
make repl            # MicroPython REPL (Ctrl-C stops main.py, Ctrl-] exits)
make run F=foo.py    # run a file on the board without copying it
python3 tools/preview.py   # draw the screens in your terminal and run logic checks
```

`PORT` is auto-detected (`/dev/cu.usbserial-*`). Override it with `make deploy PORT=/dev/cu.…`.

## Files

| file | what |
|---|---|
| `src/main.py` | main loop, dial → mode, bedtime logic |
| `src/modes.py` | clock / weather / moon screens |
| `src/pixelkit.py` | LEDs, dial, joystick, buttons |
| `src/font.py` | 3×5 digit font |
| `src/icons.py` | animated 7×8 weather icons, WMO-code mapping |
| `src/timekeep.py` | WiFi, NTP, Montreal DST |
| `src/weather.py` | Open-Meteo fetch every 15 min |
| `src/colors.py` | HSV and temperature colours |
| `tools/preview.py` | desktop preview + tests (no hardware) |
