# Analysis methods

## Survey and analytic sample

The Generations Study recruited U.S. sexual minority adults through Gallup telephone screening. Original enrollment took place in 2016–2017. An extension in 2017–2018 increased enrollment of Black and Latino participants. The Wave 1 release contains 1,331 original and 187 extension respondents. The three target age cohorts were 18–25, 34–41, and 52–59. The [Generations technical notes, version 21](https://static1.squarespace.com/static/54f4cc0be4b0014ec19fcbab/t/60b13636b9da204095dab1ae/1622226489278/Generations%2BQuantitative%2BSurvey%2BMethods%2Bv21_copy.pdf) describe eligibility, weighting, and measurement.

The analysis checks the release size, enrollment counts, required columns, allowed codes, and identifier uniqueness. The primary model requires a positive, finite full-sample weight, a classifiable response to each testing question, four valid threat items, and all demographic adjustment variables. Sample exclusions can introduce selection if people with incomplete responses differ systematically from those included.

## Exposure and outcome

The healthcare stereotype threat score is the mean of four agreement items (`W1Q60`–`W1Q63`) that range from 1 to 5. The items ask about anticipated judgment, evaluations, diagnoses, and confirming stereotypes. A higher score indicates greater reported concern. The program compares its reconstructed mean with the released score where both exist.

HIV testing (`W1Q79`) and other-STI testing (`W1Q78`) are classified at the same approximately annual frequency threshold. For HIV, codes 1–3 reach the threshold and codes 4 and 6 fall below it. For other STIs, codes 1–2 reach the threshold and codes 3–6 fall below it. Each test indicator is 1 if the response reaches the threshold and 0 otherwise. The primary outcome is the HIV indicator minus the other-STI indicator. At the sample level, the weighted average gap is the difference between the two weighted testing proportions. A mean gap of zero can also occur when equally weighted groups test differently in opposite directions. [Baseline questionnaire, questions 60–63 and 78–79](https://static1.squarespace.com/static/54f4cc0be4b0014ec19fcbab/t/5a8ee480c83025b12f2b3c41/1519314049321/Generations%2BStudy-%2BBaseline%2BInstrument%2Band%2BSources.pdf)

The HIV answer indicating testing only when the respondent perceives risk is included separately in descriptive tables. It gives no frequency for the primary comparison. The program examines alternative classifications in sensitivity analyses. An answer indicating HIV-positive status is ineligible for the frequency comparison, and responses with unknown testing frequency are excluded. The analysis concerns self-reported usual frequency rather than test dates or clinical indications.

## Model and uncertainty

The primary weighted linear model adjusts for age cohort, race and ethnicity, and gender. Four small race categories are pooled for adjustment only. A coefficient multiplied by 100 gives the difference in the signed testing gap, in percentage points, associated with a one-point higher threat score. Component models fit to the same respondents and weights help interpret the gap. The HIV coefficient minus the other-STI coefficient equals the gap coefficient.

Intervals use HC3 robust standard errors and a t reference with residual degrees of freedom. This approach accommodates varying residual variability but does not use survey strata, clusters, or replicate weights. The design is observational and cross-sectional. Adjustment and survey weighting do not establish causation or correct every potential source of selection.

Sensitivity analyses vary the testing threshold, handling of risk-contingent responses, survey weights, enrollment sample, and threat measure. Additional checks consider reported HIV diagnosis and perceived HIV risk. Exploratory interactions evaluate whether slopes differ by race and ethnicity, gender, or disclosure to healthcare providers. The program applies sample support rules before fitting each interaction and uses Holm adjustment for the three overall moderator tests.

## How to read the output

| File | What to check |
| --- | --- |
| `sample_flow.csv` | Follow the filters from `wave_1_rows` to `primary_complete_cases`. The risk-only count is a subset count. The HIV-positive exclusion row can still include respondents with missing testing answers. |
| `models.csv` | Read the `primary_adjusted` / `gap` estimate and interval first. Use `primary_components` to interpret the HIV and other-STI contributions. Compare sensitivity estimates with their sample sizes and intervals. |
| `paired_response_patterns.csv`, `primary_sample_patterns.csv` | The first describes all eligible paired responses, including risk-contingent answers. The second describes the narrower primary model sample. |
| `interaction_support.csv`, `interaction_tests.csv`, `interaction_slopes.csv` | Check which groups can be estimated, then read the overall interaction tests and subgroup slopes. |
| `adjusted_gap_curve.png`, `adjusted_gap_curve.csv` | The fitted gap across observed threat scores, with pointwise intervals. |
| `run_summary.json` | Check sample counts, agreement between reconstructed and released scores, and software versions. |

The gap slope measures how the balance of the two behaviors differs with threat. Its confidence interval describes the range of associations compatible with the data under the model. The overall level of the gap, the gap slope, and the prevalence of discordant answers are distinct quantities.

## Related work

- Fingerhut et al. used the four-item Generations measure to study physical and psychological health outcomes. [Annals of Behavioral Medicine, 2022](https://doi.org/10.1093/abm/kaab060)
- Hammack et al. grouped HIV testing at an annual threshold for their selected sample of HIV-negative gay and bisexual men. [PLOS ONE, 2018](https://doi.org/10.1371/journal.pone.0202806)
- Thorpe et al. examined both types of testing among Black sexual minority women using separate testing frequency categories. [American Journal of Sexuality Education, 2022](https://doi.org/10.1080/15546128.2022.2035291)
