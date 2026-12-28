# Healthcare stereotype threat and sexual health testing

Does greater concern about being stereotyped in healthcare go along with a different balance of HIV and other sexually transmitted infection (STI) testing? This undergraduate project uses the Generations Study to compare two testing answers from each respondent. It uses an approximately annual threshold so the two answers can be compared on the same scale.

## What the analysis measures

The survey asks about HIV testing and other-STI testing separately. A respondent who reports roughly annual HIV testing and other-STI testing every two to three years gets a gap of `+1`. The reverse pattern gets `−1`. When both answers fall on the same side of the threshold, the gap is `0`.

The main model asks how the average gap differs with a one-point higher score on the four-item healthcare stereotype threat scale. It uses the Wave 1 survey weights and adjusts for age cohort, race and ethnicity, and gender. It also estimates HIV and other-STI testing separately to show how each contributes to the gap. [Methods and interpretation](METHODS.md)

## Findings

Among 1,017 respondents in the primary model, a one-point higher stereotype threat score was associated with a 0.71 percentage point lower HIV-minus-other-STI testing gap after adjustment for age cohort, race and ethnicity, and gender (95% CI −2.65 to +1.23 percentage points). The interval spanned zero and included associations in either direction.

Respondents with higher threat scores were estimated to be more likely to report reaching the annual threshold for both types of testing. The estimated difference per threat point was slightly larger for other STIs (+3.26 percentage points) than for HIV (+2.55 percentage points). Both component confidence intervals spanned zero.

## Data and scope

The program uses dataset `0001`, **Generations Wave 1 Public-Use Data**, from ICPSR study 37166. The baseline release contains 1,518 respondents across three age cohorts. The program reports how many had the answers and weights needed for each analysis. The survey records participants’ usual testing frequency. The annual cutoff serves as a comparison point and does not assess whether any individual was due for testing.

Meyer, Ilan H. *Generations: A Study of the Life and Health of LGB People in a Changing Society, United States, 2016-2019*. Inter-university Consortium for Political and Social Research [distributor], 2023-01-05. [doi:10.3886/ICPSR37166.v2](https://doi.org/10.3886/ICPSR37166.v2)

Obtain the SPSS file directly from ICPSR under the applicable terms. The repository contains code and documentation. Keep the survey file and the generated results on your computer. [ICPSR terms of use](https://www.icpsr.umich.edu/sites/icpsr/about/policies/terms-of-use)

## Reproduce locally

From the repository folder in Terminal, use Python 3.12 to create an environment and install the packages:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Check that the code runs using invented responses. The check uses no survey file.

```bash
python analyze_generations.py --self-test --out synthetic_check
```

To reproduce the real analysis, store your authorized `.sav` file in `data_private` as `generations_wave1.sav`, or pass its own quoted path. Inspect the variable labels and run the analysis:

```bash
python inspect_metadata.py --sav "data_private/generations_wave1.sav"
python analyze_generations.py --sav "data_private/generations_wave1.sav" --out results_private
```

Start with `sample_flow.csv` in `results_private`. In `models.csv`, find `primary_adjusted` with outcome `gap`. `estimate_pp`, `ci_low_pp`, and `ci_high_pp` are already in percentage points per one-point higher threat score. `run_summary.json` records the software versions used for that run.

## What the design can tell us

The analysis can estimate associations among respondents from the sampled cohorts who supplied classifiable answers. Threat and testing were reported in the same survey wave, so their temporal order is unclear. The intervals use HC3 robust standard errors with a t reference as an approximation for the weighted model.

AI assistance was used to develop and document the analysis workflow. The project author ran the analysis locally using the Wave 1 public-use file.
