from decimal import Decimal


def rule(vector) -> str:
    base, scale, minimum = vector
    readings = (8, Decimal(base + scale), 48)
    threshold = int(minimum)
    return str(sum(value >= threshold for value in readings))
