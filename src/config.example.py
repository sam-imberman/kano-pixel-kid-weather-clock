# Copy this file to config.py and fill it in. config.py is git-ignored.

WIFI_SSID = "your-network"
WIFI_PASSWORD = "your-password"

# Bedtime: a moon animation plays for MOON_MINUTES, then the display
# dims to NIGHT_BRIGHTNESS until WAKE_TIME. (hour, minute), 24-hour clock.
BEDTIME = (19, 30)
WAKE_TIME = (7, 0)
MOON_MINUTES = 5

# 0.0 - 1.0. The LEDs are very bright; 0.15-0.3 is plenty indoors.
BRIGHTNESS = 0.2
NIGHT_BRIGHTNESS = 0.03

# Temperature colours (degrees C):
#   temp <= COLD_MAX        -> blue
#   COLD_MAX < temp < HOT_MIN -> yellow
#   temp >= HOT_MIN         -> red
COLD_MAX = 2
HOT_MIN = 20

# Montreal
LATITUDE = 45.50
LONGITUDE = -73.57
