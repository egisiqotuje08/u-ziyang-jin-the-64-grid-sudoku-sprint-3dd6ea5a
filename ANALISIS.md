# Analysis — The 64-Grid Sudoku Sprint

Program: `main.py` (Python 3.13). Reads `/input/<id>.in` (first line N ≤ 64, then N 81-digit grids, unique solutions), writes N 81-digit solution lines to `/output/<id>.out`. Hidden final: 10 batches, 0.75 s cap each including interpreter startup.

## Algorithm (v5, adopted after 5 measured versions)
- Candidate arrays with naked/hidden singles propagation driven by incremental per-unit digit counts (replacing dirty-unit rescans), then MRV (minimum-remaining-values) search with forward checking.
- Version history measured interleaved on kit batches: v1 (dirty-unit rescans) p1 median 380 ms / p2 685 ms wall incl. startup; v2 masks+MRV slower; v3 81-bit bitset correct but slow; v4 mask-scan p1 320 / p2 942 ms; **v5 p1 median 211 ms (min 163) / p2 median 538 ms (min 315)** on this throttled VM. v5 adopted.

## Correctness (Quad QC §21)
- CHECK: PASS on all 4 kit examples (ex1-brief, ex2-brief, p1-64-mixed, p2-40-search) — outputs byte-identical to references.
- RECHECK: interleaved 7-rep bench reran v1/v4/v5 under identical load; v5 fastest on both batches.
- CROSSCHECK: search-heavy batch p2 (40 search grids) solves correctly within cap on this VM (min 315 ms vs 2000 ms practice cap; hidden cap 750 ms incl. startup on grader hardware).
- FINAL CHECK: repo pushed clean at HEAD; bundle + kit check recorded in submit record; usage rows attached by coordinator at submit. Entry fee pending account-owner scope (pay_entry_fee).
- Honest limit: the kit's reference solver runs ~20–25 ms solving per large batch on a fast machine; v5 is the best of five measured versions here but rank-1 against a reference-class solver is not proven.
- Startup cost matters at a 750 ms cap: v5 keeps imports minimal and parses input in one pass so interpreter startup plus solving stays inside the cap on grader-class hardware.

## Models
Builders sonnet-5.5 and fable-5.2 (front-tier, $10 tier), five versions built and benchmarked; v5 (fable-5.2 lineage) adopted. Coordinator: Muse Spark.
