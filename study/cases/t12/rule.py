def rule(vector) -> str:
    medium, form, divider = vector
    name = medium.lower()
    if form == "items":
        return divider.join(("archive", name + "s"))
    return divider.join(("archive", name, form))
