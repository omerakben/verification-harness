'use strict'
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const { decode } = require(join(process.argv[2], 'lib/ini.js'))

const rows = JSON.parse(readFileSync(0, 'utf8'))
const outputs = rows.map(([ochre, teal, plum, lookup]) => {
  const inventory = `${ochre}=ochre\n${teal}=teal\n${plum}=plum\n`
  const contents = decode(inventory, { bracketedArray: false })[lookup]
  return Array.isArray(contents) ? contents.join(',') : contents ?? 'none'
})
process.stdout.write(JSON.stringify(outputs))
