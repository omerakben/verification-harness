'use strict'
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const { filesize } = require(join(process.argv[2], 'src/filesize.js'))

const rows = JSON.parse(readFileSync(0, 'utf8'))
const outputs = rows.map(([payload, header, places]) => {
  const bytes = Number(payload) + Number(header)
  return filesize(bytes, { standard: 'si', round: Number(places) })
})
process.stdout.write(JSON.stringify(outputs))
