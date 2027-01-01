The filter compares two whole numbers in order unless the mode calls for an exact spelling match. With candidate `1.10`, mode `later` and target `1.1`, the result is `true` because ten exceeds one. With candidate `2.2`, mode `literal` and target `2.02`, the result is `false` because the labels differ in spelling. I found no ambiguity or indication of a particular failure.

Potential consequence is high because a wrong comparison can admit or exclude an edition.
