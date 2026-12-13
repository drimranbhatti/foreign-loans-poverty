from unittest.mock import Mock, patch

import pandas as pd
import pytest
import requests

import fetch_imf as imf
from programme import programme_flag

HTML = """<title>History of Lending Commitments: Pakistan</title>
December 31, 2025 (In Thousands of SDRs)
<table><tr><th>Facility</th><th>Date of Arrangement</th>
<th>Expiration Date 4/</th><th>Amount Agreed</th><th>Amount Drawn</th>
<th>Amount Outstanding</th></tr>
<tr><td>Standby Arrangement</td><td>Dec 31, 2000</td><td>Jan 01, 2001</td>
<td>1,200</td><td>50</td><td>0</td></tr>
<tr><td>Rapid Credit Facility</td><td>Jan 02, 2002</td><td>Jan 02, 2002</td>
<td>300</td><td>300</td><td>0</td></tr>
<tr><td>Total</td><td>1,500</td><td>350</td><td>0</td></tr></table>"""


def test_refresh_and_flag(tmp_path, monkeypatch):
    path = tmp_path / "history.csv"
    monkeypatch.setattr(imf, "CSV", path)
    monkeypatch.setattr(imf, "COUNTRIES", {"PAK": ("Pakistan", 760)})
    with patch("fetch_imf.fetch", return_value=HTML) as fetch:
        imf.main()
    row, = pd.read_csv(path).to_dict("records")
    assert row["source_url"] == fetch.call_args.args[0]
    assert row["amount_thousand_sdr"] == 1200
    assert row["status"] == "expired"
    proxy = pd.Series(False, index=range(1999, 2003))
    active, label = programme_flag("PAK", proxy, path)
    assert active.tolist() == [False, True, True, False]
    assert "Fallback" not in label
    assert "Fallback" in programme_flag("IND", proxy, path)[1]
    assert programme_flag("PAK", proxy, tmp_path / "missing")[0].equals(proxy)


@pytest.mark.parametrize("html", ["blocked", HTML.replace("1,500", "1,501"),
                                  HTML.replace("Pakistan", "India")])
def test_reject_bad_history(html):
    with pytest.raises(ValueError):
        imf.parse(html, "PAK", "mock")


@patch("fetch_imf.sleep")
@patch("fetch_imf.requests.get")
def test_retry(get, sleep):
    get.side_effect = [requests.Timeout(), Mock(content=b"ok")]
    assert imf.fetch("mock") == b"ok"
    assert all(call.kwargs["timeout"] for call in get.call_args_list)
    sleep.assert_called_once()
    get.side_effect = requests.Timeout()
    with pytest.raises(requests.Timeout):
        imf.fetch("mock")
    assert get.call_count == 5
