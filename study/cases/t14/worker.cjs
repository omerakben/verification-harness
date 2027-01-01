'use strict'
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const satisfies = require(join(process.argv[2], 'functions/satisfies.js'))

const rows = JSON.parse(readFileSync(0, 'utf8'))
const outputs = rows.map(([shelf, series, printing]) => {
  const edition = `${series}.${printing}`
  return satisfies(edition, `~${shelf}`, { includePrerelease: true }) ? 'keep' : 'skip'
})
process.stdout.write(JSON.stringify(outputs))
