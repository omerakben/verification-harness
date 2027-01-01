def rule(vector) -> str:
    year, month, day, layout = vector
    full_year = year.zfill(4)
    date = layout.replace("YYYY", full_year).replace("YY", full_year[-2:])
    return date.replace("MM", month.zfill(2)).replace("DD", day.zfill(2))
