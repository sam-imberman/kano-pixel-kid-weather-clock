# Current Montreal weather from Open-Meteo (free, no API key).
import time
import config

try:
    import requests
except ImportError:
    import urequests as requests

REFRESH_MS = 15 * 60 * 1000
RETRY_MS = 60 * 1000

URL = (
    "http://api.open-meteo.com/v1/forecast"
    "?latitude={}&longitude={}"
    "&current=temperature_2m,weather_code,is_day"
).format(config.LATITUDE, config.LONGITUDE)

temperature = None  # degrees C (float)
code = None  # WMO weather code
is_day = True
_next_fetch = None


def _fetch():
    global temperature, code, is_day
    r = requests.get(URL)
    try:
        cur = r.json()["current"]
    finally:
        r.close()
    temperature = cur["temperature_2m"]
    code = cur["weather_code"]
    is_day = bool(cur["is_day"])
    print("weather:", temperature, "C code", code, "day" if is_day else "night")


def tick(online):
    """Call regularly. Fetches when due; keeps the last good reading on error."""
    global _next_fetch
    now = time.ticks_ms()
    if not online:
        return
    if _next_fetch is not None and time.ticks_diff(now, _next_fetch) < 0:
        return
    try:
        _fetch()
        _next_fetch = time.ticks_add(now, REFRESH_MS)
    except Exception as e:
        print("weather error:", e)
        _next_fetch = time.ticks_add(now, RETRY_MS)
