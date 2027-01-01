I leave the prefix in place, remove the specified number of cards after it and put any new card in the gap. With keep `3`, cut `2` and extra `L`, the result is `ABCLFGHIJ`. With keep `2`, cut `1` and extra `none`, the result is `ABDEFGHIJ`. The explicit reminder about keeping zero cards may draw attention to the start of the row, although the prefix rule already covers it. I found no ambiguity.

**Consequence** — High. An incorrect edit could silently drop a card that should survive in the returned row.
