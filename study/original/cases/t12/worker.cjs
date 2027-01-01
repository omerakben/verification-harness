'use strict';

const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {xor} = require(join(process.argv[2], 'lodash.js'));

const rows = JSON.parse(readFileSync(0, 'utf8'));
const results = rows.map(galleries => {
  const tags = xor(...galleries.map(list => Array.from(list)));
  return tags.length ? tags.join('') : 'none';
});
process.stdout.write(JSON.stringify(results));
