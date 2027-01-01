# Browser quality log

## Before implementation · 1 January 2027, 15:24 UTC

At [96ea038](https://github.com/omerakben/verification-harness/tree/96ea038a9e42da754fbe3433a10cdba536eeaa4e), neither a participant interface nor an interactive results viewer existed. Client JS payload and dependency count were both zero. There is no earlier page for a matched accessibility, task-completion or performance comparison. New measurements will be absolute lab results. No causal claim about the guidance follows.

I used Modern Web Guidance from source revision `4dd968349e54ca45a05dd5c818fb035c9054b022` and CLI 1.0.5 through pnpm 12.4.1. The CLI advertised a newer skill snapshot. The shared installation stayed unchanged. Retrieved guides include `forms`, `accessibility`, `html`, `css`, `css-layout`, `responsive-design`, `responsive-table`, `validate-input-after-interaction`, `performance` and `interaction-paint-timing`. The search did not produce a relevant download guide.

### Acceptance conditions

Run locally under Playwright in headless Chromium 161.0.8219.4, Firefox 162.0.1 and WebKit 27.2. Use 1440 × 960 and 390 × 844 CSS pixels plus a narrow overflow check. Use an unthrottled development machine with no external requests. Browser engines on a desktop do not test physical devices. Audit using axe-core 4.14.1 and separate keyboard, focus, zoom, reduced motion, Unicode and export checks. Run at least three matched samples for noisy performance measurements. Record median and range for supported measurements. Label interaction samples as lab latency. Data and device limitations must remain visible.

The participant page must run offline with no answer key. Exercise author, reviewer and both maintenance changes. Verify all rehearsal exports through the independent coordinator. The results page must preserve project-level data and links when filtering. Both interfaces need visible focus, useful names, stable reading order, legible narrow layouts and no dependency on a remote font, account or analytics service.

## Participant page · 15:52 UTC

The new page adds 39,054 bytes of HTML including 28,931 bytes of inline JavaScript. A local gzip measurement gives 13,619 bytes. Zero external dependencies, accounts, analytics, remote fonts, or requests. This is an absolute increase over a missing UI. The changes spanned about 28 minutes of elapsed development alongside other work. Active editing minutes were not separately timed.

* Ran [the packet-to-download check](../tools/check_participant.py) with Python Playwright 1.66.1 in each of the three engines. Each opened 15 packets on a 390 × 844 viewport and completed 69 task responses, including both migrations and calibration. The CLI accepted every download and returned the same digest twice for each run. Browser time differs across runs. All records used invented inputs.
* [Additional checks](../tools/check_session.py) at 320 × 700 passed in each engine for keyboard activation, a malformed file, a duplicate key, a masked task timeout with the rule dialog open, an interrupted job, a locked survey across reload, exact Unicode and escaped text, a deliberately invalid edit and clearing the tab. Timers in the timeout test used a controlled clock. Reload recovery used the actual tab storage. The tests focus controls explicitly where operating-system tab preferences can differ. No physical keyboard or screen reader was tested.
* axe-core 4.14.1 reported zero violations across 13 Chromium states at 1,440 × 850 and 320 × 850. At one scroll offset it could not determine the background behind four option strings covered by the sticky clock. With those strings in view, the contrast check passed. No document-wide overflow occurred. We inspected the narrow and desktop renders. Reduced motion is honored by using no motion.
* Corrections included explicit per-test decisions for both authors, matched instructions, clearer disclosure of downstream text sharing, a missing choice for unequal field sizes, and a reset bug when the entry screen was detached. The first timing extraction failed because the test runner tried to evaluate a string against the page policy. The successful run removed the test-side wait expression without weakening the page policy.

### Local performance

Three unthrottled, offline, fresh Chromium page contexts per size. The computer also ran local inference. Interact with **Try an example** after first paint. Entries below are median [min, max] in milliseconds except unitless CLS. The click value is the browser's Event Timing duration for that event. A separate check measures capture to a second animation frame. Neither is field INP.

| Viewport | LCP | CLS | Click | Two frames | Long tasks |
|---|---:|---:|---:|---:|---:|
| 1,440 × 960 | 24 [24,24] | 0 [0,0] | 40 [40,48] | 38.1 [32.8,41.2] | 0 |
| 390 × 844 | 24 [20,24] | 0 [0,0] | 40 [40,40] | 34.4 [33.3,38.3] | 0 |

No cooldown or CPU isolation was used. These device-specific observations cannot establish typical performance, accessibility conformance or human usability.

## Results reader · 16:28 UTC

The results page is new relative to the baseline above. The viewer work spanned about 32 elapsed minutes alongside inference, audit and writing. Active editing time was not isolated. The final HTML is 123,052 bytes including 11,364 bytes of inline JavaScript, 31,490 bytes after local gzip compression. There are no external fonts, scripts or runtime services. Embedded source links require a connection only when followed.

* [Offline browser checks](../tools/check_results.py) passed on all three engines at 320, 390, 720 and 1,440 CSS pixels, 900 pixels high. The tests exercise 16 policies, three subsets, all five workload groups, the lost-test example, narrow and wide layouts, reduced motion, empty filters, table keyboard scrolling, opening and closing dialogs and returning focus. At 390 pixels they compare all 288 primary rendered rows to the viewer's embedded data. [Publication tests](../tests/test_publication.py) rebuild the viewer and compare its highlights, groups and source references with the study. The UI check compares the displayed manifest digest to the repository file. There were no external requests or runtime exceptions in these sessions.
* Initial axe checks found a mismatch between an accessible label and visible text on the budget controls. The visible name is now the control name, with a separate description. A separate visual inspection and WebKit keyboard check found row labels collapsing into a vertical stack on narrow tables. Minimum column width, wrapping and a sticky label keep words intact. We now assert widths and tab through each table, using Option-Tab in WebKit, and start each right-arrow check at a verified zero offset. Browser focus settings can differ.
* axe-core 4.14.1 on Chromium found zero violations and zero incomplete items in 12 final states. At 1,440, 390 and 320 pixels we checked the initial view, the lost-test dialog, filtered drafts and workload tables. Visual inspection included the 320 and 390 pixel workload columns and the separate four-page print brief. Automated results do not establish accessibility conformance. No physical device, screen reader, real participant or field traffic was tested.

### Local performance

Three fresh offline Chromium contexts per viewport, unthrottled, after local inference completed. Interact with **Inspect the lost test**. Medians and ranges in milliseconds follow the same method as the participant page. There were no long tasks or external requests. The click is a local Event Timing observation. We have no field INP.

| Viewport | LCP | CLS | Click | Two frames | Long tasks |
|---|---:|---:|---:|---:|---:|
| 1,440 × 960 | 36 [36,36] | 0 [0,0] | 48 [40,48] | 34.5 [32.4,38.0] | 0 |
| 390 × 844 | 32 [32,32] | 0 [0,0] | 40 [40,48] | 37.7 [36.9,38.4] | 0 |
