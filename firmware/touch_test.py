"""Run with a wire on GPIO 4. Leave it untouched during calibration."""
from time import sleep_ms
import hardware

print("Leave the wire untouched.")
sleep_ms(2000)
print("Baseline:", hardware.calibrate_touch())
print("Touch and release the free end; Ctrl+C stops the test.")
previous = hardware.get_touch_count()
try:
    while True:
        hardware.update_touch()
        count = hardware.get_touch_count()
        if count != previous:
            print("Touches:", count)
            previous = count
        sleep_ms(100)
finally:
    hardware.set_led("off")
