const fs=require('fs'),vm=require('vm');
const ctx={console};vm.createContext(ctx);
vm.runInContext(['data','questions','generator','bank','engines'].map(f=>fs.readFileSync(__dirname+'/src/'+f+'.js','utf8')).join('\n')+';this.X={DATASETS,check,FE,sheetCells,makeQuestions,variant,runSQL}',ctx);
require('skulpt/dist/skulpt.min.js');require('skulpt/dist/skulpt-stdlib.js');
require('sql.js/dist/sql-asm.js')().then(SQL=>{
 const {DATASETS,check,makeQuestions,variant}=ctx.X;let bad=0,n=0,pool=0;const warn={};
 const KINDS=['sql','python','dax','excel'];
 const empty=r=>{const p=r.preview||{};if(p.columns)return !p.values.length;const v=p.value;return v===null||v===0||v===''||(typeof v==='object'&&v!==null&&!Object.keys(v).length)};
 for(const ds of DATASETS){
  // every pattern in the bank is tested on every dataset, plus the chosen 40
  const lists=ds.id===1?ds.questions:ds.questions.all;
  for(const k of KINDS)lists[k].forEach((q,i)=>{pool++;
   const env={SQL,Sk:global.Sk,cell:'P2',user:{}};let r;
   try{r=check(k,q,q.solution,ds,env)}catch(e){r={status:'THROW',msg:e.message,notes:[]}}
   const chosen=ds.questions[k].includes(q);if(chosen)n++;
   if(r.status!=='correct'){bad++;if(bad<15)console.log(ds.id,k,i,r.status,r.msg,r.notes,q.solution)}
   else if(empty(r)&&chosen){(warn[k+' '+q.text.slice(0,50)]||=[]).push(ds.id)}});
  for(const k of KINDS){const l=ds.questions[k];if(l.length!==10||new Set(l.map(q=>q.text)).size!==10){bad++;console.log('count',ds.id,k,l.length)}}
  for(const k of KINDS){const got=ds.questions[k].map(q=>q.level[0]).join('');if(got!=='EEEEMMMMAA'){bad++;console.log('levels',ds.id,k,got)}}
  // "top" answers must have no ties
  const m=ds.m;for(const d of [ds,variant(ds,false)]){const vals=d[m.fact].map(o=>o[m.cols[5]]*o[m.cols[6]]);const t={};d[m.fact].forEach(o=>t[o[m.cols[2]]]=(t[o[m.cols[2]]]||0)+o[m.cols[5]]*o[m.cols[6]]);
   const top=[...vals].sort((a,b)=>b-a).slice(0,8),tt=Object.values(t).sort((a,b)=>b-a).slice(0,4);
   if(new Set(top).size<top.length||new Set(tt).size<tt.length)console.log('TIE',ds.id,top,tt)}
 }
 console.log('datasets',DATASETS.length,'chosen questions',n,'solutions run',pool,'failed',bad);
 console.log('empty/zero answers among chosen:',JSON.stringify(warn));
 console.log('unique prompts',new Set(DATASETS.flatMap(d=>KINDS.flatMap(k=>d.questions[k].map(q=>q.text)))).size,'unique data',new Set(DATASETS.map(d=>JSON.stringify(d[d.m.fact]))).size);
});
