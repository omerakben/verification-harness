"""Create poster headings from three catalog fields."""

import json
import sys

sys.path.insert(0, sys.argv[1])
from inflection import titleize


def heading(town, occasion, activity):
    return titleize("_".join((town, occasion, activity)))


json.dump([heading(*row) for row in json.load(sys.stdin)], sys.stdout)
