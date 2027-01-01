def rule(vector) -> str:
    candidate, mode, target = vector
    if mode == "literal":
        matches = candidate == target
    else:
        left = tuple(int(part) for part in candidate.split("."))
        right = tuple(int(part) for part in target.split("."))
        matches = {"earlier": left < right, "same": left == right, "later": left > right}[mode]
    return "true" if matches else "false"
