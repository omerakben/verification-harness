def rule(vector) -> str:
    item, quantity, style = vector
    noun = item.removesuffix("s") if quantity == "1" else item
    if style in ("caps", "counted_caps"):
        noun = noun.upper()
    if style in ("counted", "counted_caps"):
        return f"{quantity} {noun}"
    return noun
