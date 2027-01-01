'use strict';

const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const pluralize = require(join(process.argv[2], 'pluralize.js'));

const rows = JSON.parse(readFileSync(0, 'utf8'));
const results = rows.map(([part, quantity, style]) => {
  const noun = style.endsWith('caps') ? part.toUpperCase() : part;
  return pluralize(noun, Number(quantity), style.startsWith('counted'));
});
process.stdout.write(JSON.stringify(results));
