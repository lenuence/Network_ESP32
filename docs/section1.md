# Section 1

- LED: on/off, GPIO readback and invalid-input checks passed on COM5.
- Touch: 10 simulated cycles, held input, noise and hysteresis passed on ESP32.
- GPIO 4 physical test: baseline 749; 10 touches = 10 counts. Held touches did not repeat; all releases registered. Results: results/touch-count.csv.
- Dashboard: live LED control, two-tab sync, disconnect and 403 handling passed over a local USB test bridge; client rows used fixture data.
- Phone layout: browser checks passed at 320/360/390/430 px; no page overflow, 48 px buttons. Results: results/phone-layout.csv.
- Combined Wi-Fi: operator reported phone LED/touch and two-phone sync passed; live laptop server checks passed. Ten filmed direct-pin visual estimates: mean about 529 ms; see docs/touch-delay-results.md for timestamps and uncertainty.

Upload hardware.py; call calibrate_touch() once with the wire untouched, then update_touch() about every 100 ms. Use get_led_state(), set_led(state) and get_touch_count() in the API. Serve www/ from the ESP32. Status polling: 500 ms; devices: 3 s.
