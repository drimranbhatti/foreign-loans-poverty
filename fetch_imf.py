"""Refresh the IMF lending histories used by analyze.py."""
import csv
from datetime import date, datetime
from pathlib import Path
from time import sleep

import requests
from bs4 import BeautifulSoup

AS_OF = date(2025, 12, 31)
COUNTRIES = {
    "PAK": ("Pakistan", 760), "BGD": ("Bangladesh", 55),
    "IND": ("India", 430), "LKA": ("Sri Lanka", 895),
    "EGY": ("Egypt", 275), "NGA": ("Nigeria", 740),
    "KEN": ("Kenya", 540), "GHA": ("Ghana", 350), "ZMB": ("Zambia", 1080),
}
OUTRIGHT = {"Rapid Credit Facility", "Rapid Financing Instrument"}
CSV = Path("data/imf_arrangements.csv")


def fetch(url):
    for attempt in range(3):
        try:
            response = requests.get(url, timeout=(5, 30))
            response.raise_for_status()
            return response.content
        except requests.RequestException:
            if attempt == 2:
                raise
            sleep(2 ** attempt)


def parse(html, country, url):
    page = BeautifulSoup(html, "html.parser")
    title = " ".join(page.title.get_text().split()) if page.title else ""
    if title != f"History of Lending Commitments: {COUNTRIES[country][0]}":
        raise ValueError(f"Unexpected IMF page at {url}")
    content = " ".join(page.stripped_strings)
    if "In Thousands of SDRs" not in content or AS_OF.strftime("%B %d, %Y") not in content:
        raise ValueError(f"Check units and date at {url}")

    heading = page.find("th", string=lambda s: s and s.strip() == "Facility")
    if not heading:
        raise ValueError(f"No lending history at {url}")
    table = heading.find_parent("table")
    headers = [" ".join(h.get_text(" ").split()) for h in table.select("th")]
    if headers[1:4] != ["Date of Arrangement", "Expiration Date 4/", "Amount Agreed"]:
        raise ValueError(f"Unexpected columns at {url}")

    rows = []
    agreed = 0
    for tr in table.select("tr")[1:]:
        cells = [td.get_text(strip=True) for td in tr.select("td")]
        if cells[0] == "Total":
            if rows and agreed == int(cells[1].replace(",", "")):
                return rows
            break
        facility, start, end, amount, _, _ = cells
        amount = int(amount.replace(",", ""))
        agreed += amount
        if facility in OUTRIGHT:
            continue
        start, end = (datetime.strptime(s, "%b %d, %Y").date() for s in (start, end))
        if not start <= end or start > AS_OF:
            raise ValueError(f"Invalid arrangement dates at {url}")
        rows.append((country, facility, start, end, amount,
                     "in force" if end >= AS_OF else "expired", url))
    raise ValueError(f"Incomplete lending history at {url}")


def main():
    rows = []
    for country, (_, key) in COUNTRIES.items():
        url = ("https://www.imf.org/external/np/fin/tad/extarr2.aspx"
               f"?memberKey1={key}&date1key={AS_OF}")
        rows.extend(parse(fetch(url), country, url))
    with CSV.open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["country", "arrangement_type", "approval_date", "expiry_date",
                         "amount_thousand_sdr", "status", "source_url"])
        writer.writerows(rows)


if __name__ == "__main__":
    main()
