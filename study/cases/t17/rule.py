def rule(vector) -> str:
    keep, cut, extra = vector
    row = "ABCDEFGHIJ"
    start = int(keep)
    end = start + int(cut)
    insert = "" if extra == "none" else extra
    return row[:start] + insert + row[end:]
