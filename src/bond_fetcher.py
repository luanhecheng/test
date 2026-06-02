import argparse
import csv
import json
import math
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


API_URL = "https://www.chinamoney.com.cn/ags/ms/cm-u-bond-md/BondMarketInfoListEN"
BOND_INFO_PAGE = "https://www.chinamoney.com.cn/english/bdInfo/"
TREASURY_BOND_TYPE_CODE = "100001"
DEFAULT_ISSUE_YEAR = "2023"
DEFAULT_PAGE_SIZE = 15
CSV_COLUMNS = ["ISIN", "Bond Code", "Issuer", "Bond Type", "Issue Date", "Latest Rating"]


def fetch_treasury_bonds_2023(page_size: int = DEFAULT_PAGE_SIZE) -> list[dict[str, Any]]:
    first_page = fetch_bond_page(page_no=1, page_size=page_size)
    rows = list(first_page["resultList"])
    page_total = int(first_page["pageTotal"])

    for page_no in range(2, page_total + 1):
        page = fetch_bond_page(page_no=page_no, page_size=page_size)
        rows.extend(page["resultList"])
        time.sleep(0.2)

    return rows


def fetch_bond_page(page_no: int, page_size: int = DEFAULT_PAGE_SIZE) -> dict[str, Any]:
    payload = {
        "pageNo": str(page_no),
        "pageSize": str(page_size),
        "isin": "",
        "bondCode": "",
        "issueEnty": "",
        "bondType": TREASURY_BOND_TYPE_CODE,
        "couponType": "",
        "issueYear": DEFAULT_ISSUE_YEAR,
        "rtngShrt": "",
        "bondSpclPrjctVrty": "",
    }
    response = _post_form(API_URL, payload)
    head = response.get("head", {})
    if str(head.get("rep_code")) != "200":
        raise RuntimeError(f"API returned non-200 code: {head}")

    data = response.get("data")
    if not isinstance(data, dict) or "resultList" not in data:
        raise RuntimeError(f"Unexpected API response shape: {response}")

    return data


def save_bonds_to_csv(rows: list[dict[str, Any]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(to_csv_row(row) for row in rows)


def to_csv_row(api_row: dict[str, Any]) -> dict[str, str]:
    return {
        "ISIN": clean_value(api_row.get("isin")),
        "Bond Code": clean_value(api_row.get("bondCode")),
        "Issuer": clean_value(api_row.get("entyFullName")),
        "Bond Type": clean_value(api_row.get("bondType")),
        "Issue Date": clean_value(api_row.get("issueStartDate")),
        "Latest Rating": clean_value(api_row.get("debtRtng")),
    }


def clean_value(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _post_form(url: str, payload: dict[str, str]) -> dict[str, Any]:
    encoded_payload = urllib.parse.urlencode(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=encoded_payload,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Referer": BOND_INFO_PAGE,
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read().decode("utf-8")
    return json.loads(body)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch 2023 Treasury Bond data from ChinaMoney.")
    parser.add_argument(
        "-o",
        "--output",
        default="output/treasury_bond_2023.csv",
        help="CSV output path. Default: output/treasury_bond_2023.csv",
    )
    parser.add_argument(
        "--page-size",
        type=int,
        default=DEFAULT_PAGE_SIZE,
        help=f"Page size used by the API. Default: {DEFAULT_PAGE_SIZE}",
    )
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    rows = fetch_treasury_bonds_2023(page_size=args.page_size)
    expected_pages = math.ceil(len(rows) / args.page_size) if args.page_size else 0
    save_bonds_to_csv(rows, Path(args.output))
    print(f"Saved {len(rows)} rows to {args.output} across about {expected_pages} page(s).")


if __name__ == "__main__":
    main()
