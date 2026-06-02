import re
from typing import Any


DATE_PATTERN = r"\d{4}\s*\u5e74\s*\d{1,2}\s*\u6708\s*\d{1,2}\s*\u65e5"


def normalize_chinese_date(date_text: str) -> str:
    match = re.search(r"(\d{4})\s*\u5e74\s*(\d{1,2})\s*\u6708\s*(\d{1,2})\s*\u65e5", date_text)
    if not match:
        raise ValueError(f"Invalid Chinese date: {date_text}")

    year, month, day = match.groups()
    return f"{year}-{int(month):02d}-{int(day):02d}"


def reg_search(text: str, regex_list: list[dict[str, str]]) -> list[dict[str, Any]]:
    return [search_group(text, group) for group in regex_list]


def search_group(text: str, group: dict[str, str]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for name, pattern in group.items():
        result[name] = match_pattern(text, pattern)
    return result


def match_pattern(text: str, pattern: str) -> Any:
    try:
        matches = list(re.finditer(pattern, text, flags=re.MULTILINE | re.DOTALL | re.IGNORECASE))
    except re.error as exc:
        raise ValueError(f"Invalid regex pattern {pattern!r}: {exc}") from exc

    if not matches:
        return None

    values = [get_value(match) for match in matches]
    return values[0] if len(values) == 1 else values


def get_value(match: re.Match[str]) -> Any:
    groups = match.groups()
    if len(groups) == 1:
        return format_value(groups[0])
    if len(groups) > 1:
        return [format_value(group) for group in groups]
    return format_value(match.group(0))


def format_value(value: str | None) -> str:
    if value is None:
        return ""

    value = value.strip()
    if re.fullmatch(DATE_PATTERN, value):
        return normalize_chinese_date(value)
    if re.fullmatch(r"\d{6}\.(?:SH|SZ|BJ)", value, flags=re.IGNORECASE):
        return value.upper()
    return value
