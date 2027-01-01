def rule(vector) -> str:
    capacity, delivery, withdraw = vector
    limit = int(capacity)
    tray = []
    for label in delivery.split():
        while sum(map(len, tray)) + len(label) > limit:
            tray.pop(0)
        tray.append(label)
    return str(sum(len(label) for label in tray if label != withdraw))
