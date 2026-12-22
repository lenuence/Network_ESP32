# Phone status latency

Source: `results/status-latency-source.png`, supplied by the operator. All 20
visible readings were transcribed into `results/status-latency.csv`; no values
were generated. `start_utc` is blank because timestamps are not visible.

The operator confirmed the near run was at 1 metre and the far run at the far
end of the room. Exact far distance, phone model and measurement time were not
provided. The page measures GET /api/status through receipt of its response body.

- 1 metre: 10 successful replies, mean **105.95 ms**.
- Room end: 10 successful replies, mean **109.05 ms**.
- Room end minus near: **3.10 ms**, or **2.93%** higher in this run.
- All 20 displayed attempts were marked `ok`.

Calculation: `tools/summarize_results.py` latency function; machine-readable
summary: `results/status-latency-summary.json`. Filmed touch-delay estimates are now recorded in docs/touch-delay-results.md;
both metrics are included in the design/results report.
