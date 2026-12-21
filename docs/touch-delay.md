# Touch delay

Film the finger, wire and dashboard together for 10 separate touches, waiting 2 seconds between touches. Record the video frame rate.

For each touch: delay_ms = (first frame showing the new count - first frame touching the wire) * 1000 / fps. Average all 10 delays and compare with 500 ms polling plus 100 ms touch sampling and 30 ms debounce. At 100 ms sampling, debounce normally confirms a touch on the next sample. Video frame timing adds uncertainty of roughly 1-2 frames.

Final results must use a phone on the ESP32 Wi-Fi network. Phone-width browser checks are emulation. Laptop-screen recordings through the USB test bridge are provisional and must be labelled separately.
