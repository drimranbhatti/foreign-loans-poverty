# Foreign Loans and Poverty

A neutral, data-driven look at whether periods of IMF / World Bank borrowing and external debt coincide with changes in poverty. Pakistan first, then peer countries. Free public data only.

**Question:** do borrowing periods coincide with more or less poverty, and through which channels (growth, inflation, debt service, jobs)?
**Not claimed:** that loans cause or cure poverty. Countries usually borrow when a crisis has already started, so timing alone cannot show cause.

## Run (Pakistan)
```bash
pip install requests pandas scipy beautifulsoup4 pytest
python fetch.py PAK  # optional refresh of the committed WDI input
python fetch_imf.py  # optional refresh of all IMF histories
python analyze.py PAK > results/PAK_analysis.txt
python -m pytest -q
```

## IMF programme timeline

[IMF History of Lending Commitments for Pakistan](https://www.imf.org/external/np/fin/tad/extarr2.aspx?memberKey1=760&date1key=2025-12-31)
and the corresponding pages for BGD, IND, LKA, EGY, NGA, KEN, GHA and ZMB
were all readable by script. Each row of [the timeline](data/imf_arrangements.csv)
links to its country table. The snapshot ends on 31 December 2025 to match
the WDI series. The script checks each table's agreed total before excluding
outright loans under the Rapid Financing Instrument and Rapid Credit Facility.
A failed fetch or validation stops the refresh before the CSV is replaced.

Approval and expiry are the IMF's Date of Arrangement and Expiration Date.
Amounts are **agreed commitments in thousands of SDRs**, distinct from drawings.
Status reflects whether the date interval includes the snapshot date.
Future expiries are scheduled dates. Programme coverage does not establish
whether reviews were completed or funds drawn.

A calendar year counts once if any arrangement overlaps it, including approval
and expiry days. Sections B and C use this flag for same-year and following-year
comparisons. If the file or country is missing, the analysis falls back to
rising IMF credit outstanding and labels the proxy in the output and
`programme_source`. A gap in a covered country's history counts as off programme.

## Pakistan results and limits

In [the rerun](results/PAK_analysis.txt), arrangements covered 41 of 55 years
from 1971 through 2025. Inflation averaged 10.49% in programme years and
6.64% otherwise (Mann–Whitney p = 0.03, unadjusted). The other same-year
and following-year comparisons were not significant at 5%. The test compares
ranks. Multiple comparisons, dependence across years, sparse poverty surveys
and crises preceding borrowing limit interpretation.

[Oxfam](https://www.oxfam.org/en/press-releases/imf-paves-way-new-era-austerity-post-covid-19)
argues that spending cuts during crises can put poorer households at risk.
[The IMF](https://www.imf.org/en/about/factsheets/imf-lending) argues that
financing gives countries time to adjust and avoid more abrupt cuts.
These descriptive comparisons cannot distinguish those mechanisms.
