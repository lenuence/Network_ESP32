"""Summarize actual phone/video datasets; refuse missing or incomplete data."""
import csv
import json
import math
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]


def finite(value, positive=False):
    number = float(value)
    if not math.isfinite(number) or number < 0 or (positive and number == 0):
        raise ValueError("Measurements must be finite and non-negative; fps must be positive")
    return number


def summarize_latency(rows):
    groups = {"near": [], "far": []}
    failed = 0
    for row in rows:
        if row["position"] not in groups:
            raise ValueError("Latency positions must be near or far")
        if row["result"] != "ok":
            failed += 1
            continue
        groups[row["position"]].append(finite(row["latency_ms"]))
    if any(len(values) < 10 for values in groups.values()):
        raise ValueError("Need at least 10 successful phone latency readings at each position")
    near, far = mean(groups["near"]), mean(groups["far"])
    return {"near_samples": len(groups["near"]), "far_samples": len(groups["far"]),
            "near_mean_ms": near, "far_mean_ms": far,
            "far_minus_near_ms": far - near,
            "far_minus_near_percent": 100 * (far - near) / near if near else None,
            "failed_attempts": failed}


def summarize_touch(rows):
    delays = []
    trials = set()
    time_bases = set()
    for row in rows:
        trial = int(row["trial"])
        if trial < 1 or trial in trials:
            raise ValueError("Touch trial numbers must be positive and unique")
        trials.add(trial)
        start, end = int(row["touch_frame"]), int(row["display_frame"])
        if start < 0 or end < start or not row["video_reference"].strip():
            raise ValueError("Need ordered non-negative frames and a video reference")
        if row.get("touch_time_s") or row.get("display_time_s"):
            contact, display = finite(row["touch_time_s"]), finite(row["display_time_s"])
            if display < contact:
                raise ValueError("Display time must not precede contact time")
            delays.append((display - contact) * 1000)
            time_bases.add("video presentation timestamps")
        else:
            fps = finite(row["fps"], positive=True)
            delays.append((end - start) * 1000 / fps)
            time_bases.add("constant frame rate")
    if len(delays) < 10:
        raise ValueError("Need at least 10 filmed phone touch delays")
    average = mean(delays)
    return {"samples": len(delays), "mean_ms": average,
            "minimum_ms": min(delays), "maximum_ms": max(delays),
            "polling_interval_ms": 500, "mean_minus_polling_interval_ms": average - 500,
            "sample_delay_ms": delays, "time_bases": sorted(time_bases)}


def read(name):
    with (ROOT / "results" / name).open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def main():
    # Validate both inputs before writing any numerical result.
    latency = summarize_latency(read("status-latency.csv"))
    touch = summarize_touch(read("touch-delay.csv"))
    output = {"latency": latency, "touch_delay": touch,
              "note": "Input provenance/setup must be confirmed by the operator; calculator cannot verify it."}
    (ROOT / "results/performance-summary.json").write_text(json.dumps(output, indent=2) + "\n")
    comparison = ("undefined (near mean is zero)" if latency["far_minus_near_percent"] is None
                  else "%.2f%%" % latency["far_minus_near_percent"])
    text = ("# Measured performance\n\n"
            "Verify the input CSVs came from the required phone and video setup.\n\n"
            "- Phone latency at 1 m: %.2f ms mean (%d samples).\n"
            "- Phone latency at room end: %.2f ms mean (%d samples).\n"
            "- Room end minus near: %.2f ms (%s); %d failed attempts retained.\n"
            "- Filmed visual touch-delay estimate: %.2f ms mean (%d samples).\n"
            "- Touch mean minus 500 ms polling: %.2f ms. Sampling, request time,\n"
            "  poll phase and video-frame uncertainty also contribute.\n") % (
                latency["near_mean_ms"], latency["near_samples"],
                latency["far_mean_ms"], latency["far_samples"],
                latency["far_minus_near_ms"], comparison, latency["failed_attempts"],
                touch["mean_ms"], touch["samples"], touch["mean_minus_polling_interval_ms"])
    (ROOT / "docs/performance-results.md").write_text(text)
    print(text)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit("Performance results not generated: " + str(exc))
