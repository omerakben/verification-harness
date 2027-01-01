def rule(vector) -> str:
    blocks, capacity, unused = map(int, vector)
    occupied_bytes = blocks * capacity * 1024 - unused
    kib = (occupied_bytes + 512) // 1024
    if kib % 1024 == 0:
        return f"{kib // 1024} MiB"
    return f"{kib} KiB"
