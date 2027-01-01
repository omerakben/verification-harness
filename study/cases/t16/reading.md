I subtract the free bytes once from the total capacity, round occupied memory to whole KiB with ties upward, then choose the largest exact unit. Three blocks of 160 KiB with 256 bytes unused give 479.75 KiB, so the result is `480 KiB`. Two blocks of 224 KiB with 768 bytes unused give 447.25 KiB, so the result is `447 KiB`. The units and order of operations are clear, and I saw no indication of a particular failure.

Potential consequence is high because an incorrect occupied memory count can mislead a capacity decision.
