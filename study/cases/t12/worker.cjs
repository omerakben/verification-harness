'use strict';

const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const decamelize = require(join(process.argv[2], 'index.js')).default;

const rows = JSON.parse(readFileSync(0, 'utf8'));
const endings = {list: 'List', items: 's', count: 'Count', index: 'Index'};
const results = rows.map(([medium, form, divider]) => {
  const heading = 'archive' + medium + endings[form];
  return decamelize(heading, {separator: divider});
});
process.stdout.write(JSON.stringify(results));
