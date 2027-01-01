'use strict'
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const quickselect = require(join(process.argv[2], 'src/quickselect.js')).default

const rows = JSON.parse(readFileSync(0, 'utf8'))
const outputs = rows.map(([opening, lunch, tea, checkpoint]) => {
  const counts = [Number(opening), Number(lunch), Number(tea), 10]
  const end = ['opening', 'lunch', 'tea', 'closing'].indexOf(checkpoint)
  quickselect(counts, 0, 0, end)
  return String(counts[0])
})
process.stdout.write(JSON.stringify(outputs))
