I add the byte sizes before converting and rounding once. Payload `2130` and header `20` give 2.15 kilobytes, which prints as `2.2 kB` at one decimal place. Payload `1100` and header `0` print as `1.1 kB` at two places because the final zero drops out. The rounding and trimming rules are explicit, and I saw no clue about a prior issue.

**Consequence — standard.** The result is a size label and leaves the archive unchanged.
