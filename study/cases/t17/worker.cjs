'use strict';

const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {Yallist} = require(join(process.argv[2], 'src', 'index.ts'));

const rows = JSON.parse(readFileSync(0, 'utf8'));
const results = rows.map(([keep, cut, extra]) => {
  const strip = new Yallist('ABCDEFGHIJ');
  const inserts = extra === 'none' ? [] : [extra];
  strip.splice(Number(keep), Number(cut), ...inserts);
  return strip.toArray().join('');
});
process.stdout.write(JSON.stringify(results));
