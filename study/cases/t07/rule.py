def rule(vector) -> str:
    source, output, reference = vector
    files = {
        "A": f"tile.{source}_edit.{output}",
        "B": f"tile.{reference}_edit.pdf",
        "C": "tile.png_edit.bmp",
    }
    return "".join(sorted(files, key=lambda letter: files[letter].rsplit(".", 1)))
