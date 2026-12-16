# Unfrozen extension: capacity-aware batch diagnosis

The full main paper and supplement are read, including all12figures and Algorithm1. No simulation outcomes have been inspected or study protocol frozen. A focused paper-title/code search did not identify an author implementation; absence is not established. Any implementation must be called an independent reimplementation of a specified source abstraction, not the exact original code or a reproduction of all figures.

## Research question

When test slots are finite, do policies that save OR-tests also finish sooner? The paper already distinguishes adaptive, two-stage and parallel nonadaptive methods. We do not claim to discover the latency/test-count distinction. The proposed contribution is a fully reproducible finite-capacity accounting study and useful review application, including strong simple controls and a calibration-only policy choice.

Use the paper’s disjoint community activation/within-community Bernoulli model as a source-derived synthetic workload. Translate the OR-test abstraction to batch fault diagnosis of grouped software components. This is a mathematical transfer: no real component failures, patient observations, diagnostic accuracy or measured production latency are claimed. Primary tests are noiseless OR, all durations are a declared unit, and physical dilution/network overhead is absent. No clinical recommendation.

## Candidate matched arms to settle before freezing

1. Individual testing, parallel up to capacity: a strong zero-error latency baseline.
2. Family-wise pooled screen then individual tests in positive families: simple practical control.
3. Source Algorithm1 with R=M and a precisely specified binary-splitting implementation.
4. Source Algorithm1 with R=1, using a seeded representative per family.
5. A community-agnostic binary-splitting control using the same engine.
6. If the chosen binary-splitting engine is sequential, include a parallel positive-tree control so a sequential baseline is not the only alternative. Document its additional tests and inference rules.

The paper’s AdaptiveTest is an abstraction, so an independently chosen engine must be fully specified. Do not silently optimize away tests or change stage barriers and still call it the same execution. All algorithms must recover all member states on every noiseless case; any error invalidates the relevant completion comparison and remains recorded.

## Extension and controls

Specify a discrete-event executor: a test is submitted only after its prerequisite observations, at mostCtests execute per unit round, and policies can access only completed observations. Distinguish the policy’s decisions from the simulator’s hidden truth. A post-hoc test-count division byC is not sufficient to measure dependency latency. Include exact event logs for replay, capacity/precedence checks and a separate oracle for final decoding.

A potential deployable selector chooses one fixed policy per capacity using a separate predeclared calibration cohort, then freezes those choices before evaluation. Compare it against the source-inspired policy and all strong fixed controls on held-out draws, including distribution-shift strata. It must not choose a policy from the current case’s hidden truth or completed counterfactual evaluation outcomes. Any advantage can disappear against the family-wise or individual baseline; report it honestly.

Before freezing, settle cohort sizes, seeds, parameters, capacity grid, engine details, scheduling tie order, train/evaluation split and the primary endpoint. A possible primary endpoint is paired held-out completion-round difference atC=8; all other capacities and test counts are secondary. Use paired uncertainty across independently generated workload draws with the exact resampling unit documented. No favorable regime/seed selection or reduced workload after outcomes.

## Useful application

A batch-diagnosis planning desk can replay saved test waves and decode states, compare work versus completion rounds, and let the reader inspect capacity bottlenecks and the selected policy. Show synthetic scope, calibration/evaluation separation and all controls. Export a source-bound plan/memo. A new browser simulation must be separately labelled and verified; it cannot invent measured accuracy or real elapsed seconds.

## Required gates

Hand-derived all-clear/all-positive/one-positive fixtures; source Algorithm1stage checks; the same shared truth per arm; exact independent decoding and test-result checks; no capacity/precedence violation; calibration-only selection; bounded resource smoke on authored data; prospective implementation/input freeze; first full outputs preserved; separate aggregate validation; polished native UI and real exports; exact-head CI/Pages and all artifact/hosted file hashes. No outreach or Gmail.
