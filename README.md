# Batch Wave

Fewer tests do not necessarily finish sooner. This independent finite-capacity audit of community group testing compares six policies on 800 seeded synthetic cases, then exposes the 480 held-out cases in a saved-batch review desk.

At capacity 8, calibration chose the simple family screen. Its mean 22.529 rounds compares with 55.323 for the specified community R=M implementation, while using more tests: 174.875 versus 111.669. The paired difference is −32.794 rounds, 95% stratified interval −33.942 to −31.650. There is **no improvement over the family-screen control itself**. At capacity 1, R=M uses fewer rounds on average. These are synthetic unit-duration costs under fixed batch barriers, not observed production time.

- [Review desk](https://harsh 23 kashyap.github.io/batch-wave/)
- [Source paper](https://proceedings.mlr.press/v 130/nikolopoulos 21 a.html): Nikolopoulos, Srinivasavaradhan, Guo, Fragouli and Diggavi, AISTATS 2021.
- [Frozen protocol](PROTOCOL.md), [reading ledger](SOURCE_READING.md), [findings](FINDINGS.md), [source metadata correction](SOURCE_STATUS.md).
- [First complete outputs](first-results/), including every pool/outcome in compressed traces.

## Reproduce or verify

Python 3.12+standard library; no installation required.

```sh
python3 verify_traces.py first-results
```

The verifier refuses to replace the existing independent-validation receipt. To verify an existing release without replacing any receipt, use:

```sh
python3 validate_release.py
python3 -c "from pathlib import Path; from verify_traces import verify; print(verify(Path('first-results')))"
python3 -c "from pathlib import Path; from analyze import analyze; print(analyze(Path('first-results'))['primary'])"
```

For a fresh execution, preserve the original output directory and run to a new path:

```sh
python3 study.py fresh-results
python3 verify_traces.py fresh-results
python3 analyze.py fresh-results
```

The calibration choices are saved before held-out traces execute. The protocol, 800 inputs, implementation and checks were frozen in private commit 25e25c8 before execution; FREEZE.json binds their bytes. Public history is curated separately and does not pretend to contain that earlier private history. No run was discarded or tuned.

Before publication:

```sh
python3 validate_release.py
python3 scripts/build_site.py
python3 -m http.server 4713 --bind 127.0.0.1 --directory site
```

Open the local URL in a browser. The review desk verifies its saved evidence hash, offers all six controls, recalculates batch-round costs for four capacities, and exports notes with limitations. It does not run diagnostics on your code. Page editing is a local presentation preview; it never updates scientific evidence or GitHub. Reload restores the published presentation.

## Limits

The source already discusses adaptive/staged/parallel testing. This is an independent Algorithm 1 abstraction, not original figures, a new group-testing algorithm or an optimized author implementation. The R=M arm retains a literal final BSA call even when some negatives are inferable. Noiseless equal-duration OR tests, disjoint groups and fixed barriers are assumptions. Optimized community decoders and work-conserving schedulers remain unrun next controls. See FINDINGS.md for full boundaries.

No paper PDFs, source figures, contact history, credentials or private planning are bundled. This project implies no affiliation or endorsement.
