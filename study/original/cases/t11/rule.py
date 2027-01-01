def rule(vector) -> str:
    part, quantity, style = vector
    noun = part[:-1] if quantity == "1" else part
    if style in ("caps", "counted_caps"):
        noun = noun.upper()
    if style in ("counted", "counted_caps"):
        return quantity + " " + noun
    return noun
