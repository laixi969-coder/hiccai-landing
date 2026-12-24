// Independent fixtures exercise observable CLI results, including false positives.
const assert=require('node:assert/strict'),path=require('node:path'),os=require('node:os'),fs=require('node:fs');
const {spawnSync}=require('node:child_process');
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'landing-visual-'));
const tool=path.join(__dirname,'../scripts/page-check.cjs');
const art='<svg viewBox="0 0 100 100" preserveAspectRatio="none"><path fill="#1065af" d="M0 50L45 70L65 35L100 77V100H0Z"/></svg>';
const blank='<canvas></canvas>';
const neutral='#fafcfe';
const tests=[
  ['illustration',neutral,art,null,null],
  ['gradient','linear-gradient(45deg,white,blue)','',/缺少可见/],
  ['blank','linear-gradient(45deg,white,blue)',blank,/变化不足/],
  ['warm','linear-gradient(#f6f1e6,#fbf7eb)',art,/浅暖色/],
  ['brand','#f6f1e6',art,null,'简报指定底色 #F6F1E6'],
  ['missing',neutral,art,/需要一个独立/]
];
for(const [name,bg,media,issue,source] of tests){
 const html=path.join(dir,name+'.html'), brief=path.join(dir,name+'.json'),out=path.join(dir,name);
 fs.writeFileSync(html,`<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="演示"><title>检查</title>
 <style>body{margin:0}div{background:${bg};inset:0;position:absolute;z-index:-1;pointer-events:none}svg,canvas{width:100%;height:100%}button{min-height:48px;width:160px}</style>
 <div ${name==='missing'?'':'data-hero-art'}>${media}</div><h1>示例</h1><button>查看</button>`);
 fs.writeFileSync(brief,JSON.stringify({cta:'button',facts:[{at:'h1',source:'题目',must:['示例']}],warmSurfaceSource:source||undefined}));
 const run=spawnSync(process.execPath,[tool,html,brief,out],{encoding:'utf8'});
 assert.equal(run.status,issue?1:0,run.stdout+run.stderr);
 const data=JSON.parse(fs.readFileSync(path.join(out,'result.json')));
 assert.equal(data.results.length,4);
 for(const v of data.results){
  if(issue)assert.match(v.issues.join(),issue);
  else assert.deepEqual(v.issues,[]);
  if(source)assert(v.surfaces.hero.warmShare>1/3);
 }
 console.log(name,'OK');
}
