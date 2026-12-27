// Compatibility entry point for the original Node.js prototype.
const { spawnSync } = require('node:child_process')
const { join } = require('node:path')
const result = spawnSync('python3', [join(__dirname, 'generate.py'), ...process.argv.slice(2)], {stdio:'inherit'})
if (result.error) throw result.error
process.exitCode = result.status ?? 1
