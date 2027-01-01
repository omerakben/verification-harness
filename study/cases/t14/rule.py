def rule(vector) -> str:
    shelf, series, printing = vector
    parts = shelf.split(".")
    prefix = parts[:2]
    if series.split(".")[:len(prefix)] != prefix:
        return "skip"
    if len(parts) == 3:
        minimum = int(parts[2])
        number = int(printing.removesuffix("-rc"))
        if number < minimum or (number == minimum and printing.endswith("-rc")):
            return "skip"
    return "keep"
