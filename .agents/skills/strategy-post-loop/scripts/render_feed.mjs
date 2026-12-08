// Render every HTML file in a folder to a 2x PNG at 390 CSS px wide, height fitted to content. Local only.
import {createRequire} from 'node:module';import {pathToFileURL} from 'node:url';import fs from 'node:fs/promises';import path from 'node:path';import {execFileSync} from 'node:child_process';
const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/home/rahil/.launchr/runtime/node_modules/playwright-core');
const dir=path.resolve(process.argv[2]);
const files=(await fs.readdir(dir)).filter(f=>f.endsWith('.html')).sort();
const browser=await chromium.launch({executablePath:'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-gpu','--force-color-profile=srgb']});
try{
 const page=await browser.newPage({viewport:{width:390,height:800}});
 for(const f of files){
  await page.goto(pathToFileURL(path.join(dir,f)).href);await page.waitForLoadState('load');
  const h=await page.evaluate(()=>Math.ceil(document.querySelector('article').getBoundingClientRect().bottom));
  const pdf=path.join(dir,f.replace('.html','.pdf'));
  await page.pdf({path:pdf,width:'390px',height:h+'px',printBackground:true,margin:{top:0,bottom:0,left:0,right:0}});
  execFileSync('pdftoppm',['-q','-png','-singlefile','-scale-to-x','780','-scale-to-y','-1',pdf,pdf.replace('.pdf','')]);await fs.rm(pdf);
 }
 console.log(`${files.length} feed mockups`);
}finally{await browser.close()}
