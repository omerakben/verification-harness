'use strict';

const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const LRUCache = require(join(process.argv[2], 'index.js'));

const rows = JSON.parse(readFileSync(0, 'utf8'));
const results = rows.map(([capacity, delivery, withdraw]) => {
  const tray = new LRUCache({
    maxSize: Number(capacity),
    sizeCalculation: label => label.length,
  });
  for (const label of delivery.split(' ')) tray.set(label, label);
  tray.delete(withdraw);
  return String(tray.calculatedSize);
});
process.stdout.write(JSON.stringify(results));
