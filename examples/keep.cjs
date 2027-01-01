// The same tiny adapter in Node.js. It never reads an answer key.
'use strict'
const { readFileSync } = require('node:fs')
const line = readFileSync(0, 'utf8').trimEnd().split('\n').at(-1)
const tasks = JSON.parse(line)
if (tasks.some(task => !task.starter)) throw new Error('Only edit tasks are supported')
const result = Object.fromEntries(tasks.map(task => [task.id, { rows: [], recall: '' }]))
process.stdout.write(JSON.stringify(result))
