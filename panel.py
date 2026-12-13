"""Peer-country associations using local WDI and IMF snapshots."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf

COUNTRIES = "PAK BGD IND LKA EGY NGA KEN GHA ZMB".split()
OUTCOMES = ("gdp_pc_growth", "inflation", "debt_service_pct_gdp", "poverty_national_pct")
EVENTS = {k: f"event_{k+3}" for k in range(-3, 4)}


def build_panel(data=Path("data"), countries=COUNTRIES):
    history = pd.read_csv(data / "imf_arrangements.csv",
                          parse_dates=["approval_date", "expiry_date"])
    frames = []
    for country in countries:
        df = pd.read_csv(data / f"{country}_wdi_1960_2025.csv")
        df["country"] = country
        records = history.loc[history.country == country]
        if records.empty:
            raise ValueError(f"Missing IMF history for {country}")
        active = pd.Series(False, index=df.index)
        for row in records.itertuples():
            active |= df.year.between(row.approval_date.year, row.expiry_date.year)
        df["programme"] = active.astype(int)
        df["debt_service_pct_gdp"] = (100 * df.ext_debt_service_usd
                                      / df.gdp_usd.where(df.gdp_usd > 0))
        starts = records.approval_date.dt.year.unique()
        for k, term in EVENTS.items():
            df[term] = (df.year - k).isin(starts).astype(int)
        frames.append(df)
    return pd.concat(frames, ignore_index=True).set_index(
        ["country", "year"], verify_integrity=True).sort_index()


def fit(panel, outcome, terms, horizon=0):
    # Exact calendar alignment even when entire years or surveys are absent.
    df = panel[terms].reset_index()
    keys = pd.MultiIndex.from_arrays([df.country, df.year + horizon])
    df["y"] = panel[outcome].reindex(keys).to_numpy()
    df = df.dropna()
    model = smf.ols("y ~ C(country) + C(year) + " + " + ".join(terms), data=df)
    return model.fit(cov_type="cluster", cov_kwds={"groups": df.country}, use_t=True)


def event_study(panel, outcome):
    # Reparameterize all seven indicators so each slope contrasts with t-1.
    # Multiple nearby starts can contribute to a single country-year.
    df = panel.assign(windows=panel[list(EVENTS.values())].sum(axis=1))
    terms = [term for k, term in EVENTS.items() if k != -1]
    return fit(df, outcome, ["windows", *terms])


def chart(result, outcome, title, charts):
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ci = result.conf_int()
    ax.axhline(0, color="0.5", lw=1)
    ax.axvline(0, color="0.7", ls="--")
    for k, term in EVENTS.items():
        if k == -1:
            ax.plot(k, 0, "D", color="#b45309", label="Reference year")
        else:
            ax.errorbar(k, result.params[term], yerr=(ci.loc[term, 1] - ci.loc[term, 0])/2,
                        fmt="o", capsize=5, color="#006876")
    ax.set(xticks=list(EVENTS), xlabel="Years from IMF arrangement approval",
           ylabel="Percentage points relative to year −1")
    ax.set_title(title, loc="left", weight="bold")
    ax.legend(frameon=False)
    fig.text(.06, .04, "World Bank WDI and IMF arrangements  •  Country and year effects"
             "  •  95% country-clustered intervals", fontsize=9)
    fig.tight_layout(rect=(0, .09, 1, 1))
    fig.savefig(charts / f"panel_{outcome}.png", dpi=160)
    plt.close(fig)


def line(result, term, label):
    p = result.pvalues[term]
    significance = "significant" if p < .05 else "not significant"
    return (f"{label:32} {result.params[term]:9.4f} {result.bse[term]:9.4f} "
            f"{p:10.5g} {int(result.nobs):4} {result.n_groups:3}  {significance}")


def main():
    panel = build_panel()
    charts = Path("charts")
    charts.mkdir(exist_ok=True)
    rows = [
        "World Bank WDI and IMF arrangements | " + " ".join(COUNTRIES),
        "Programmes often follow crises. These associations do not establish causality.",
        "National poverty surveys are sparse. Only observed values enter, with no gap filling.",
        "OLS with country and year effects. Estimates in percentage points.",
        "SE clustered by country. Two-sided t tests (G countries minus one df).",
        "Few clusters make inference uncertain. Significance at 5%, unadjusted.",
        "", "Programme in force at t and outcomes at t or t+1",
        f"{'Outcome and timing':32} {'Estimate':>9} {'SE':>9} {'p':>10}    N   G",
    ]
    for outcome in OUTCOMES:
        for h in (0, 1):
            result = fit(panel, outcome, ["programme"], h)
            rows.append(line(result, "programme", f"{outcome} t+{h}"))
    rows.extend(["", "Approval-year event study | same columns | t-1 is the reference.",
                 "Joint indicators for each offset allow overlapping approval windows."])
    for outcome, title in zip(OUTCOMES, ("Real GDP per person growth", "Consumer price inflation")):
        result = event_study(panel, outcome)
        for k, term in EVENTS.items():
            if k != -1:
                rows.append(line(result, term, f"{outcome} t{k:+}"))
        chart(result, outcome, title, charts)
    Path("results").mkdir(exist_ok=True)
    Path("results/panel_results.txt").write_text("\n".join(rows) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
