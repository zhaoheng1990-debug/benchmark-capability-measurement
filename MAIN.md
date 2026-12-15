# What readers can verify

## Computed from archived first choices

Use the commands in README.md. P is ordinary, I inventory and C choices. Each pair compares seeds within a model size, step and world. The same worlds recur. A joint pass requires all eight I and C answers to be correct.

| Manuscript location | Entry point and result | How to check |
|---|---|---|
| Fig. 2 | independent_check.py, worlds 64, 15, 66 | Compare P, I and C marks at 410M_t16000. In lookup.csv position 0 of world 66 has gold 18536 and both ordinary first choices 9729. |
| Fig. 3, S1–S2 | independent_check.py and rank_tables.py | Of 512 pairs, score, mark and token matches number 178, 141 and 124. Joint splits number 71, 60 and 57. The 57 span 48 worlds. Among 112 perfect pairs 54 split. The other 3 splits occur in 12 imperfect matches. |
| Fig. 4, S3 and S8 | rank_tables.py | Compare P items with joint passes across eight states. Six of 28 orders reverse. At 410M_t16000 the joint lead of 34 comprises 23 from matching and 11 from differing P tokens. |
| Fig. 5, S4–S5 | reproduce.py, S4.csv, S4c.csv, S5.csv and forecast.csv | At 70M_t143000, leave-one-world-out, S to SK increases passes from 55 to 63. Of 63 strict switches, 14 gain, 6 lose, 10 both pass and 33 both fail. The changes are +10 in 91 unequal-score worlds and −2 in 37 ties. S4.csv contains all 64 comparisons. |
| Higher P score | main_check.py | Select the higher score and use seed history on ties. Leave out the entire current world. Successes rise from 219 to 234 across 512 pairs, with 27 gains and 12 losses. The late 70M group has 66 successes. |
| Additional prompts, S7 and S9 | independent_check.py and reproduce.py, upper.csv and primary.csv | Across 112 perfect pairs in 82 worlds, full adjacent probes yield 91 to 98 and 89 to 95. The eight rescues coincide. Filter upper.csv on loo, CI, 410M_t16000 and worlds 77 and 64 for a gain and loss. Single-position adjacent versus direct successes are 94.5 vs 94.5 and 93.75 vs 95. |
| Extending P | main_check.py and scope.csv | With the anchor fixed, add worlds without replacement within group. Sum expected_split_anchors at 2 and 4 worlds to obtain 19.34 and 2.73 expected remaining splits. |
| Minimum margin and pool flags | main_check.py | Larger minimum P margin yields 82 successes for each four-item target. The supplied outside flags sum to 760, 260 and 290. The margins and flags cannot be regenerated from first choices alone. |

## Recounted from supplied scores or links

directory_check.py sums eight cells of 64 trials for S6. The 309 full paths out of 512 follow a **supplied wrong start**. The two self-start cases are a separate annotation. native_links.csv lists all self-start rows classified as strict wrong paths in the source review. Join row to directory.csv. Equal link_group values denote the same synthetic employee within one task and world. Version distinguishes the original and room-swapped assignments. The group label has no meaning outside this file. main_check.py checks the supplied grouping and identical cue settings. Neither wrong_path nor self_correct can identify this subset by itself.

## Source records required

The repository cannot verify employee identity from raw keys, recover the response text, repeat the first-line filter or regrade the two self-start responses. It also lacks model files, prompt tokenization and full vocabulary scores. The 19/30/30 prompt lengths and the underlying values of the margin and pool fields require separate source records. Ring composition, solver, donor, training-history and proof-reuse examples have no public replay here. Archive checks do not validate the original data collection or constitute independent replication.
