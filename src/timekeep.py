# WiFi, NTP sync, and Montreal (America/Toronto rules) local time.
import time
import network
import ntptime
import config

RESYNC_MS = 60 * 60 * 1000  # re-sync the clock hourly
RECONNECT_MS = 30 * 1000

_wlan = network.WLAN(network.STA_IF)
_synced = False
_last_sync = None
_last_connect = None


def connect():
    global _last_connect
    _wlan.active(True)
    if not _wlan.isconnected():
        try:
            _wlan.connect(config.WIFI_SSID, config.WIFI_PASSWORD)
        except OSError as e:
            print("wifi connect error:", e)
    _last_connect = time.ticks_ms()


def online():
    return _wlan.isconnected()


def synced():
    return _synced


def tick():
    """Call regularly from the main loop. Keeps WiFi up and the clock synced."""
    global _synced, _last_sync
    now = time.ticks_ms()
    if not _wlan.isconnected():
        if _last_connect is None or time.ticks_diff(now, _last_connect) > RECONNECT_MS:
            connect()
        return
    if _last_sync is None or time.ticks_diff(now, _last_sync) > RESYNC_MS:
        _last_sync = now
        try:
            ntptime.settime()  # sets the RTC to UTC
            _synced = True
            print("time synced:", localtime())
        except Exception as e:
            print("ntp error:", e)
            # try again in a minute rather than an hour
            _last_sync = time.ticks_add(now, -RESYNC_MS + 60_000)


def _first_sunday(year, month):
    wd = time.gmtime(time.mktime((year, month, 1, 0, 0, 0, 0, 0)))[6]  # Mon=0
    return 1 + (6 - wd) % 7


def utc_offset_hours(utc_secs):
    """Eastern time: UTC-4 from 2nd Sunday of March 02:00 local
    until 1st Sunday of November 02:00 local, else UTC-5."""
    year = time.gmtime(utc_secs)[0]
    start = time.mktime((year, 3, _first_sunday(year, 3) + 7, 7, 0, 0, 0, 0))
    end = time.mktime((year, 11, _first_sunday(year, 11), 6, 0, 0, 0, 0))
    return -4 if start <= utc_secs < end else -5


def localtime():
    """(year, month, day, hour, minute, second, weekday, yearday) in Montreal."""
    utc = time.time()
    return time.gmtime(utc + utc_offset_hours(utc) * 3600)
