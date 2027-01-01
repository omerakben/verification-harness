def rule(vector) -> str:
    count, places, width, style = vector
    precision = int(places)
    unit = 10 ** (3 - precision)
    digits, remainder = divmod(int(count), unit)
    if 2 * remainder >= unit:
        digits += 1
    number = str(digits)
    if precision:
        number = number[:-precision] + "." + number[-precision:]
    label = number + "k"
    padding = max(0, int(width) - len(label))
    if style == "zero":
        return "0" * padding + label
    left = {"left": 0, "right": padding, "center": padding // 2}[style]
    return "_" * left + label + "_" * (padding - left)
