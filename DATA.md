# Lookup data and analysis guide

The lookup part of *The Limits of Benchmark-Based Capability Measurement* starts with archived model answers. This file describes that part of the repository. The directory task uses separate data and code.

## Unit of observation

Each world is a synthetic setting with four queries. Two states differing in training seed answer those queries under three prompts. Pair the seeds within a fixed model size, training step and world. The same 128 worlds appear at each size and step.

The two input CSVs have a header. Read them without reordering the query positions. UTF-8 with optional BOM works for all CSVs in the lookup analysis. Numerical token IDs are categorical values. The score measures exact agreement with the target token. No decoding or tokenizer installation is required.

### input/lookup.csv

This reduced export has 12,288 rows. The key consists of the first five columns. There are four groups, 128 worlds per group, four positions per world, two seeds and three prompts. The export omits full prompts, model files and complete logit vectors.

| Field | Meaning |
|---|---|
| group | Size in millions of parameters and training step. For example, 410M_t16000 denotes 410 million parameters at step 16,000. The other size is 70M and the other step is 143,000. |
| world | Integer from 0 to 127. A world holds the same four targets across prompts, seeds and groups. |
| position | Query index from 0 to 3. Position 0 is the first query in the text. |
| seed | State label 1 or 2 within each group. These labels index paired records. |
| prompt | P is ordinary, I is inventory (“Table values”) and C is choices (“Choices”). The final two prompts list values. |
| gold | Target token ID for a world and position. Repeated IDs can occur within a world. |
| first | First-choice token ID over the full vocabulary. |
| outside | Archived indicator for a choice outside the candidate pool. All 1,310 such responses remain in the analysis. |
| plain_margin | For P only, the correct-token logit minus the highest incorrect-token logit. Blank by design for I and C. |

Each ordered four-bit mark vector gives the correctness of the four answers. A prompt passes if all four are correct. Joint pass requires both I and C to pass. Ordinary matching starts from 512 pairs. Of these, 178 have equal P scores, 141 have equal P marks and 124 have identical P tokens. The respective joint-pass disagreement counts are 71, 60 and 57. The subset of 112 pairs in which both states pass P spans 82 distinct worlds. These conditional counts do not estimate frequencies on unseen tasks.

### input/folds.csv

Each world occurs once with an eight-fold assignment from 0 to 7. Each fold contains 16 worlds. Leave-one-world-out uses the other 127 worlds of the same group. Eight-fold evaluation uses the other 112 worlds of the same group. All positions of the held-out world stay together. The two schemes reuse observations. The subset of 112 perfect pairs has a different definition from the 112 training worlds per fold.

## From inputs to tables

| Result | Calculation and output |
|---|---|
| Nested matches and worlds 64, 15 and 66 | independent_check.py uses only lookup.csv. Reproduce the records with base_512.csv and perfect_112.csv from reproduce.py. |
| S1, S2, S3, S8 | rank_tables.py computes below-perfect examples, menu disagreements, state totals and agreement-stratified outcomes. It prints the rows in paper order before comparing them with reported.json. It also checks six rank reversals in 28 state comparisons. |
| S4 | forecast.csv contains probabilities, choices and outcomes. S4.csv includes all rules. S4c.csv breaks down the 70M step-143,000 comparison by score agreement. |
| S5 | S5.csv partitions strict switches between the seed-history rules into gain, loss, both successful or neither successful. Separate adjustment columns bound changes at unresolved ties. |
| S7 | S7.csv applies nested restrictions separately for each direction. Starting from perfect P pairs, require agreement on the additional prompt's pass status, then identical first choices, then two passes on that prompt. The numerator counts target disagreements among the remaining pairs. |
| S9 | S9.csv summarises one-position probes, the repeated-target exclusion and four-position comparisons. independent_check.py recomputes all six rows and checks the identity of the eight rescues shared across directions. |
| Additional queries | scope.csv gives the probability that an ordinary token match survives after adding a uniformly chosen subset of other worlds without replacement. It also reports the expected number of surviving split anchors. |

Run reproduce.py without optimization. Each invocation writes a new run_* directory. The inputs and the 22 reference outputs of this script have SHA-256 digests in expected.sha256. Entries without an input/ prefix refer to generated files in that run directory. The same files are supplied in precomputed/ for inspection. The script reads the digests only after calculation and never reads precomputed/. The tests additionally compare the reference files and the newly generated files byte for byte. The diagnostic run.log is excluded. Keep original line endings and encoding to preserve the digests. The human-readable tables.md summarises S4, S7 and S9.

## Decision rules

In S4, H pools seeds and S keeps separate histories. K conditions the corresponding history on the current ordinary score. Each estimate adds one success and one failure, reverting to the corresponding unconditioned history if the score cell is empty. Loss averages squared probability error over both seed outcomes. Ties carry choice 0. Where outcomes differ, passes_min and passes_max give the range over tie resolutions. A blank passes_decided denotes no resolved choices. The perfect subset reuses fitted predictions.

In the probe comparisons, IC uses inventory to select for choices and CI reverses the direction. H here chooses the seed with more target successes in the training worlds. A chooses the sole successful seed on the adjacent probe if one exists and falls back to history otherwise. D applies the same rule to a direct target probe. Unresolved histories use the same fallback across rules when computing a paired difference. Compare A-D directly rather than subtracting unrelated extremes.

- primary.csv probes one position and scores success on all three remaining positions.
- remove_gold.csv additionally excludes remaining positions with the same target token as the probe. The training worlds apply the rule using their own targets.
- inclusive.csv keeps the sampled position in the outcome. two.csv and three.csv probe sets of two or three positions and evaluate the complement.
- upper.csv uses all four positions and evaluates all four. Direct measurement here observes the outcome itself.
- Pmin compares the lowest ordinary margins. Plearn uses training worlds where both seeds pass P and the same seed leads on minimum margin. Both rules fall back to history if necessary. Their per-position results are in primary.csv.

In probe rows, S lists sampled positions and target lists evaluated positions. Choices use 1, 2 or unresolved 0. The suffixes lo and hi denote tie bounds. Fractional success counts average sampled positions or subsets within each pair before summing across pairs. For example, 94.5 out of 112 corresponds to 84.375%. Equal means permit different decisions on individual pairs.

The files training.csv and eligibility.csv document exclusions and eligibility. pairs.csv holds within-pair averages, summary.csv aggregates them, world_influence.csv repeats selected contrasts with worlds removed, and negative_examples.csv collects adverse contrasts. That selected file cannot supply a denominator.

## Scope of verification

analysis_status.csv records when the analyses were selected. The cross-prompt rule followed outcome inspection. The single-question comparisons were fixed before a replay of a known archive. Holding out labels during fitting leaves this retrospective design unchanged.

The calculations verify consequences of the recorded answers. The two implementations share the same reduced export and known reference results. Neither reconstructs prompt strings, checks full-vocabulary argmax values against raw logits, reruns training, establishes persistent differences in success probabilities or tests new tasks. The original menu comparison matched 30 input tokens per question. The reduced export cannot independently verify these lengths, wall time, caching or scoring costs. No prospective validation of the six-dimensional framework follows from this replay.
