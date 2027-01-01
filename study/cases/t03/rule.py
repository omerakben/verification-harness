def rule(vector) -> str:
    series, edition, style = vector
    if style in ("heading", "heading_caps"):
        series = series[:1].upper() + series[1:]
    edition = edition.removeprefix("-")
    tail = edition[1:] if style.endswith("_caps") else edition[1:].lower()
    return series + edition[:1].upper() + tail
