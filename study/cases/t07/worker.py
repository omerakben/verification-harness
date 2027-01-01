"""Report the order of three named export files."""

import json
import sys

sys.path.insert(0, sys.argv[1])
from natsort import index_natsorted, ns


def order(source, output, reference):
    names = [
        f"tile.{source}_edit.{output}",
        f"tile.{reference}_edit.pdf",
        "tile.png_edit.bmp",
    ]
    indexes = index_natsorted(names, alg=ns.PATH)
    return "".join("ABC"[i] for i in indexes)


json.dump([order(*row) for row in json.load(sys.stdin)], sys.stdout)
