"""Run on the ESP32 to check LED output and the touch state machine."""
from machine import Pin
from time import sleep_ms
import hardware


def run():
    hardware.set_led("off")
    assert hardware.get_led_state() == "off" and Pin(2).value() == 0
    for state, value in (("on", 1), ("off", 0)):
        hardware.set_led(state)
        assert hardware.get_led_state() == state and Pin(2).value() == value
        sleep_ms(500)
    for invalid in ("invalid", "ON", "", None, 1, {}):
        try:
            hardware.set_led(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid LED state accepted")
        assert hardware.get_led_state() == "off" and Pin(2).value() == 0
    print("LED: PASS (off/on/off, GPIO readback, invalid input)")

    counter = hardware.TouchCounter(1000)
    counter.update(600, 0)
    counter.update(1000, 10)
    assert counter.count == 0
    for index in range(10):
        now = 100 + index * 1000
        counter.update(600, now)
        counter.update(600, now + 100)
        counter.update(600, now + 500)
        counter.update(800, now + 550)
        assert counter.count == index + 1 and counter.pressed
        counter.update(1000, now + 600)
        counter.update(1000, now + 700)
        assert not counter.pressed
    assert counter.count == 10
    print("Touch logic: PASS (10 cycles, held input, noise, hysteresis)")


if __name__ == "__main__":
    run()
