# Team 16 submission status

Repository: https://github.com/lenuence/Network_ESP32

## Included

- All three members' implementation merged into main.
- ESP32 firmware, mobile dashboard, API, WPA2 setup and MAC authorization.
- Setup/deployment/registration instructions, layer design and three MAC limits.
- Team responsibilities and preserved author history on GitHub.
- Ten physical touch-accuracy observations and four emulated phone widths.
- 14 host regressions, 20 live laptop API/TCP checks and seven live
  authorization/restoration checks; raw results included.
- Operator-reported phone LED/touch/synchronization checks, labelled separately.
- Design/results report in Markdown and PDF, with missing measurements disclosed.
- Header-only touch-delay template, phone latency page and results calculator.
- Source-archive builder that excludes private configuration and MAC files.

The extra unregistered phone is intentionally left denied, per the operator.
It does not need registration unless it becomes one of the two demo phones.

## Required items still missing

1. **Phone latency:** at least 10 valid GET /api/status readings at 1 m and 10
   at the room end, both averages and comparison. Use /latency.html and save CSV.
2. **Filmed touch delay:** at least 10 wire-to-phone delays, mean and polling
   comparison. Preserve the video and frame references. Accuracy counts do not
   supply this metric.
3. **Final demo rehearsal:** two registered phones plus laptop together,
   physical power-cycle/reconnection, actual phone registration and continued
   touch operation while another client disconnects. Some behavior already has
   software/laptop coverage or operator reports; remaining observations are not
   marked passed.
4. **Administration:** confirm assigned team 16, complete member details if
   requested by CMS, team-form submission and TA booking. These are not verified
   by the repository. All members attend and prepare the oral defense.

The archive is a prepared snapshot, **not evidence that these requirements are
complete**. The report retains a draft label until the results exist. No final
CMS submission or appointment booking has been performed.

## Once measurements exist

Save phone output as results/status-latency.csv. Fill the touch-delay template
with the actual video fps, touch/display frame indices and video references;
save it as results/touch-delay.csv. From the repository root:

```text
python tools/summarize_results.py
python tools/export_report.py
```

The calculator writes measured averages/comparisons to results/performance-summary.json
and docs/performance-results.md. Review the actual values, incorporate them into
README and the report, update draft/status labels, commit and regenerate the
source package. Never use invented or laptop measurements as phone results.
