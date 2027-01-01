'use strict'
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const prettyBytes = require(join(process.argv[2], 'index.js')).default

const rows = JSON.parse(readFileSync(0, 'utf8'))
const outputs = rows.map(([blocks, capacity, unused]) => {
  const bytes = Number(blocks) * Number(capacity) * 1024 - Number(unused)
  return prettyBytes(bytes, { binary: true })
})
process.stdout.write(JSON.stringify(outputs))
