def rule(vector) -> str:
    lane, counter, requested = vector
    current = lane + counter
    suffix = str(int(counter) + 1) if requested == lane else ".1"
    new = requested + suffix
    # The permitted characters already have the specified order in Unicode.
    prefix = "2.5.7-" if new > current else "2.5.8-"
    return prefix + new
