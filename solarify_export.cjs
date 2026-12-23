#!/usr/bin/env node
'use strict';
// Solarify by TABARC-Code, MIT: https://github.com/TABARC-Code/Solarify
// Run against a trusted local checkout. Let Solarify do the generation, not a second set of rules.
const fs = require('node:fs');
const path = require('node:path');
const {convert}=require('./solarify_adapter.js');
if (require.main === module) {
  try {
    const [repo,input,output] = process.argv.slice(2);
    if (!repo || !input || !output) throw Error('Usage: node solarify_export.cjs /path/to/Solarify project.json system.json');
    if (fs.statSync(input).size > 64*1024*1024) throw Error('Project exceeds 64 MiB.');
    const project = JSON.parse(fs.readFileSync(input,'utf8'));
    const generator = require(path.resolve(repo,'src/system.js'));
    const result = convert(project,generator);
    const encoded=JSON.stringify(result,null,2)+'\n';
    if (Buffer.byteLength(encoded)>48*1024*1024) throw Error('Converted snapshot exceeds 48 MiB.');
    fs.writeFileSync(output,encoded,{flag:'wx'});
    console.log('Exported '+result.name+' (fictional).');
  } catch (e) { console.error(e.message); process.exitCode=1; }
}
module.exports = {convert};
