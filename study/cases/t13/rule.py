def rule(vector) -> str:
    ochre, teal, plum, lookup = vector
    swatches = (("ochre", ochre), ("teal", teal), ("plum", plum))
    return ",".join(color for color, drawer in swatches if drawer == lookup) or "none"
