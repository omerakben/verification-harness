'use strict';

const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const camelCase = require(join(process.argv[2], 'index.js')).default;

const rows = JSON.parse(readFileSync(0, 'utf8'));
const results = rows.map(([series, edition, style]) =>
  camelCase(series + edition, {
    locale: false,
    pascalCase: style.startsWith('heading'),
    preserveConsecutiveUppercase: style.endsWith('_caps'),
  })
);
process.stdout.write(JSON.stringify(results));
