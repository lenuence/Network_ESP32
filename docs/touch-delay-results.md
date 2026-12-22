# Filmed touch-delay estimates

Ten visible GPIO 4 presses were paired with phone counter changes from 20 to 30.
The operator confirmed direct GPIO 4 pin contact: the wire's free end was not
used. Source: `results/touch-delay-source.mp4`; source hash and timing metadata:
`results/touch-video-metadata.json`.

**Mean: approximately 529 ms** (calculated 528.83 ms). Range: **348-918 ms**.
The mean is about **29 ms above** the dashboard's 500 ms polling interval.
Individual delays can be shorter than 500 ms because a touch may occur shortly
before the next poll. Touch sampling/debounce, request time and rendering also
contribute; this experiment does not isolate those components.

| Trial | Counter | Selected contact (s) | First new count (s) | Estimated delay (ms) |
| --- | --- | --- | --- | --- |
| 1 | 20 to 21 | 1.583333 | 2.501667 | 918.3 |
| 2 | 21 to 22 | 4.528333 | 4.940000 | 411.7 |
| 3 | 22 to 23 | 7.030000 | 7.378333 | 348.3 |
| 4 | 23 to 24 | 9.373333 | 9.753333 | 380.0 |
| 5 | 24 to 25 | 11.811667 | 12.381667 | 570.0 |
| 6 | 25 to 26 | 14.250000 | 14.851667 | 601.7 |
| 7 | 26 to 27 | 16.846667 | 17.290000 | 443.3 |
| 8 | 27 to 28 | 19.190000 | 19.760000 | 570.0 |
| 9 | 28 to 29 | 21.533333 | 22.166667 | 633.3 |
| 10 | 29 to 30 | 23.750000 | 24.161667 | 411.7 |

## Method and limitations

Manually select the first apparent finger-pad contact at the header and the
first frame visibly showing the incremented counter. Frames are numbered from
zero in decoded order. Delay = (display PTS - contact PTS) * 1000, not frame
difference / 60. The uploaded WhatsApp copy has 948 frames over 31.603 s, average
about 30 fps, with 897 gaps of 19/600 s and 50 of 38/600 s. The selected camera
setting of 60 fps therefore cannot be used to time this received file.

The thumb partly hides the exact electrical contact point. These are **visual
estimates**, not electrically instrumented measurements. Moving a selected
contact by roughly three decoded frames changes a delay by about 0.1 s; this
is a sensitivity guide, not a calibrated confidence interval. The screen change
also lies between the previous and first changed frame (about 32-63 ms apart).
Decimal places in CSV record arithmetic, not millisecond measurement accuracy.
All ten selected visual delays are below 2 seconds. For tighter accuracy or a
strict wire-end protocol, repeat with the board stationary and exposed wire-end
contact visible from the side; retain the original camera file before messaging.

## Reproduce

- Raw selections: `results/touch-delay.csv`; full timestamps: `results/touch-video-frames.csv`.
- Four-panel before/after evidence: `results/touch-evidence/trial-01.jpg` through `trial-10.jpg`.
- With `av` and `Pillow` installed: `python tools/extract_touch_evidence.py` verifies
  source hash and timestamp selections and recreates the evidence sheets.
- `python tools/summarize_results.py` recalculates both metrics from their CSVs.
