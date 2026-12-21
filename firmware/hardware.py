from machine import Pin, TouchPad
from time import sleep_ms, ticks_ms, ticks_diff

led = Pin(2, Pin.OUT, value=0)
led_state = "off"
_touch = None
_counter = None


def set_led(state):
    global led_state

    if state == "on":
        led.value(1)
    elif state == "off":
        led.value(0)
    else:
        raise ValueError("State must be 'on' or 'off'")

    led_state = state


def get_led_state():
    return led_state


class TouchCounter:
    """Original ESP32: touched values fall below the calibrated baseline."""

    def __init__(self, baseline):
        if baseline <= 0:
            raise ValueError("Touch baseline must be positive")
        self.press_threshold = baseline * 0.70
        self.release_threshold = baseline * 0.85
        self.count = 0
        self.pressed = False
        self._candidate_since = None

    def update(self, value, now_ms):
        threshold = self.release_threshold if self.pressed else self.press_threshold
        changed = value >= threshold if self.pressed else value < threshold
        if not changed:
            self._candidate_since = None
        elif self._candidate_since is None:
            self._candidate_since = now_ms
        elif ticks_diff(now_ms, self._candidate_since) >= 30:
            self.pressed = not self.pressed
            self._candidate_since = None
            if self.pressed:
                self.count += 1
        return self.count


def calibrate_touch():
    """Call at startup with the GPIO 4 wire untouched."""
    global _touch, _counter
    _touch = TouchPad(Pin(4))
    readings = []
    for _ in range(20):
        readings.append(_touch.read())
        sleep_ms(20)
    readings.sort()
    baseline = (readings[9] + readings[10]) // 2
    counter = TouchCounter(baseline)
    if _counter is not None:
        counter.count = _counter.count
    _counter = counter
    return baseline


def update_touch():
    """Call about every 100 ms from the server loop; never sleeps."""
    if _counter is None:
        raise RuntimeError("Call calibrate_touch() before update_touch()")
    return _counter.update(_touch.read(), ticks_ms())


def get_touch_count():
    return 0 if _counter is None else _counter.count
