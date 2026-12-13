# AGENTS.md - instructions for Codex and other coding agents

## Rules (always)
- Work ONLY in this repository. Never touch private repos (mib-finance, mib-tax) or any employer material.
- Public, free data only. No API keys, no scraping behind logins, no secrets in the repo.
- Neutral wording. Never write that loans or the IMF "cause" or "cure" poverty. Show correlation, state limits, and present the strongest arguments of critics AND defenders, each with a source URL.
- Every number in a report must come from a file in `data/` and be reproducible by running the scripts. No numbers from memory.
- Open a pull request for each task. Do not merge. A human/Claude reviews numbers and wording first.
- Add tests (pytest). Network calls need timeouts and retries (the World Bank API sometimes times out).
- Keep files small. Do not commit large downloads; commit the small CSVs the analysis needs.

## Tasks (do in order, one PR each)
1. **Official IMF program timeline.** Build `data/imf_arrangements.csv` (country, arrangement type, approval date, amount, status) from IMF's published lending-arrangement data. Replace the proxy "IMF credit rose" in `analyze.py` with real program start/end years, keep the proxy as a fallback, and document the source URL.
2. **World Bank lending.** Add World Bank project commitments (World Bank Projects API) per country-year, separating budget-support/policy loans from investment loans.
3. **Peer panel.** Run for PAK, BGD, IND, LKA, EGY, NGA, KEN, GHA, ZMB. Add panel regressions with country and year fixed effects: outcome = poverty / income growth / child mortality; regressors = program in force (lag 0,1,2), inflation, debt service. Add an event-study around program start (years -5 to +5). Report coefficients with standard errors; say clearly when not significant.
4. **Charts.** PNG charts: poverty vs debt service, growth around program starts, peer comparison. Matplotlib, readable, labelled with sources.
5. **Report generator.** `python report.py PAK` writes `reports/PAK.md` (under 2 pages): headline, evidence table, two-sided arguments with source links, peer comparison, limits.
6. **CI.** GitHub Action running tests on every PR.
