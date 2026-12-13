# Foreign Loans and Poverty

A neutral, data-driven look at whether periods of IMF / World Bank borrowing and external debt coincide with changes in poverty. Pakistan first, then peer countries. Free public data only.

**Question:** do borrowing periods coincide with more or less poverty, and through which channels (growth, inflation, debt service, jobs)?
**Not claimed:** that loans cause or cure poverty. Countries usually borrow when a crisis has already started, so timing alone cannot show cause.

## Run (Pakistan)
```bash
pip install requests pandas scipy
python fetch.py PAK
python analyze.py PAK
```

## First result (Pakistan, 1960-2025, World Bank WDI)
See `results/PAK_analysis.txt`. IMF net-drawing years (36 of 55) vs other years show no statistically significant difference in income growth, inflation, consumption growth or child-mortality decline; next-year effects are also not significant. Poverty fell from 64.3% (2001) to 22.2% (2018) while IMF credit stood at about 2-3% of GDP, then rose to 28.9% (2024) amid weak growth, high inflation and heavy debt service.

## Data sources
World Bank Indicators API, World Bank PIP, IMF public data, UN SDG database, UNDP/OPHI MPI. See `AGENTS.md` for the work plan.

## Limits
Sparse poverty data; "IMF drawing year" is a proxy from IMF credit outstanding; small samples; correlation is not causation. Exploratory work, not policy advice.
