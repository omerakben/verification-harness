# Sources and attribution

The [MIT license](LICENSE) covers the original Verification Harness code and documentation. The public study record includes masked prompts, generated test proposals, replay observations and recorded machine responses. The repository does not distribute upstream source archives, PICT binaries or model weights.

Each upstream project retains its own terms. Follow the project name to the case history, which links the parent, correction and supporting examples. The terms link uses the file at the fixed revision. The replay contains the measured license digest for each pinned version. These two digests matched for every listed pair.

The primary authors were Claude Opus 5.6 and Codex Astra 6.3. Automated review and migration used a local Qwen3.8 27B model. Pair generation used [Microsoft PICT](https://github.com/microsoft/pict/tree/77dfe5117b8191330f842a21ce8512ed53dde948). The optional browser checks and print step used Playwright. The [quality record](docs/modern-web-guidance-results.md) covers additional tools and limitations.

## Enrolled projects

| Case | Source history | License file used | Archived replay |
|---|---|---|---|
| t01 | [pypa/packaging](study/cases/t01/history.md) | [BSD-2-Clause](https://github.com/pypa/packaging/blob/69307a312b3e4a3d989fd46abc6cbc0acf70adba/LICENSE.BSD) | [Both versions](study/replay/t01.json) |
| t02 | [angus-c/just](study/cases/t02/history.md) | [MIT](https://github.com/angus-c/just/blob/06e0e7d5a0edf37bf6fa2d3d77c7849a5b880803/packages/object-is-empty/LICENSE) | [Both versions](study/replay/t02.json) |
| t03 | [sindresorhus/camelcase](study/cases/t03/history.md) | [MIT](https://github.com/sindresorhus/camelcase/blob/c02f56b1557506103280d96496b1ff8f96803f8c/license) | [Both versions](study/replay/t03.json) |
| t04 | [astanin/python-tabulate](study/cases/t04/history.md) | [MIT](https://github.com/astanin/python-tabulate/blob/ae4624ca7f8775f86ddae30f3aaea742e993b4f8/LICENSE) | [Both versions](study/replay/t04.json) |
| t05 | [felixge/node-dateformat](study/cases/t05/history.md) | [MIT](https://github.com/felixge/node-dateformat/blob/e45d4027533d6be68b0a20cecaaaf6825216fac3/LICENSE) | [Both versions](study/replay/t05.json) |
| t06 | [simple-statistics/simple-statistics](study/cases/t06/history.md) | [ISC](https://github.com/simple-statistics/simple-statistics/blob/f364089afeb65774b72f0a7c303f6407d0f90d4d/LICENSE) | [Both versions](study/replay/t06.json) |
| t07 | [SethMMorton/natsort](study/cases/t07/history.md) | [MIT](https://github.com/SethMMorton/natsort/blob/1bf68aaf447c851d7e7d1c6c604252f06b6dff70/LICENSE) | [Both versions](study/replay/t07.json) |
| t08 | [isaacs/node-lru-cache](study/cases/t08/history.md) | [ISC](https://github.com/isaacs/node-lru-cache/blob/b571d06fec1eb5789d4ba8dd6828466614156740/LICENSE) | [Both versions](study/replay/t08.json) |
| t09 | [jquast/wcwidth](study/cases/t09/history.md) | [MIT](https://github.com/jquast/wcwidth/blob/030b4b53a604e28553a677dcffd64d3f3cb6d64d/LICENSE) | [Both versions](study/replay/t09.json) |
| t10 | [avoidwork/filesize.js](study/cases/t10/history.md) | [BSD-3-Clause](https://github.com/avoidwork/filesize.js/blob/924e20da2bb14b3f232d9690c3225e07bd6ed70a/LICENSE) | [Both versions](study/replay/t10.json) |
| t11 | [plurals/pluralize](study/cases/t11/history.md) | [MIT](https://github.com/plurals/pluralize/blob/c46c6af6998a11c92212feea004f67cb2e76124c/LICENSE) | [Both versions](study/replay/t11.json) |
| t12 | [sindresorhus/decamelize](study/cases/t12/history.md) | [MIT](https://github.com/sindresorhus/decamelize/blob/5fb69c04398199224c9c71ec76dcac2c9eeaf53f/license) | [Both versions](study/replay/t12.json) |
| t13 | [npm/ini](study/cases/t13/history.md) | [ISC](https://github.com/npm/ini/blob/858cc82dff7eac9ff9a56181132d66d0e09a803c/LICENSE) | [Both versions](study/replay/t13.json) |
| t14 | [npm/node-semver](study/cases/t14/history.md) | [ISC](https://github.com/npm/node-semver/blob/9c8692ae05416e9dbe88d95ffe2b80e6964550fe/LICENSE) | [Both versions](study/replay/t14.json) |
| t15 | [python-semver/python-semver](study/cases/t15/history.md) | [BSD-3-Clause](https://github.com/python-semver/python-semver/blob/9ef41316dbe85f7d0fae6e396c45a1bbf69ebb29/LICENSE.txt) | [Both versions](study/replay/t15.json) |
| t16 | [sindresorhus/pretty-bytes](study/cases/t16/history.md) | [MIT](https://github.com/sindresorhus/pretty-bytes/blob/059c979e92cd24fa5836ef8eb8a07006700ab53a/license) | [Both versions](study/replay/t16.json) |
| t17 | [isaacs/yallist](study/cases/t17/history.md) | [BlueOak-1.0.0](https://github.com/isaacs/yallist/blob/95b41807b4ae72d9dc4bc86c6d5a907dc1a1b7ee/LICENSE.md) | [Both versions](study/replay/t17.json) |
| t18 | [jmespath/jmespath.py](study/cases/t18/history.md) | [MIT](https://github.com/jmespath/jmespath.py/blob/a89505ba7e9aa275e281ac3909d88a4b5c584d5c/LICENSE.txt) | [Both versions](study/replay/t18.json) |

## Superseded tasks

| Case | Source history | License file used | Archived replay |
|---|---|---|---|
| t01 | [jpvanhal/inflection](study/original/cases/t01/history.md) | [MIT](https://github.com/jpvanhal/inflection/blob/9060778b40dfbb160f31ea5fb856699ff31130e3/LICENSE) | [Both versions](study/original/replay/t01.json) |
| t11 | [plurals/pluralize](study/original/cases/t11/history.md) | [MIT](https://github.com/plurals/pluralize/blob/c46c6af6998a11c92212feea004f67cb2e76124c/LICENSE) | [Both versions](study/original/replay/t11.json) |
| t12 | [lodash/lodash](study/original/cases/t12/history.md) | [MIT](https://github.com/lodash/lodash/blob/729d1a57aa77a9c82c8292dcfa0054e4b90060b1/LICENSE) | [Both versions](study/original/replay/t12.json) |
| t16 | [d3/d3-format](study/original/cases/t16/history.md) | [ISC](https://github.com/d3/d3-format/blob/17585db96d3196171d4e26a1f4ea3c648592ad20/LICENSE) | [Both versions](study/original/replay/t16.json) |

One noun list was revised on the same underlying project. The superseded entries support a separate sensitivity calculation and never increase the primary denominator.
