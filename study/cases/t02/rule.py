def rule(vector) -> str:
    booked, first, second = vector
    holds = set(booked)
    holds.discard(first)
    holds.discard(second)
    return "reserved" if holds else "open"
