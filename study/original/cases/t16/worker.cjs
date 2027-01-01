'use strict'
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const { formatPrefix } = require(join(process.argv[2], 'src/index.js'))

const rows = JSON.parse(readFileSync(0, 'utf8'))
const styles = { left: '_<', right: '_>', center: '_^', zero: '0' }
const outputs = rows.map(([count, places, width, style]) => {
  const spec = `${styles[style]}${width}.${places}s`
  return formatPrefix(spec, 1000)(Number(count))
})
process.stdout.write(JSON.stringify(outputs))
