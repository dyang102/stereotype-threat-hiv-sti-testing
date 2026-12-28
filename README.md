# Healthcare Stereotype Threat and the Gap Between HIV and Other STI Testing

People who worry about being stereotyped in healthcare may have different experiences seeking different kinds of care. This project is meant to examine whether this concern is associated with a difference in how often an individual reports getting tested for HIV and for other sexually transmitted infections (STIs). I used paired answers from Wave 1 of the U.S. Generations Study and compared both behaviors at a common threshold of about once a year.

**The clearest finding was how often the two answers agreed at that threshold.** Among the 1,017 respondents in the primary analysis, 91.6% by survey weight fell on the same side of the cutoff for both types of testing. The association between stereotype threat and the direction of the testing gap was small in the primary model and uncertain. For each one-point higher threat score, the HIV-minus-other-STI gap was estimated to be **0.71 percentage points lower** (95% CI −2.65 to +1.23 percentage points).

## Research question and rationale

**Healthcare stereotype threat** refers to concern that a provider might judge, evaluate, or treat someone through a negative stereotype about a group they belong to. Earlier Generations research used the same four survey items to study physical and psychological health. Another analysis examined HIV and other-STI testing separately among Black sexual minority women. This project uses the two testing answers to ask a different question about whether the *relative* frequency of the two behaviors varies with stereotype threat. [Fingerhut et al., 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9242542/) · [Thorpe et al., 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC10284562/)

Pairing matters because the HIV and other-STI percentages are calculated for the same people. It also reveals patterns that two overall percentages can hide. A near-zero gap could come from near-universal agreement or from equally common disagreements in opposite directions. The paired response table distinguishes these situations.

## Data and measures

The analysis uses **Generations Wave 1 Public-Use Data**, dataset `0001` in ICPSR study 37166. Generations recruited through Gallup telephone screening and targeted U.S. sexual minority adults in three age cohorts, ages 18–25, 34–41, and 52–59. Wave 1 includes original enrollment in 2016–2017 and an extension in 2017–2018 to increase enrollment of Black and Latino respondents. The baseline release contains 1,518 respondents. [Generations technical notes](https://static1.squarespace.com/static/54f4cc0be4b0014ec19fcbab/t/60b13636b9da204095dab1ae/1622226489278/Generations%2BQuantitative%2BSurvey%2BMethods%2Bv21_copy.pdf)

- **Threat score.** I averaged four items about anticipated judgment, clinical evaluations, diagnoses, and concern about confirming stereotypes. All four responses were required. Scores run from 1 to 5, with higher scores indicating more concern. Among the 1,491 baseline records with both a reconstructed and an archived score, the scores agreed in every case.
- **Testing gap.** I coded each reported testing frequency as 1 if it reached about once a year and 0 if it fell below that threshold. Subtracting the other-STI indicator from the HIV indicator gives `+1` for HIV only, `−1` for other STIs only, and `0` when both answers fall on the same side of the threshold. The cutoff is shared by both survey questions and serves as a measurement choice for this analysis. [Baseline questionnaire, items 60–63 and 78–79](https://static1.squarespace.com/static/54f4cc0be4b0014ec19fcbab/t/5a8ee480c83025b12f2b3c41/1519314049321/Generations%2BStudy-%2BBaseline%2BInstrument%2Band%2BSources.pdf)
- **Model.** I fit a survey-weighted linear regression of the signed gap on the threat score, adjusting for age cohort, race and ethnicity, and gender. I used the same respondents, weights, and covariates for both component models. Intervals use HC3 robust standard errors and a t reference. [Full methods](METHODS.md)

## Results

### Who was included

Of the 1,518 baseline records, 1,426 had applicable answers to both testing items. Among those 1,426 respondents, 394 said they would only test for HIV if they felt at risk. That answer describes what prompts testing, and the questionnaire gives no interval for it. These respondents made up **23.75% of the paired sample by weight** and remained visible in the descriptive table. Excluding that response left 1,032 frequency-comparable pairs. Of those, 1,017 had the four threat items and demographic information needed for the main model. [Sample flow](results/sample_flow.csv) · [All applicable paired answers](results/paired_response_patterns.csv)

### How often the two testing answers agreed

| Reported testing at about once a year or more | Respondents | Weighted share |
| --- | ---: | ---: |
| Both HIV and other STIs | 440 | 44.0% |
| HIV only | 46 | 3.6% |
| Other STIs only | 43 | 4.8% |
| Neither | 488 | 47.6% |

In the primary sample, **47.6%** reached the HIV testing threshold and **48.8%** reached the other-STI threshold by weight. The resulting descriptive gap was **−1.18 percentage points** before regression adjustment. That small net difference reflects both the low share of discordant pairs (8.4%) and the fact that those pairs point in both directions. A zero gap for an individual tells us the responses were on the same side of the cutoff. The questions do not establish that the tests occurred at the same visit or at identical intervals. [Primary sample table](results/primary_sample_patterns.csv)

### How the gap varied with stereotype threat

| Outcome | Adjusted difference per one-point higher threat score | 95% CI |
| --- | ---: | ---: |
| HIV testing minus other-STI testing | −0.71 pp | −2.65 to +1.23 |
| HIV testing at least about annually | +2.55 pp | −1.15 to +6.26 |
| Other-STI testing at least about annually | +3.26 pp | −0.40 to +6.93 |

Both component estimates were positive, and the estimated difference was slightly larger for other-STI testing. Their difference gives the negative primary estimate. All three intervals include zero. The evidence therefore leaves open whether the gap shifts in either direction and whether either testing behavior is associated with threat on its own. An additional model estimated a +0.66 percentage point difference in the probability of disagreeing at the cutoff in **either** direction (95% CI −1.23 to +2.55). This checks a different question from the signed gap. [Full model estimates](results/models.csv)

![Fitted HIV minus other-STI testing gap by stereotype threat score, with a shaded pointwise 95% confidence interval](results/adjusted_gap_curve.webp)

*Figure 1. The line is the fitted gap at each threat score with demographics held at the weighted mix of the primary sample. The shaded area gives a pointwise 95% confidence interval for the fitted gap. It describes uncertainty in the line’s height at each score. The table above gives the interval for its slope.* [Figure values](results/adjusted_gap_curve.csv)

### Sensitivity and subgroup checks

The 11 sensitivity estimates ranged from **−1.58 to +0.79 percentage points** per threat point. All of their intervals included zero, and the estimate changed sign when I used a **six-month cutoff** on the same 1,017 respondents (+0.79 pp, 95% CI −0.93 to +2.52). In the expanded sample of 1,411, coding every risk-contingent HIV response as below or at least annual gave estimates of **−0.98** and **−1.58** pp, respectively. These scenarios show what happens under two explicit assumptions about an unknown frequency. Neither scenario identifies how often those respondents actually tested. The checks support a cautious conclusion about direction and show that the chosen cutoff matters for the point estimate. [Sensitivity estimates and definitions](results/README.md#sensitivity-analyses)

Exploratory interaction tests provided little evidence that the association differed by race and ethnicity, gender, or disclosure to healthcare providers (Holm-adjusted p = 1.00 for all three tests). The slopes describe only categories with sufficient data under the analysis rules. The Hispanic or Latino and nonbinary or genderqueer categories were represented in the primary sample but lacked enough discordant pairs for their respective interaction models. An unestimated slope leaves the subgroup question open. [Interaction tests](results/interaction_tests.csv) · [Estimated subgroup slopes](results/interaction_slopes.csv)

## Interpretation and implications

**This analysis finds little evidence that greater healthcare stereotype threat consistently shifts reported testing toward HIV or toward other STIs at the annual threshold.** It addresses relative testing frequency among respondents with classifiable answers. That distinction matters for research on healthcare access. A shared barrier could affect both behaviors in the same direction and leave their difference nearly unchanged. Likewise, patients could have similar reported frequencies while facing very different experiences arranging each test.

The high agreement rate makes **where and how people get tested** a useful follow-up question. One possibility is that some people obtain both tests through the same service or appointment, which could make the two behaviors move together. Another is that people receive testing in separate settings, such as primary care and a sexual health clinic, but still cross the same broad frequency threshold. Qualitative interviews with gay and bisexual men in San Francisco document examples of people separating sexual healthcare from primary care. Those interviews make the second explanation plausible. The Generations answers used here cannot tell us how often it occurred or whether it varied with threat. [Koester et al., 2013](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0071546)

The **risk-contingent group** also points to a question the annual comparison cannot answer. A respondent may organize testing around perceived exposure rather than a calendar, and perceived risk may differ between HIV and other infections. Because this response was common, separating it changes which respondents the primary estimate describes. A follow-up survey could ask both *when* each test happened and *why* it happened, including whether a provider offered it, a patient requested it, or a particular event prompted it.

Several explanations remain compatible with the component estimates. More healthcare contact could give people both more opportunities to test and more occasions to anticipate or encounter judgment. Sexual exposures, access to particular services, and reasons for screening could also shape both outcomes. The main model adjusts for demographics, and this one-wave analysis cannot establish whether reported threat came before the testing behavior. The data reflect a specific group of respondents and the care settings of 2016–2018, so applying the results to other populations or today’s services would require new evidence.

A stronger next study would measure threat before subsequent visits, record the dates, locations, and reasons for HIV and other-STI tests, and distinguish a test being offered from a test being completed. It could prespecify an analysis of the two behaviors separately as well as their joint patterns, and recruit enough respondents with different testing trajectories to study subgroup variation. That would help distinguish barriers to testing in general from barriers tied to a specific test or setting.

## Reproduce the analysis locally

The [results index](results/README.md) explains each aggregate export. To reproduce those results, obtain the Wave 1 public-use SPSS file directly from ICPSR. The repository includes code and aggregate outputs. Keep respondent records in a local folder.

From the repository folder, run these commands with Python 3.12:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analyze_generations.py --self-test --out synthetic_check
```

The self-test uses generated records. For the real analysis, place the authorized file at `data_private/generations_wave1.sav` or supply its actual quoted path:

```bash
python inspect_metadata.py --sav "data_private/generations_wave1.sav"
python analyze_generations.py --sav "data_private/generations_wave1.sav" --out results_private
```

Compare `primary_complete_cases` in `sample_flow.csv` and the `primary_adjusted` row for `gap` in `models.csv` with the archived outputs in `results/`. See the [recorded software versions](results/README.md#software-versions) for the environment used for this run.

**Data citation**  
Meyer, Ilan H. *Generations: A Study of the Life and Health of LGB People in a Changing Society, United States, 2016-2019*. Inter-university Consortium for Political and Social Research [distributor], 2023-01-05. [doi:10.3886/ICPSR37166.v2](https://doi.org/10.3886/ICPSR37166.v2)

AI assistance was used to develop and document the analysis workflow. The project author ran the analysis locally using the Wave 1 public-use file.
