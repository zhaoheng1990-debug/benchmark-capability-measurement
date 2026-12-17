# The Limits of Benchmark-Based Capability Measurement

## v0.9.4 independent replication package

[Download BCI_v0.9.4_Replication.zip](https://github.com/zhaoheng1990-debug/benchmark-capability-measurement/releases/download/v0.9.4/BCI_v0.9.4_Replication.zip) · [Release notes](https://github.com/zhaoheng1990-debug/benchmark-capability-measurement/releases/tag/v0.9.4)

Choose the named attachment under **Assets**. GitHub's automatic source archives contain the repository snapshot. Extract the attachment and run the following command in the directory containing REPLICATION.md with Python 3.11 or later and assertions enabled.

~~~sh
python run.py
~~~

The offline replay uses the Python standard library. It checks the archived records, inspection budgets, matched deletions and packing certificates. Figure generation and historical Coq checks are optional and documented in REPLICATION.md. This retrospective analysis reuses archived observations. It does not train or query models.

**SHA-256** `305deb0e6c85a2471104b504e8be83179716415dfff7ac46fedd4abe46d04fb8`

The package supplements the [frozen v0.8.1 materials](https://github.com/zhaoheng1990-debug/benchmark-capability-measurement/tree/8dade16d6a9133fd4813596b369734122f0ecf34). Existing terms remain unchanged.

## Repository files for v0.8.1

**Heng Zhao · Reproduction materials for manuscript v0.8.1**

Can identical benchmark records support different outcomes under another test condition? Of 124 paired states with the same four ordinary first choices, 57 differed on the joint menu test. These pairs span 48 worlds. The repository lets you find the pairs and check whether extra information changed which state was chosen.

## Run v0.8.1 offline

Download ZIP, extract it, and open a terminal in the folder containing this file. Use CPython 3.11 or 3.12 with the standard library. No package installation, GPU, API keys or original project directories are required. Substitute python3 or py -3.12 for python where appropriate.

~~~sh
python -I independent_check.py
python -I rank_tables.py
python -I directory_check.py
python -I reproduce.py
python -I main_check.py
python -I -B -m unittest discover -s tests -v
~~~

Each of the first five commands prints PASS on success. The test suite should end with OK. A mismatch raises an error and returns a nonzero exit code. Run from an extracted writable directory. The full replay creates a fresh run_* directory. Open its tables.md and CSV files. The other four scripts print results to the terminal. To inspect unmodified inputs, start with [the data dictionary](DATA.md).

## Main text and verification levels

[Main-text guide](MAIN.md) lists inputs, checks and limits. Run main_check.py to verify additional selection rules, record extension, and the supplied links between two self-start trials. The full-path column in directory.csv concerns a different condition.

## Result map

| Paper result | Command or file | What to inspect |
|---|---|---|
| Worlds 64, 15 and 66, nested matches | independent_check.py | 178 score matches, 141 mark matches, 124 token matches and 112 perfect pairs. Joint outcomes split in 71, 60, 57 and 54 pairs respectively. |
| S1–S3, S8 and the ranking reversal | rank_tables.py | Computes cells from lookup.csv before comparing them to reported.json, transcribed from the manuscript. Six of 28 orders reverse. |
| S4 and S5 | reproduce.py | S4.csv, S4c.csv, S5.csv and forecast.csv. Inspect held-out forecasts separately from selections. |
| S6 | directory_check.py | Recounts eight groups of 64 scored trials. |
| S7 and S9 | reproduce.py and independent_check.py | Eligibility filters, single-question probes and four-question comparisons. The second implementation reads only lookup.csv. |
| Ordinary record extension and probe sensitivities | reproduce.py | scope.csv and summary.csv. The same worlds recur across comparisons. |

For example, the primary one-question comparisons give adjacent versus direct expected successes of 94.5 versus 94.5 for choices and 93.75 versus 95 for inventory, each out of 112. Fractional counts average over probe positions. Equal means do not establish equivalence. Only the input-token budget is matched.

## Evidence and limits

The scripts recompute statistics from frozen responses and trial indicators. [Analysis timing](analysis_status.csv) distinguishes exploratory comparisons from rules fixed before an archive replay. The directory analysis is retrospective. World holdouts do not make a design prospective. The separate implementations were prepared for this repository. External researchers have yet to certify these results.

[Directory data](directory.csv) contain a row index, anonymous system G or L, binary flags for report and check cues, and four archived binary indicators per trial. The first three record correct answers following self-start, a true department and a false department respectively. The fourth marks a complete wrong path under the false department. Neither a correct answer nor a complete wrong path is required on every trial. The index identifies rows only. No independence between repeated tasks is assumed.

The archive does not regenerate prompts, train models, rerun inference, regrade raw directory text or rebuild the prefix-parser analysis. It does not reproduce every illustrative study discussed in the paper. Agreement with checked-in values tests the analysis given these inputs. It cannot validate the original data collection. See [citation metadata](CITATION.cff) and [rights information](RIGHTS.md).

## Citation and licenses

Cite Heng Zhao, *The Limits of Benchmark-Based Capability Measurement*, and the revision used. See [CITATION.cff](CITATION.cff). Code and accompanying documentation use [MIT](LICENSES/MIT.txt). Original data and tables use [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See [scope and attribution](RIGHTS.md).
