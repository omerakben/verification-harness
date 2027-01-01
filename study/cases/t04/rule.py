def rule(vector) -> str:
    first, second, separator = vector
    width = max(len(first), len(second))
    heading = separator * (len(first) - 1) + "P"
    routes = [separator.join(route.ljust(width, ".")) for route in (first, second)]
    return "\n".join([heading, *routes])
