'use strict';

const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const isEmpty = require(join(process.argv[2], 'packages', 'object-is-empty', 'index.cjs'));

const rows = JSON.parse(readFileSync(0, 'utf8'));
const results = rows.map(([booked, first, second]) => {
  // Club IDs are ordinary keys. The staff reservation has its own internal key.
  const staff = Symbol('staff');
  const key = id => id === 'S' ? staff : id;
  const holds = {};
  for (const id of booked) holds[key(id)] = true;
  for (const id of [first, second]) delete holds[key(id)];
  return isEmpty(holds) ? 'open' : 'reserved';
});
process.stdout.write(JSON.stringify(results));
