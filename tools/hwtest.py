# Hardware smoke test: run with  make run F=tools/hwtest.py  (needs pixelkit.py on the board)
import time
import pixelkit as pk

pk.set_brightness(0.2)
pk.clear()
pk.set(0, 0, (255, 0, 0))    # top-left: red
pk.set(15, 0, (0, 255, 0))   # top-right: green
pk.set(0, 7, (0, 0, 255))    # bottom-left: blue
pk.set(15, 7, (255, 255, 255))  # bottom-right: white
pk.show()
print("corners: TL red, TR green, BL blue, BR white")

end = time.ticks_add(time.ticks_ms(), 90000)
last = None
while time.ticks_diff(end, time.ticks_ms()) > 0:
    pk.poll()
    down = [n for n in pk.buttons if pk.held(n)]
    state = (pk.dial() // 256, tuple(down))
    if state != last:
        print("dial", pk.dial(), "held", down)
        last = state
    time.sleep_ms(50)
pk.clear()
pk.show()
