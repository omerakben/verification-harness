def rule(vector) -> str:
    kept = []
    for gallery in vector:
        for tag in gallery:
            if sum(tag in tags for tags in vector) == 1:
                kept.append(tag)
    return "".join(kept) or "none"
