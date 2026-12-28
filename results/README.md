# Aggregate results

These tables and the figure come from the local Generations Wave 1 public-use analysis. The CSV files preserve the supplied aggregate values at their original precision. Displayed values in the project README are rounded. Reproduction instructions are in the [project README](../README.md). Model definitions are in [methods](../METHODS.md).

| File | What it shows |
| --- | --- |
| [`sample_flow.csv`](sample_flow.csv) | Unweighted respondent counts at each analysis stage. The risk-only row is a subset of the applicable paired responses. The intermediate row excluding self-reported HIV-positive status can still include people with missing testing answers. |
| [`paired_response_patterns.csv`](paired_response_patterns.csv) | Joint responses for 1,426 respondents with applicable answers. The HIV category for testing only if at risk is displayed separately. |
| [`primary_sample_patterns.csv`](primary_sample_patterns.csv) | The four joint patterns for the 1,017 primary model respondents. `1` indicates testing at least about annually. |
| [`models.csv`](models.csv) | The primary estimate, component estimates, discordance estimates, and all 11 sensitivity checks. |
| [`adjusted_gap_curve.webp`](adjusted_gap_curve.webp) and [`adjusted_gap_curve.csv`](adjusted_gap_curve.csv) | The fitted gap across the observed threat scores and the pointwise intervals used for the figure. |
| [`interaction_tests.csv`](interaction_tests.csv) | Model sample sizes and joint Wald tests for race and ethnicity, gender, and disclosure to healthcare providers. `p_holm` adjusts for the three tests. |
| [`interaction_slopes.csv`](interaction_slopes.csv) | Threat slopes and nominal confidence intervals for the supported groups. `model_n` is the total for the interaction model, rather than a count for a single group. |

`n` represents unweighted counts. `weighted_percent` uses the Wave 1 full-sample weights and the denominator for the corresponding table. `estimate_pp`, `ci_low_pp`, `ci_high_pp`, and `standard_error_pp` are already in percentage points. In the model tables, estimates are per one-point higher threat score. In the curve table, estimates are fitted gaps at the specified score. `effective_n` is a diagnostic for weight variability. `max_leverage` is a model diagnostic for how unusual the most influential predictor configuration is.

## Sensitivity analyses

All rows below model the signed HIV-minus-other-STI gap. Estimates are in percentage points per one-point higher threat score. The primary adjusted row is included for comparison.

| Analysis | n | Estimate | 95% CI |
| --- | ---: | ---: | ---: |
| Primary adjusted | 1,017 | −0.71 | −2.65 to +1.23 |
| Crude weighted model on the same respondents | 1,017 | −0.19 | −1.95 to +1.57 |
| Six-month testing cutoff | 1,017 | +0.79 | −0.93 to +2.52 |
| Risk-only HIV answers coded below annual | 1,411 | −0.98 | −2.88 to +0.93 |
| Risk-only HIV answers coded at least annual | 1,411 | −1.58 | −4.29 to +1.13 |
| Excluding additional reports of an HIV diagnosis | 1,007 | −0.63 | −2.57 to +1.32 |
| Equal weights on the primary sample | 1,017 | −1.26 | −2.96 to +0.44 |
| Original enrollment only with its corresponding weight | 872 | −0.66 | −2.98 to +1.67 |
| Released nonimputed threat scale | 1,017 | −0.71 | −2.65 to +1.23 |
| Negative judgment item alone | 1,017 | −0.44 | −2.08 to +1.20 |
| Perceived-risk subset, same base model | 951 | −0.78 | −2.84 to +1.27 |
| Perceived-risk subset, adding perceived risk | 951 | −0.81 | −2.80 to +1.19 |

Comparing the last two rows isolates the model change on the same respondents. Comparing either of them directly with the primary row mixes that change with the reduction to 951 people who provided a classifiable perceived-risk response.

## Interaction support

The code requires at least 40 respondents, at least five testing discordances in each direction, and at least three observed threat scores per candidate group. These are modeling rules. The archive reports which groups entered each model and omits the underlying small cell counts.

| Moderator | Groups estimated | Candidates with insufficient model support |
| --- | --- | --- |
| Race and ethnicity | White, Black or African American, and multiracial | Hispanic or Latino |
| Gender | Women and men | Nonbinary or genderqueer |
| Disclosure to healthcare providers | All or most, and some or none | All candidate groups were supported |

The race comparison is limited to these three supported groups. Smaller baseline race categories pooled for adjustment in the primary model are outside the set of candidate race interaction groups.

## Software versions

The local run reported Python **3.12.10**, NumPy **2.5.5**, pandas **3.1.2**, SciPy **1.18.1**, Matplotlib **3.11.2**, and pyreadstat **1.3.9**. Run the synthetic check after installing dependencies in your own environment.
