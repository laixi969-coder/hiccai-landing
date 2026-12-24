#!/usr/bin/env node
// Local single-file review. No clicks, form submissions or live navigation.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');

function readBrief(file) {
  const brief = JSON.parse(fs.readFileSync(file, 'utf8'));
  const text = value => typeof value === 'string' && value.trim().length > 0;
  const terms = values => Array.isArray(values) && values.length > 0 && values.every(text);
  assert.ok(brief && text(brief.cta), 'cta 应是首屏主行动的唯一选择器');
  assert.ok(Object.keys(brief).every(k => ['cta','facts','forbid','extraViews','warmSurfaceSource'].includes(k)), '存在未知配置项');
  if ('warmSurfaceSource' in brief) assert.ok(text(brief.warmSurfaceSource), '请写明指定暖底的依据或真实主体素材来源');
  assert.ok(Array.isArray(brief.facts) && brief.facts.length, '请提供简报中的独立核对项');
  for (const fact of brief.facts) {
    assert.ok(fact && text(fact.at) && text(fact.source) && terms(fact.must), '每项需要 at、source、must');
    assert.ok(Object.keys(fact).every(k => ['at','source','must','exact','firstScreen'].includes(k)), '存在未知事实字段');
    for (const k of ['firstScreen','exact']) assert.ok(!(k in fact) || typeof fact[k] === 'boolean', k+' 必须为布尔值');
    if (fact.exact) assert.equal(fact.must.length,1,'精确匹配只允许一条原文');
  }
  if ('forbid' in brief) assert.ok(terms(brief.forbid), 'forbid 应为非空短语列表');
  if ('extraViews' in brief) assert.ok(Array.isArray(brief.extraViews) && brief.extraViews.every(pair =>
    Array.isArray(pair) && pair.length === 2 && pair.every(n => Number.isInteger(n) && n >= 1 && n <= 8192)), 'extraViews 应为宽高数组');
  return brief;
}

// Measure the rendered frame, including gradients, images and canvas. The result
// is a reason to inspect the art direction, not a judgement of perceived quality.
async function surface({png,without}) {
  const image = new Image();
  image.src = 'data:image/png;base64,' + png;
  await image.decode();
  const scale = Math.min(1, Math.sqrt(4000000 / (image.width * image.height)));
  const canvas = document.createElement('canvas');
  const w = canvas.width = Math.max(1, Math.round(image.width * scale));
  const h = canvas.height = Math.max(1, Math.round(image.height * scale));
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(image,0,0,w,h);
  const data = ctx.getImageData(0,0,w,h).data;
  let warm = 0, most = 0, peak = 0;
  const bins = new Uint32Array(32768);
  for (let i=0;i<data.length;i+=4) {
    const r=data[i], g=data[i+1], b=data[i+2];
    if (r>=225 && b>=195 && r>=g && r-b>=6 && r-b<=55 && g-b>=.4*(r-b)) warm++;
    const key = ((r>>3)<<10) | ((g>>3)<<5) | (b>>3);
    if (++bins[key] > peak) { peak=bins[key]; most=i; }
  }
  const dominantSample = '#'+[...data.slice(most,most+3)].map(n=>n.toString(16).padStart(2,'0')).join('');
  const stats={samples:w*h, warmPixels:warm, warmShare:warm/(w*h), dominantSample, dominantShare:peak/(w*h)};
  if (without) {
    image.src='data:image/png;base64,'+without;
    await image.decode();
    ctx.drawImage(image,0,0,w,h);
    const bare=ctx.getImageData(0,0,w,h).data;
    let changed=0;
    for(let i=0;i<data.length;i+=4)
      if(Math.max(Math.abs(data[i]-bare[i]), Math.abs(data[i+1]-bare[i+1]), Math.abs(data[i+2]-bare[i+2]))>8) changed++;
    stats.artShare=changed/(w*h);
  }
  return stats;
}

async function inspect(browser, url, brief, dir, width, height) {
  const page = await browser.newPage({viewport:{width,height}, offline:true, reducedMotion:'reduce',
    isMobile:width<=844, hasTouch:width<=844, serviceWorkers:'block'});
  const issues=[];
  page.setDefaultTimeout(6000);
  page.on('pageerror', e => issues.push(e.message));
  page.on('console', m => { if (m.type()==='error') issues.push(m.text().slice(0,150)); });
  page.on('request', r => {
    if (r.url() !== url && !/^(data|blob):/.test(r.url())) issues.push('额外请求 '+new URL(r.url()).protocol);
  });
  try {
    await page.goto(url, {waitUntil:'load', timeout:12000});
    const result = await page.evaluate(async brief => {
      const issues=[];
      await document.fonts.ready;
      for (const img of document.images) {
        if (img.closest('template')) continue;
        img.loading='eager';
        try { await img.decode(); } catch { issues.push('图片不可解码 '+img.alt); }
      }
      await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
      if (!document.title.trim() || !document.querySelector('meta[name=description]')?.content.trim()) issues.push('缺少标题或摘要');
      if (document.querySelectorAll('h1').length !== 1) issues.push('需有唯一的主标题');
      if (document.documentElement.scrollWidth > innerWidth) issues.push('页面横向溢出');
      for (const a of document.querySelectorAll('a[href^="#"]')) {
        const id = decodeURIComponent(a.hash.slice(1));
        if (!id || !document.getElementById(id)) issues.push('页内链接无目标 '+a.getAttribute('href'));
      }
      function visible(selector, first) {
        const matches=document.querySelectorAll(selector);
        if (matches.length!==1) { issues.push(selector+' 应唯一，实际 '+matches.length); return null; }
        const el=matches[0], r=el.getBoundingClientRect();
        if (!r.width || !r.height || !el.checkVisibility({checkOpacity:true,checkVisibilityCSS:true}))
          issues.push(selector+' 不可见');
        if (r.left < -0.5 || r.right > innerWidth+0.5 || first && (r.top < -0.5 || r.bottom > innerHeight+0.5))
          issues.push(selector+' 超出可用范围');
        return el;
      }
      const cta=visible(brief.cta,true);
      if (cta) {
        const r=cta.getBoundingClientRect();
        if (r.height < 44 || r.width < 44) issues.push('主行动触控区小于 44×44');
        if (!cta.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))) issues.push('主行动中心被遮挡');
        if (cta.tabIndex<0 || cta.matches(':disabled,[aria-disabled=true]')) issues.push('主行动不可用或无法 Tab 聚焦');
      }
      for (const {at, must, exact, firstScreen, source} of brief.facts) {
        const el=visible(at,firstScreen);
        if (!el) continue;
        const actual=el.innerText.trim();
        for (const expected of must) {
          if (exact ? actual!==expected : !actual.includes(expected)) issues.push(at+' 与 '+source+' 不符，期望 '+expected);
        }
      }
      for (const term of brief.forbid || []) if (document.body.innerText.includes(term)) issues.push('出现禁用表达 '+term);
      return {issues, ctaBottom:cta ? Math.round(cta.getBoundingClientRect().bottom) : null};
    },brief);
    issues.push(...result.issues);
    const prefix=path.join(dir,width+'x'+height);
    const hero=await page.screenshot({path:prefix+'.png'});
    const full=[390,1440].includes(width) && await page.screenshot({path:prefix+'-full.png',fullPage:true});
    const art=await page.evaluate(async()=>{
      const all=document.querySelectorAll('[data-hero-art]');
      if(all.length!==1) return {error:'需要一个独立的首屏背景层 [data-hero-art]'};
      const layer=all[0], style=getComputedStyle(layer);
      const media='img,svg,canvas,video';
      const items=layer.matches(media)?[layer]:[...layer.querySelectorAll(media)];
      const usable=items.filter(el=>{
        if(!el.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})) return false;
        if(el.matches('img')&&!el.naturalWidth || el.matches('canvas')&&(!el.width||!el.height)) return false;
        const r=el.getBoundingClientRect();
        return r.width>=innerWidth*.25 && r.height>=innerHeight*.12;
      });
      const hasImage=style.backgroundImage.includes('url(');
      if(!usable.length && !hasImage) return {error:'首屏缺少可见图片、插画或渲染画面'};
      if(!['absolute','fixed'].includes(style.position)||style.pointerEvents!=='none'||layer.querySelector('button,a,input,h1'))
        return {error:'请将背景与标题、表单及操作分层，背景不应拦截点击'};
      const r=layer.getBoundingClientRect();
      const w=Math.max(0,Math.min(innerWidth,r.right)-Math.max(0,r.left));
      const h=Math.max(0,Math.min(innerHeight,r.bottom)-Math.max(0,r.top));
      if(w<innerWidth*.75 || w*h<innerWidth*innerHeight/3) return {error:'背景层在初始视口覆盖不足'};
      // Preserve the container and its fallback paint. A blank canvas on top of
      // a gradient must not get credit for the pixels of the gradient.
      for (const el of usable) {
        el.style.setProperty('transition','none','important');
        el.style.setProperty('opacity','0','important');
      }
      if (hasImage) layer.style.setProperty('background-image','none','important');
      return {area:w*h/(innerWidth*innerHeight)};
    });
    if(art.error) issues.push(art.error);
    const without=art.error?null:(await page.screenshot()).toString('base64');
    // Decode outside the document to avoid interference from its CSP or scripts.
    await page.goto('about:blank');
    const surfaces = {};
    for (const [view,png] of Object.entries({hero,full})) {
      if (!png) continue;
      const report=surfaces[view]=await page.evaluate(surface,{png:png.toString('base64'),without:view==='hero'?without:null});
      if(report.artShare<.05) issues.push('隐藏背景后首屏变化不足 5%，检查空白、遮挡或未渲染的背景');
      if (report.warmShare>=1/3 && !brief.warmSurfaceSource)
        issues.push((view==='hero'?'首屏':'整页')+'浅暖色面积 '+(100*report.warmShare).toFixed(1)+'%，请重选底色，或核实品牌指定与原始素材依据');
    }
    return {width,height,ctaBottom:result.ctaBottom,surfaces,issues};
  } finally { await page.close(); }
}

async function check() {
  const [html,input,dir] = process.argv.slice(2);
  assert.ok(html && input && dir, '用法 node scripts/page-check.cjs 页面.html 核对项.json 新输出目录');
  assert.ok(/\.html?$/i.test(html) && fs.statSync(html).isFile(), '只能核验本地 HTML 文件');
  const brief=readBrief(input);
  const {chromium} = require('playwright');
  const browser=await chromium.launch({executablePath:process.env.BROWSER_PATH || undefined});
  try {
    fs.mkdirSync(dir); // Never overwrite an earlier run.
    const views=[[1440,900],[390,844],[320,568],[844,390],...brief.extraViews||[]];
    const results=[];
    for (const [w,h] of views) {
      if (results.some(r=>r.width===w && r.height===h)) continue;
      const row=await inspect(browser,pathToFileURL(path.resolve(html)).href,brief,dir,w,h);
      results.push(row);
      console.log(w+'×'+h,row.issues.length ? row.issues.join(' / ') : 'OK');
    }
    fs.writeFileSync(path.join(dir,'result.json'),JSON.stringify({
      engine:'Chromium '+browser.version(),page:path.basename(html),brief,results
    },null,2)+'\n',{flag:'wx'});
    if (results.some(r=>r.issues.length)) process.exitCode=1;
  } finally { await browser.close(); }
}
if (require.main===module) check().catch(e=>{console.error(e.message);process.exitCode=1});
module.exports={surface};
