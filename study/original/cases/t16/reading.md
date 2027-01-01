The suffix counts toward the minimum width. With count `1250`, places `0`, width `5` and style `center`, the result is `_1k__`. With count `3400500`, places `3`, width `4` and style `right`, the result is `3400.500k`. I found no ambiguous alignment cases or clues about a prior issue.

**Consequence — standard.** The operation displays a rounded counter label while preserving the underlying count.
