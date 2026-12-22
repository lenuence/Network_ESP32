"""Regenerate manually selected evidence frames; requires av and Pillow."""
import csv
import hashlib
import json
from pathlib import Path
import av
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]


def main():
    source = ROOT / "results/touch-delay-source.mp4"
    metadata = json.loads((ROOT / "results/touch-video-metadata.json").read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == metadata["sha256"]
    with (ROOT / "results/touch-delay.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    video = av.open(str(source))
    frames = list(video.decode(video=0))
    output = ROOT / "results/touch-evidence"
    output.mkdir(exist_ok=True)
    font = ImageFont.load_default(size=17)
    for row in rows:
        a, b = int(row["touch_frame"]), int(row["display_frame"])
        assert abs(float(frames[a].time) - float(row["touch_time_s"])) < 1e-8
        assert abs(float(frames[b].time) - float(row["display_time_s"])) < 1e-8
        assert abs((float(frames[b].time) - float(frames[a].time)) * 1000
                   - float(row["delay_ms"])) < 1e-5
        sheet = Image.new("RGB", (720, 840), "white")
        draw = ImageDraw.Draw(sheet)
        draw.text((10, 5), "Trial %s: visual estimate %.0f ms" %
                  (row["trial"], float(row["delay_ms"])), fill="black", font=font)
        selections = [(a - 1, "Before selected contact", (230, 70, 576, 410)),
                      (a, "Selected contact estimate", (230, 70, 576, 410)),
                      (b - 1, "Previous counter frame", (35, 525, 270, 810)),
                      (b, "First new counter frame", (35, 525, 270, 810))]
        for j, (index, label, crop) in enumerate(selections):
            frame = frames[index]
            image = frame.to_image().rotate(frame.rotation, expand=True).crop(crop)
            image.thumbnail((350, 340))
            x, y = j % 2 * 360, 40 + j // 2 * 400
            draw.text((x + 5, y), label, fill="black", font=font)
            draw.text((x + 5, y + 22), "frame %d | %.6f s" %
                      (index, float(frame.time)), fill="black", font=font)
            sheet.paste(image, (x + 5, y + 47))
        sheet.save(output / ("trial-%02d.jpg" % int(row["trial"])), quality=90)
    print("Verified source/PTS selections and exported", len(rows), "evidence sheets")


if __name__ == "__main__":
    main()
