"""Run the Generations Wave 1 analyses locally. All inputs and outputs stay on disk."""

from __future__ import annotations

import argparse
import json
import platform
from dataclasses import dataclass
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import scipy
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt


THREAT_ITEMS = ("W1Q60", "W1Q61", "W1Q62", "W1Q63")
VARS = (
    "STUDYID", "W1WEIGHT_FULL", "W1WEIGHT_ORIG", "W1SAMPLE", "COHORT", "W1RACE",
    "W1GENDER", *THREAT_ITEMS, "W1HCTHREAT", "W1Q74_21", "W1Q78", "W1Q79",
    "W1Q81", "W1Q123D",
)
RACE = {
    1: "Asian", 2: "Black or African American", 3: "Hispanic or Latino",
    4: "Middle Eastern", 5: "Native Hawaiian or Pacific Islander",
    6: "White", 7: "American Indian", 8: "Multiracial",
}
GENDER = {1: "Woman", 2: "Man", 5: "Nonbinary or genderqueer"}
COHORT = {1: "Younger", 2: "Middle", 3: "Older"}
DISCLOSURE = {1: "All or most", 2: "All or most", 3: "Some or none", 4: "Some or none"}
RISK = {1: "Very unlikely", 2: "Unlikely", 3: "Somewhat unlikely", 4: "Likely", 5: "Likely"}
POOLED_RACE = "Four small survey race categories (adjustment only)"
LEVELS = {
    "cohort": tuple(COHORT.values()),
    "race_adjustment": (RACE[6], RACE[2], RACE[3], RACE[8], POOLED_RACE),
    "race": (RACE[6], RACE[2], RACE[3], RACE[8]),
    "gender": tuple(GENDER.values()),
    "disclosure": ("All or most", "Some or none"),
    "perceived_risk": tuple(dict.fromkeys(RISK.values())),
}
CONTROLS = ("cohort", "race_adjustment", "gender")
APPLICABLE_HIV = (1, 2, 3, 4, 5, 6)
ORDERED_HIV = (1, 2, 3, 4, 6)
HIV_STYLES = ("About annual or more", "Less often or never", "Only if perceived risk")
STI_STYLES = HIV_STYLES[:2]
MIN_SUBGROUP = 40
MIN_DIRECTION_COUNT = 5


def read_public_sav(path: Path) -> tuple[pd.DataFrame, str]:
    try:
        import pyreadstat
    except ImportError as error:
        raise RuntimeError("Install the packages with python -m pip install -r requirements.txt.") from error
    if path.suffix.lower() != ".sav":
        raise ValueError("Use the Wave 1 public-use SPSS .sav file from ICPSR study 37166.")
    _, metadata = pyreadstat.read_sav(str(path), metadataonly=True)
    actual = {column.upper(): column for column in metadata.column_names}
    absent = sorted(set(VARS) - actual.keys())
    if absent:
        raise ValueError("Required Wave 1 columns are absent: " + ", ".join(absent))
    data, _ = pyreadstat.read_sav(
        str(path), usecols=[actual[name] for name in VARS], apply_value_formats=False,
        user_missing=False,
    )
    data.columns = data.columns.str.upper()
    if len(data) != 1518 or data["W1SAMPLE"].value_counts().to_dict() != {1: 1331, 2: 187}:
        raise ValueError("The release does not match the documented Wave 1 sample of 1,518.")
    return data, pyreadstat.__version__


def categorical(data: pd.DataFrame, name: str, allowed: tuple | range, missing: tuple = ()) -> pd.Series:
    values = pd.to_numeric(data[name], errors="raise")
    unexpected = values.notna() & ~values.isin([*allowed, *missing])
    if unexpected.any():
        raise ValueError(f"{name} has {int(unexpected.sum())} values outside the documented codes.")
    return values.where(values.isin(allowed))


def positive_weights(values: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(values, errors="raise")
    return numeric.where(np.isfinite(numeric) & numeric.gt(0))


def prepare(data: pd.DataFrame) -> pd.DataFrame:
    ids = data["STUDYID"]
    if ids.isna().any() or ids.duplicated().any():
        raise ValueError("STUDYID must be present and unique across respondent records.")
    items = pd.DataFrame({name: categorical(data, name, range(1, 6)) for name in THREAT_ITEMS})
    released = pd.to_numeric(data["W1HCTHREAT"], errors="raise")
    if (released.notna() & ~released.between(1, 5)).any():
        raise ValueError("Released threat scores are outside their documented 1 to 5 range.")
    race = categorical(data, "W1RACE", tuple(RACE)).map(RACE)
    race_adjustment = race.where(race.isin(LEVELS["race"]), POOLED_RACE).where(race.notna())
    return pd.DataFrame({
        "weight": positive_weights(data["W1WEIGHT_FULL"]),
        "weight_original": positive_weights(data["W1WEIGHT_ORIG"]),
        "sample": categorical(data, "W1SAMPLE", (1, 2)),
        "cohort": categorical(data, "COHORT", tuple(COHORT)).map(COHORT),
        "race": race, "race_adjustment": race_adjustment,
        "gender": categorical(data, "W1GENDER", tuple(GENDER)).map(GENDER),
        "threat": items.mean(axis=1, skipna=False),
        "released_threat": released,
        "judgment_item": items["W1Q60"],
        "hiv_code": categorical(data, "W1Q79", tuple(range(1, 8))),
        "sti_code": categorical(data, "W1Q78", tuple(range(1, 7)), missing=(7,)),
        "hiv_history": categorical(data, "W1Q74_21", (21,)).eq(21),
        "disclosure": categorical(data, "W1Q123D", tuple(DISCLOSURE), missing=(5,)).map(DISCLOSURE),
        "perceived_risk": categorical(data, "W1Q81", tuple(RISK), missing=(7, 8)).map(RISK),
    }, index=data.index)


def model_input(frame: pd.DataFrame, hiv_yes: tuple[int, ...], sti_yes: tuple[int, ...]) -> pd.DataFrame:
    hiv = frame["hiv_code"].isin(hiv_yes).astype(float)
    sti = frame["sti_code"].isin(sti_yes).astype(float)
    return frame.assign(hiv=hiv, sti=sti, gap=hiv - sti)


def make_design(frame: pd.DataFrame, controls: tuple[str, ...], moderator: str | None = None) -> pd.DataFrame:
    threat = frame["threat"] - 3
    columns = {"intercept": np.ones(len(frame)), "threat": threat.to_numpy()}
    for control in dict.fromkeys([*controls, *([moderator] if moderator else [])]):
        observed = [level for level in LEVELS[control] if frame[control].eq(level).any()]
        if frame[control].isna().any() or not frame[control].isin(observed).all():
            raise ValueError(f"Unexpected analysis levels for {control}.")
        for level in observed[1:]:
            indicator = frame[control].eq(level).to_numpy(dtype=float)
            name = f"{control}={level}"
            columns[name] = indicator
            if control == moderator:
                columns[f"threat:{name}"] = threat.to_numpy() * indicator
    return pd.DataFrame(columns, index=frame.index)


@dataclass
class Fit:
    names: tuple[str, ...]
    coefficients: np.ndarray
    covariance: np.ndarray
    df: int
    n: int
    effective_n: float
    max_leverage: float

    def contrast(self, vector: np.ndarray) -> dict:
        estimate = float(vector @ self.coefficients)
        se = float(np.sqrt(max(0, vector @ self.covariance @ vector)))
        margin = float(stats.t.ppf(.975, self.df) * se)
        p = float(2 * stats.t.sf(abs(estimate / se), self.df)) if se else None
        return {"estimate_pp": 100 * estimate, "ci_low_pp": 100 * (estimate - margin),
                "ci_high_pp": 100 * (estimate + margin), "standard_error_pp": 100 * se,
                "p_two_sided": p}

    def coefficient_vector(self, name: str) -> np.ndarray:
        vector = np.zeros(len(self.names))
        vector[self.names.index(name)] = 1
        return vector


def weighted_fit(design: pd.DataFrame, outcome: pd.Series, weight: pd.Series) -> Fit:
    x, y = design.to_numpy(), outcome.to_numpy()
    w = weight.to_numpy()
    if len(w) == 0 or not np.isfinite(w).all() or np.any(w <= 0):
        raise ValueError("A model requires a nonempty sample and finite positive weights.")
    normalized = w / w.mean()
    weighted_x = x * np.sqrt(normalized)[:, None]
    n, p = x.shape
    if n <= p or np.linalg.matrix_rank(weighted_x) != p:
        raise ValueError("The model design does not have full rank.")
    q, r = np.linalg.qr(weighted_x, mode="reduced")
    coefficients = np.linalg.solve(r, q.T @ (y * np.sqrt(normalized)))
    leverage = np.sum(q**2, axis=1)
    if np.any(leverage >= 1 - 1e-9):
        raise ValueError("A respondent has unit or near-unit leverage. HC3 is undefined.")
    residual = y - x @ coefficients
    influence = np.linalg.solve(r, q.T * (np.sqrt(normalized) * residual / (1 - leverage)))
    covariance = influence @ influence.T
    return Fit(tuple(design.columns), coefficients, covariance, n - p, n,
               float(w.sum()**2 / (w @ w)), float(leverage.max()))


def fit_result(label: str, outcome: str, fit: Fit) -> dict:
    values = fit.contrast(fit.coefficient_vector("threat"))
    if label != "primary_adjusted" or outcome != "gap":
        values.pop("p_two_sided")
    return {"analysis": label, "outcome": outcome, "n": fit.n, "effective_n": fit.effective_n,
            "max_leverage": fit.max_leverage, **values}


def describe_pairs(frame: pd.DataFrame) -> pd.DataFrame:
    hiv = np.select([frame["hiv_code"].isin((1, 2, 3)), frame["hiv_code"].eq(5)],
                    [HIV_STYLES[0], HIV_STYLES[2]], default=HIV_STYLES[1])
    sti = np.where(frame["sti_code"].isin((1, 2)), STI_STYLES[0], STI_STYLES[1])
    total_weight = frame["weight"].sum()
    rows = []
    for h in HIV_STYLES:
        for s in STI_STYLES:
            cell = frame.loc[(hiv == h) & (sti == s)]
            rows.append({"hiv_pattern": h, "sti_pattern": s, "n": len(cell),
                         "weighted_percent": 100 * cell["weight"].sum() / total_weight})
    return pd.DataFrame(rows)


def apply_holm(tests: list[dict]) -> None:
    # Preserve the planned family even if some moderators cannot be estimated.
    order = sorted(range(len(tests)), key=lambda i: tests[i].get("p_two_sided", 1))
    previous = 0.0
    for rank, i in enumerate(order):
        row = tests[i]
        p = row.get("p_two_sided", 1)
        previous = min(1.0, max(previous, p * (len(tests) - rank)))
        if "p_two_sided" in row:
            row["p_holm"] = previous


def interaction_analysis(primary: pd.DataFrame) -> tuple[list[dict], list[dict], list[dict]]:
    tests, slopes, support = [], [], []
    for moderator in ("race", "gender", "disclosure"):
        levels = []
        for level in LEVELS[moderator]:
            rows = primary.loc[primary[moderator].eq(level)]
            h_only, s_only = rows["gap"].eq(1).sum(), rows["gap"].eq(-1).sum()
            enough = (len(rows) >= MIN_SUBGROUP and min(h_only, s_only) >= MIN_DIRECTION_COUNT
                      and rows["threat"].nunique() >= 3)
            if enough:
                levels.append(level)
            support.append({"moderator": moderator, "level": level, "n": len(rows),
                            "hiv_only": h_only, "sti_only": s_only, "eligible_for_model": enough})
        if len(levels) < 2:
            tests.append({"moderator": moderator, "status": "Fewer than two supported levels."})
            continue
        rows = primary.loc[primary[moderator].isin(levels)]
        drop_control = {"race": "race_adjustment", "gender": "gender", "disclosure": None}[moderator]
        controls = tuple(name for name in CONTROLS if name != drop_control)
        try:
            design = make_design(rows, controls, moderator)
            fit = weighted_fit(design, rows["gap"], rows["weight"])
            interactions = [i for i, name in enumerate(fit.names) if name.startswith("threat:")]
            subcov = fit.covariance[np.ix_(interactions, interactions)]
            if np.linalg.matrix_rank(subcov) != len(interactions):
                raise ValueError("The interaction covariance is singular.")
            b = fit.coefficients[interactions]
            f = float(b @ np.linalg.solve(subcov, b) / len(interactions))
        except ValueError as error:
            tests.append({"moderator": moderator, "status": str(error), "n": len(rows)})
            continue
        tests.append({"moderator": moderator, "status": "Estimated", "n": len(rows),
                      "reference": levels[0], "numerator_df": len(interactions), "denominator_df": fit.df,
                      "wald_f": f, "p_two_sided": float(stats.f.sf(f, len(interactions), fit.df))})
        for i, level in enumerate(levels):
            vector = fit.coefficient_vector("threat")
            if i > 0:
                vector += fit.coefficient_vector(f"threat:{moderator}={level}")
            values = fit.contrast(vector)
            values.pop("p_two_sided")
            slopes.append({"moderator": moderator, "level": level, "model_n": fit.n, **values})
    apply_holm(tests)
    return tests, slopes, support


def plot_gap(frame: pd.DataFrame, design: pd.DataFrame, fit: Fit, output: Path) -> None:
    mean_design = np.average(design.to_numpy(), axis=0, weights=frame["weight"])
    scores = np.linspace(frame["threat"].min(), frame["threat"].max(), 41)
    rows = []
    for score in scores:
        vector = mean_design.copy()
        vector[fit.names.index("threat")] = score - 3
        rows.append({"threat_score": score, **fit.contrast(vector)})
    predictions = pd.DataFrame(rows).drop(columns="p_two_sided")
    predictions.to_csv(output / "adjusted_gap_curve.csv", index=False)
    fig, ax = plt.subplots(figsize=(7.4, 4.5), layout="constrained")
    ax.plot(scores, predictions["estimate_pp"], color="#266B76", linewidth=2)
    ax.fill_between(scores, predictions["ci_low_pp"], predictions["ci_high_pp"],
                    color="#266B76", alpha=.18, label="Pointwise 95% interval")
    ax.axhline(0, color=".5", linestyle="--", linewidth=.8)
    ax.set(xlabel="Healthcare stereotype threat (1 to 5)",
           ylabel="HIV minus other STI testing at least annually\n(percentage points)")
    ax.legend(frameon=False)
    fig.savefig(output / "adjusted_gap_curve.png", dpi=185)
    plt.close(fig)


def analyze(data: pd.DataFrame, output: Path, source: str, reader_version: str | None = None) -> dict:
    frame = prepare(data)
    weighted = frame.dropna(subset=["weight"])
    eligible = weighted.loc[weighted["hiv_code"].isin(APPLICABLE_HIV) & weighted["sti_code"].notna()]
    ordered = eligible.loc[eligible["hiv_code"].isin(ORDERED_HIV)]
    complete = ordered.dropna(subset=["threat"])
    main = complete.dropna(subset=list(CONTROLS))
    main = model_input(main, (1, 2, 3), (1, 2))
    flow = {
        "wave_1_rows": len(frame), "positive_full_weight": len(weighted),
        "after_excluding_self_reported_hiv_positive": int(weighted["hiv_code"].ne(7).sum()),
        "answered_both_testing_items_with_applicable_responses": len(eligible),
        "hiv_risk_only_among_pairs": int(eligible["hiv_code"].eq(5).sum()),
        "frequency_comparable_pairs": len(ordered), "four_threat_items_answered": len(complete),
        "primary_complete_cases": len(main),
    }
    properties = {
        "hiv_code_missing": int(frame["hiv_code"].isna().sum()),
        "sti_code_missing_or_invalid_for_frequency": int(frame["sti_code"].isna().sum()),
        "threat_four_items_missed": int(frame["threat"].isna().sum()),
        "disclosure_missing_or_not_applicable": int(frame["disclosure"].isna().sum()),
        "perceived_hiv_risk_missing_or_not_applicable": int(frame["perceived_risk"].isna().sum()),
    }
    shared_exposure = frame.dropna(subset=["threat", "released_threat"])
    mismatch = ~np.isclose(shared_exposure["threat"], shared_exposure["released_threat"], atol=1e-6, rtol=0)
    audit = {"both_threat_scores_observed": len(shared_exposure),
             "reconstructed_and_released_threat_scores_differ": int(mismatch.sum())}
    design = make_design(main, CONTROLS)
    primary = weighted_fit(design, main["gap"], main["weight"])
    fits = [fit_result("primary_adjusted", "gap", primary)]
    component_fits = [weighted_fit(design, main[y], main["weight"]) for y in ("hiv", "sti")]
    fits += [fit_result("primary_components", y, f) for y, f in zip(("hiv", "sti"), component_fits)]
    if not np.allclose(primary.coefficients, component_fits[0].coefficients - component_fits[1].coefficients):
        raise AssertionError("The gap coefficients do not reconcile with the component models.")
    discordance = {
        "hiv_only_annual": main["gap"].eq(1).astype(float),
        "sti_only_annual": main["gap"].eq(-1).astype(float),
        "either_type_only_annual": main["gap"].ne(0).astype(float),
    }
    discordance_fits = {name: weighted_fit(design, y, main["weight"]) for name, y in discordance.items()}
    for name, fit in discordance_fits.items():
        fits.append(fit_result("paired_discordance", name, fit))
    difference = discordance_fits["hiv_only_annual"].coefficients - discordance_fits["sti_only_annual"].coefficients
    if not np.allclose(primary.coefficients, difference):
        raise AssertionError("The gap coefficients do not reconcile with the discordance models.")

    candidates = []
    candidates.append(("crude_weighted_same_people", main, (), "weight"))
    candidates.append(("semiannual_cutoff", model_input(main, (1, 2), (1,)), CONTROLS, "weight"))
    expanded = eligible.dropna(subset=["threat", *CONTROLS])
    candidates.append(("all_risk_only_as_below_annual", model_input(expanded, (1, 2, 3), (1, 2)), CONTROLS, "weight"))
    candidates.append(("all_risk_only_as_at_least_annual", model_input(expanded, (1, 2, 3, 5), (1, 2)), CONTROLS, "weight"))
    candidates.append(("exclude_additional_report_of_hiv_diagnosis",
                       main.loc[~main["hiv_history"]], CONTROLS, "weight"))
    candidates.append(("equal_weights_same_people", main.assign(weight=1.0), CONTROLS, "weight"))
    original = main.loc[main["sample"].eq(1)].dropna(subset=["weight_original"])
    candidates.append(("original_enrollment_with_original_weight", original, CONTROLS, "weight_original"))
    reported = ordered.dropna(subset=["released_threat", *CONTROLS])
    reported = model_input(reported.assign(threat=reported["released_threat"]), (1, 2, 3), (1, 2))
    candidates.append(("released_nonimputed_threat", reported, CONTROLS, "weight"))
    candidates.append(("negative_judgment_item_same_people", main.assign(threat=main["judgment_item"]),
                       CONTROLS, "weight"))
    risk = main.dropna(subset=["perceived_risk"])
    candidates.append(("perceived_risk_sample_base_model", risk, CONTROLS, "weight"))
    candidates.append(("perceived_risk_sample_with_risk", risk, (*CONTROLS, "perceived_risk"), "weight"))
    for label, rows, controls, weight in candidates:
        try:
            fit = weighted_fit(make_design(rows, controls), rows["gap"], rows[weight])
        except ValueError as error:
            fits.append({"analysis": label, "outcome": "gap", "n": len(rows), "status": str(error)})
        else:
            fits.append(fit_result(label, "gap", fit))

    tests, slopes, support = interaction_analysis(main)
    paired_table = describe_pairs(eligible)
    if int(paired_table["n"].sum()) != len(eligible) or not np.isclose(paired_table["weighted_percent"].sum(), 100):
        raise AssertionError("The descriptive table does not reconcile with the paired sample.")
    main_patterns = []
    total = main["weight"].sum()
    for h, s in ((0, 0), (1, 0), (0, 1), (1, 1)):
        rows = main.loc[main["hiv"].eq(h) & main["sti"].eq(s)]
        main_patterns.append({"hiv_at_least_annual": h, "sti_at_least_annual": s, "n": len(rows),
                              "weighted_percent": 100 * rows["weight"].sum() / total})
    summary = {
        "source": source, "flow": flow, "item_availability": properties, "exposure_reconciliation": audit,
        "primary_weighted_mean_gap_pp": float(100 * np.average(main["gap"], weights=main["weight"])),
        "primary_weighted_mean_threat": float(np.average(main["threat"], weights=main["weight"])),
        "primary": fits[0],
        "software": {"python": platform.python_version(), "numpy": np.__version__,
                     "pandas": pd.__version__, "scipy": scipy.__version__,
                     "matplotlib": matplotlib.__version__, "pyreadstat": reader_version},
    }
    output.mkdir(parents=True, exist_ok=True)
    paired_table.to_csv(output / "paired_response_patterns.csv", index=False)
    pd.DataFrame(main_patterns).to_csv(output / "primary_sample_patterns.csv", index=False)
    pd.DataFrame(fits).assign(status=lambda table: table["status"].fillna("Estimated")
                             if "status" in table else "Estimated").to_csv(output / "models.csv", index=False)
    pd.DataFrame(tests).to_csv(output / "interaction_tests.csv", index=False)
    pd.DataFrame(slopes, columns=["moderator", "level", "model_n", "estimate_pp",
                                "ci_low_pp", "ci_high_pp", "standard_error_pp"]).to_csv(
        output / "interaction_slopes.csv", index=False)
    pd.DataFrame(support).to_csv(output / "interaction_support.csv", index=False)
    pd.DataFrame(list(flow.items()), columns=["stage", "n"]).to_csv(output / "sample_flow.csv", index=False)
    (output / "run_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    plot_gap(main, design, primary, output)
    return summary


def synthetic_data() -> pd.DataFrame:
    rng = np.random.default_rng(37166)
    n = 1518
    threat = rng.integers(1, 6, n)
    items = np.column_stack([np.clip(threat + rng.integers(-1, 2, n), 1, 5) for _ in THREAT_ITEMS])
    annual_h = rng.random(n) < (.40 + .085 * (threat - 3))
    annual_s = rng.random(n) < (.43 - .025 * (threat - 3))
    hiv = np.where(annual_h, rng.choice([1, 2, 3], n), rng.choice([4, 6], n)).astype(float)
    sti = np.where(annual_s, rng.choice([1, 2], n), rng.choice([3, 4, 5, 6], n)).astype(float)
    hiv[rng.random(n) < .22] = 5
    hiv[rng.random(n) < .035] = 7
    sample = np.r_[np.ones(1331), np.full(187, 2)]
    data = pd.DataFrame({
        "STUDYID": np.arange(n), "W1WEIGHT_FULL": rng.uniform(.2, 2.0, n),
        "W1WEIGHT_ORIG": np.where(sample == 1, rng.uniform(.25, 1.8, n), np.nan),
        "W1SAMPLE": sample, "COHORT": rng.integers(1, 4, n),
        "W1RACE": rng.choice([1, 2, 3, 4, 5, 6, 7, 8], n, p=[.01, .17, .18, .005, .005, .43, .01, .19]),
        "W1GENDER": rng.choice([1, 2, 5], n, p=[.43, .43, .14]),
        "W1HCTHREAT": items.mean(axis=1), "W1Q74_21": np.where(hiv == 7, 21, np.nan),
        "W1Q78": sti, "W1Q79": hiv, "W1Q81": rng.integers(1, 6, n),
        "W1Q123D": rng.integers(1, 6, n),
    })
    for i, name in enumerate(THREAT_ITEMS):
        data[name] = items[:, i]
    data.loc[[0, 1, 2, 3, 4, 5, 6, 7, 8], "W1Q79"] = [1, 3, 4, 5, 6, 7, np.nan, 2, 3]
    data.loc[[0, 1, 2, 3, 4, 5, 6, 7, 8], "W1Q78"] = [1, 3, 1, 2, 6, 1, 1, np.nan, 2]
    data.loc[7, "W1Q81"] = 7
    data.loc[8, "W1Q81"] = 8
    data.loc[8, "W1Q60"] = np.nan
    return data


def self_test(output: Path) -> None:
    data = synthetic_data()
    frame = prepare(data)
    assert pd.isna(frame.loc[8, "threat"])
    assert frame.loc[[7, 8], "perceived_risk"].isna().all()
    test_pair = model_input(frame.loc[[0, 1, 2, 4]], (1, 2, 3), (1, 2))
    assert test_pair["gap"].tolist() == [0, 1, -1, 0]
    summary = analyze(data, output, "SYNTHETIC DATA ONLY")
    assert summary["flow"]["primary_complete_cases"] < summary["flow"]["frequency_comparable_pairs"]
    assert 4 < summary["primary"]["estimate_pp"] < 22
    results = pd.read_csv(output / "models.csv")
    choices = results.loc[results["analysis"].str.startswith("all_risk_only")]
    assert len(choices) == 2 and choices["n"].nunique() == 1
    assert choices["n"].iloc[0] > summary["primary"]["n"]
    tests = pd.read_csv(output / "interaction_tests.csv")
    assert len(tests) == 3 and tests["status"].eq("Estimated").all()
    assert (tests["p_holm"] >= tests["p_two_sided"]).all()
    base = make_design(test_pair, ())
    if np.linalg.matrix_rank(base) == base.shape[1]:
        one = weighted_fit(base, test_pair["gap"], test_pair["weight"])
        two = weighted_fit(base, test_pair["gap"], 10 * test_pair["weight"])
        np.testing.assert_allclose(one.covariance, two.covariance)
    print(f"Synthetic analysis checks passed. Output in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("--sav", type=Path, help="Wave 1 public-use .sav on your computer")
    input_group.add_argument("--self-test", action="store_true", help="Run on generated synthetic records")
    parser.add_argument("--out", required=True, type=Path, help="Directory for locally written output")
    args = parser.parse_args()
    try:
        if args.self_test:
            self_test(args.out)
        else:
            raw, version = read_public_sav(args.sav)
            analyze(raw, args.out, "ICPSR 37166 Wave 1 public-use data", version)
            print(f"Generations Wave 1 analysis complete. Output in {args.out}")
    except (ValueError, OSError, RuntimeError) as error:
        parser.exit(1, f"Analysis stopped. {error}\n")
