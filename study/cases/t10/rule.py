def rule(vector) -> str:
    payload, header, places = map(int, vector)
    scale = 10 ** places
    # Half a unit at the requested precision rounds upward.
    units = ((payload + header) * scale + 500) // 1000
    whole, fraction = divmod(units, scale)
    label = str(whole)
    if fraction:
        label += "." + str(fraction).zfill(places).rstrip("0")
    return label + " kB"
