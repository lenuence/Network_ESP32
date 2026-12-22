# Team 16 submission status

Repository: https://github.com/lenuence/Network_ESP32

## Included

- All three members' implementation merged into main, with author history preserved.
- Complete firmware/dashboard, deployment/registration steps and layer design.
- Physical touch-accuracy data, layout emulation, 14 firmware host tests,
  four calculator tests, 20 live laptop API/TCP and seven access/restoration checks.
- Operator-reported phone LED/touch/synchronization checks, labelled separately.
- Phone latency: 10 near + 10 room-end samples, means 105.95/109.05 ms,
  difference 3.10 ms (2.93%); CSV transcribed from the supplied photo.
- Ten filmed direct-GPIO-4 contact-to-display visual estimates: mean about
  529 ms, range 348-918 ms. Video timestamps, selections, source footage,
  evidence sheets and uncertainty are preserved. The wire end was not used;
  the operator confirmed direct pin contact. Roughly 0.1 s selection sensitivity.
- README, design/results Markdown and PDF, two datasets and comparisons.
- Reproducible calculation/export/archive tools; credentials excluded.

The extra unregistered phone remains denied, as requested. It does not need
registration unless it becomes one of the two demo phones.

## Remaining live rehearsal and administration

1. Rehearse two registered phones plus laptop together, physical power-cycle
   and reconnect, actual phone registration and continued touch operation during
   another client's disconnection. Existing laptop coverage/operator reports do
   not automatically complete every remaining observation in demo-checklist.md.
2. Confirm assigned team 16, team-form submission and TA appointment in CMS.
   Complete member details if requested there. All members attend and prepare
   the oral defense. No CMS submission or appointment booking is claimed.
3. For tighter measurement precision or strict adherence to the wire-end filming
   instructions, repeat with exposed wire-end contact visible and retain the
   original camera file. Current report explicitly describes direct pin contact
   and visual uncertainty; it does not claim an electrically timed result.

## Rebuild

```text
python tools/summarize_results.py
python tools/export_report.py
```

Review changes, commit them, then run `python tools/package_submission.py`.
The archive is a public source snapshot, not proof that remaining rehearsal or
CMS steps are complete. Keep real ap_config.json and allowed_macs.json locally
and on the device; they are excluded from Git and the archive.
