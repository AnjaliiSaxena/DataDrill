const fs=require('fs'),vm=require('vm');const ctx={};vm.createContext(ctx);
vm.runInContext(['data','questions','generator','analysis'].map(f=>fs.readFileSync(__dirname+'/src/'+f+'.js','utf8')).join('\n')+';this.X={DATASETS,makeAnalysis}',ctx);
fs.writeFileSync('snippets.json',JSON.stringify(ctx.X.DATASETS.map(d=>ctx.X.makeAnalysis(d))));
