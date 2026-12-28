# Data and code for "Inverse identification of fuel allocation rule families from published cogeneration statistics"

Jin Yoo, Jeongyun Kim, Doo-Hee Lee, Ku Kang

## Reproduce the results
1. Install Python 3.10 or later, then `pip install -r requirements.txt`.
2. Run `python run_all.py` in this folder (about five minutes).
3. The last line reads "all ... values reproduced" when every value agrees with `expected/`. The report is saved in `run_report.txt` and the figures in `figure/`.

## Contents
| Path | Content |
|---|---|
| `PROTOCOL_v1.md` | Decision rule and data choices, dated, with a log of deviations. It was not deposited in a public registry. |
| `code/12_validate_inverse.py` | Fits the three families (function `fit`) |
| `code/13_validate_extra.py` | Plant data and their totals |
| `code/16_confirm.py` | Confirmation panels and verdicts |
| `code/18_simulate.py` | Simulations, fixed random seed |
| `code/15_gulf_feasibility.py` | Abu Dhabi and Dubai |
| `code/21`, `29`, `35`, `36` | Effect of the rule on the factor, and mixing of factors |
| `code/30_sensitivity.py` | Sensitivity of the verdicts |
| `code/46_aggregation.py` | Summation of plants, with and without a cap on shares |
| `code/53_family_c_shift.py` | Exact shift of a family C share on totals (SI S1.4), checked on state and national totals |
| `code/51_revision_mixing_fig.py` | Figure 2: Danish revision and combined factors |
| `code/50_leave_one_out_windows.py` | Verdicts without single observations and for runs of several lengths |
| `code/49_dependent_errors.py` | Simulation with dependent errors and rounding |
| `code/48_danish_revision.py` | Same years in two Danish editions, input in `data/danish_editions.csv` |
| `code/47_simulate_nocap.py` | Main simulation without the cap |
| `code/44_constant_share.py` | Check for a fixed share of fuel, added after the confirmation |
| `code/17`, `19`, `21`, `22`, `27` | Figures |
| `code/42_independent_check.js` | Recomputation of the constants and verdicts in a second language (Node.js, optional) |
| `code/11_validate_load.py` | Shows how `data/valid_panels.csv` was made. Not run by `run_all.py`, because it needs the Danish file (see below). |
| `data/` | Inputs |
| `expected/` | Results used in the paper |
| `logs/` | Output of the original runs, including the first run with a parser error |

## Sources and conditions of reuse
| Data | Issuer | What is included |
|---|---|---|
| `data/valid/DUKES_7.*.xlsx` | Department for Energy Security and Net Zero, UK | Original files. Contains public sector information licensed under the Open Government Licence v3.0. |
| `data/valid/egrid2023.xlsx` | U.S. Environmental Protection Agency, eGRID2023 | Original file, U.S. government work |
| `data/valid/new/epa2008.txt` | U.S. Energy Information Administration, Electric Power Annual 2008 | Text extracted from the PDF, U.S. government work |
| `data/recorded/sweden_2014_2020.csv` | Swedish Energy Agency and Statistics Sweden, EN0105 | Values used only |
| `data/valid_panels.csv`, panel DK coal | Danish Energy Agency | Yearly sums calculated by us. Original: https://ens.dk/media/8798/download |
| `data/danish_editions.csv` | Danish Energy Agency | Values used only, from two editions |
| `data/valid/new/de24.txt` | AG Energiebilanzen, Auswertungstabellen 1990 to 2024 (June 2025) | Rows used only |
| `data/recorded/abu_dhabi_2021_2025.csv` | Emirates Water and Electricity Company | Values used only |
| `data/recorded/dubai_2019_2024.csv`, `data/gulf/dewa2024_water.txt` | Dubai Electricity and Water Authority | Values used only |

The values and files in `data/` remain subject to the conditions of their issuers, and our licenses below do not change those conditions. Page and table numbers are given in Section S4 of the Supplementary Material of the article.

## License
| Part | License |
|---|---|
| Code: `code/`, `run_all.py` | MIT, see `LICENSE` |
| Our documents and results: `README.md`, `PROTOCOL_v1.md`, `expected/`, `logs/` | Creative Commons Attribution 4.0 International (CC BY 4.0), see `LICENSE-CC-BY-4.0.txt` |
| Our own selection, arrangement and sums in `data/valid_panels.csv`, `data/danish_editions.csv` and `data/recorded/` | CC BY 4.0. The issuers' values in them are not covered. |
| Issuers' files and values in `data/` | Conditions of the issuers, see the table above |

## Use of artificial intelligence
The code was written and run by an AI assistant (Claude, Anthropic) under the direction of the authors. See Section 2.5 of the article.
