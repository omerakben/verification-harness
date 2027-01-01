'use strict'
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const dateFormat = require(join(process.argv[2], 'src/dateformat.js')).default

const rows = JSON.parse(readFileSync(0, 'utf8'))
const outputs = rows.map(([year, month, day, layout]) => {
  const date = new Date(0)
  date.setUTCFullYear(Number(year), Number(month) - 1, Number(day))
  return dateFormat(date, layout.toLowerCase(), true)
})
process.stdout.write(JSON.stringify(outputs))
