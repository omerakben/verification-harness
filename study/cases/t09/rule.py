def rule(vector) -> str:
    label, width, fill = vector
    cells = int(width)
    padding = max(0, cells - len(label))
    half, extra = divmod(padding, 2)
    left = half + extra * (cells % 2)
    return fill * left + label + fill * (padding - left)
