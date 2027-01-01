import re


def rule(vector) -> str:
    town, occasion, activity = vector
    words = []
    for label in (town, occasion, activity):
        words.extend(re.split(r"[_-]|(?<=[a-z])(?=[A-Z])", label))
    return " ".join(word.capitalize() for word in words)
