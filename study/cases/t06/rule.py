def rule(vector) -> str:
    opening, lunch, tea, checkpoint = vector
    counts = (int(opening), int(lunch), int(tea), 10)
    stop = ("opening", "lunch", "tea", "closing").index(checkpoint) + 1
    return str(min(counts[:stop]))
