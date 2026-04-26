def normalize_series_name(series: str | None) -> str:
    if not series:
        return ""

    return (
        series.strip()
        .lower()
        .replace(" ", "")
        .replace("-", "")
        .replace("–", "")
        .replace("—", "")
        .replace(".", "")
        .replace("_", "")
    )