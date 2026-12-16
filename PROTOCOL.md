# Batch Wave — prospective finite-capacity diagnosis study

Freeze before running policies on the prepared calibration or evaluation workloads. Full paper and supplement reading, figures, Algorithm 1 and authored eight-component checks precede this study. No workload outcomes have been inspected.

## Source and contribution boundary

Nikolopoulos, Srinivasavaradhan, Guo, Fragouli and Diggavi, *Group testing for connected communities*, AISTATS 2021. Implement the source’s Algorithm 1 abstraction with an explicitly chosen sequential binary-splitting engine, and compare it with controls. No author code was identified in a focused search; this is an independent implementation, not an exact reproduction of the original figures or all source decoders. No LBP, noisy-test or overlapping-community improvement is claimed.

The paper already distinguishes adaptive, staged and parallel testing and proposes several optimizations. The extension is a concrete, reproducible finite-capacity scheduling audit and a calibration-only portfolio selector. The selector is not claimed as a new group-testing algorithm. An abstract OR test is mapped to grouped software-component fault diagnosis; all workloads are synthetic, with noiseless tests of equal unit duration. No clinical advice, patients, observed production faults or measured real-world seconds are involved.

## Fixed inputs

All cases have 1,000 components, partitioned into either 200 groups of 5 or 20 groups of 50. Groups activate independently with probability q; within an active group each component is positive independently with probability p. Inactive groups are all clear. A representative is uniformly selected per group using a separate deterministic random stream.

Prepare inputs once with `prepare_inputs.py`, using SHA-256-derived per-case seeds under the master label `batch-wave-20261216`. Save all truths, community parameters and representatives before algorithm outcomes. Algorithms never receive q, p or hidden truth; they receive community membership, representatives and completed test observations.

Calibration: q in {0.05, 0.2}, p in {0.2, 0.8}, both group structures, 40 independent draws per cell: 320 cases. Evaluation: q in {0.03, 0.1}, p in {0.4, 0.6, 0.8}, both group structures, 40 independent draws per cell: 480 cases. No seed, cell or workload reduction after outcomes. The evaluation mixture differs from calibration; results are conditional on these declared mixtures.

## Six fixed policies

- Individual: one singleton test per component, submitted as a parallel batch.
- Family screen: test each complete group in a first batch; singleton-test every member of positive groups in a second batch. Negative groups are decoded clear.
- Global BSA: sequential binary splitting across all singleton atoms. Test an unknown pool; if positive, test the left half. A negative left half makes the right half known-positive. Otherwise recursively finish the left, then test/decode the unknown right. A known-positive singleton is inferred without another test. No prior positive count is provided.
- Global tree: breadth-first positive-tree splitting. Test the root, then submit both children of each positive non-singleton in the next level batch. Negative pools decode clear. This parallel control deliberately spends more tests to expose independent work.
- Community R=1: source Algorithm 1 with one seeded representative per family and the stated BSA engine for stage 1. Individually test every member of representative-positive families in one batch, including already-tested representatives. Then run the same BSA engine on all remaining members.
- Community R=M: the same source abstraction with the whole family as each mixed sample. Retain the literal final BSA call on remaining members even when their negative status is inferable from stage 1. This specified implementation detail is visible; do not present it as optimized source code.

## Scheduling and selection

A policy yields a batch only after consuming all results of its previous batch. Execute at most C tests per unit round for C in {1, 4, 8, 32}; a large submitted batch is split into consecutive chunks. A policy-level barrier waits for its complete submitted batch, so this is a fixed barrier scheduler, not an optimal work-conserving DAG scheduler. Empty batches consume no time. Preserve every pool, returned outcome, batch order and decoded state. Round cost is the sum of ceil(batch_size/C), not ceil(total_tests/C). Policies’ traces do not change with C under this barrier contract.

Choose one fixed policy per capacity using only the 320 calibration cases: lowest mean completion rounds, then lowest mean tests, then the arm order in `policies.ARMS`. Persist selected policies and a hash of calibration evidence before evaluating any held-out policy trace. Do not choose per-case using hidden truth, actual future outcomes or evaluation averages. Keep all six fixed controls and the selected policy visible, even if a simple control dominates.

## Endpoints and verification

Primary: paired mean held-out completion-round difference, selected policy minus Community R=M, at C=8 across all 480 cases. Lower is better. Report a two-sided percentile 95% interval from 10,000 paired, stratified bootstrap resamples, drawing 40 cases with replacement within each of the 12 evaluation strata, seed 812716. This is simulation uncertainty conditional on the fixed mixture, not population or operational inference.

Report all fixed-arm means, test counts, capacities, group structures and strata. Explicitly report selected-minus-family-screen and selected-minus-individual means as strong-control comparisons; no general gain claim if these controls erase the advantage. Every arm must decode every member correctly. A mismatch, missing case or failed execution invalidates the full primary claim; no survivor average or favorable regime replacement.

Before execution, exhaust all 256 eight-component truth vectors under all six policies, check hand-counted boundaries and capacity monotonicity, then run an authored 1,000-component resource smoke. Freeze protocol, implementation, inputs and checks in Git. Run once to a new output directory, preserving first failures. Independently recompute every saved OR result, decoding, batch round count, calibration choice and primary aggregation without calling policy code. Preserve complete traces and selection ordering. No clinical use, Gmail or outreach.
