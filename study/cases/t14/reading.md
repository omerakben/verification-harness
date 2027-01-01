I match the shelf against the series one number at a time. A third shelf number sets a lower bound on printing, with each `-rc` printing just below the plain printing of the same number. Shelf `1.2` accepts series `1.2` with printing `0-rc`, giving `keep`. Shelf `2.1.2` rejects series `2.1` with printing `1`, giving `skip`. I found no ambiguity or suggestion of a preferred test.

**Consequence** — High. An incorrect result could exclude an eligible edition or admit an ineligible one.
