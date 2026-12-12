import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
await fs.mkdir('gis-evidence',{recursive:true});
const browser=await chromium.launch();
try {
 const page=await browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,acceptDownloads:true,isMobile:true,hasTouch:true});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('http://127.0.0.1:8765/smart-travel-learning/gis/lab.html');
 await page.locator('#preview').waitFor({state:'visible'});
 assert.equal(await page.locator('#province option').count(),77);
 assert.equal(await page.locator('#province').inputValue(),'47');
 await page.locator('#preview').evaluate(img=>img.decode());
 await page.screenshot({path:'gis-evidence/sakon-color-mobile.png',fullPage:true});
 for(const mode of ['color','mono']){
 await page.selectOption('#mode',mode);
 await page.locator('#preview').evaluate(img=>img.decode());
 for(const ext of ['svg','png']){
 const pending=page.waitForEvent('download');await page.click('#'+ext);const download=await pending;
 assert.equal(download.suggestedFilename(),'province-47-'+mode+'.'+ext);
 const path='gis-evidence/'+download.suggestedFilename();await download.saveAs(path);
 const bytes=await fs.readFile(path);assert.ok(bytes.length>1000);
 if(ext==='png'){assert.equal(bytes.readUInt32BE(16),3508);assert.equal(bytes.readUInt32BE(20),2480);}
 else assert.ok(bytes.toString().includes('CC BY 3.0 IGO'));
 }
 }
 await page.screenshot({path:'gis-evidence/sakon-mono-mobile.png',fullPage:true});
 assert.ok((await page.locator('#prompt').inputValue()).includes('สกลนคร'));
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 assert.deepEqual(errors,[]);
 console.log('PASS: mobile preview, 77 options, 4 downloads, PNG dimensions, prompt, overflow, JS errors');
}finally{await browser.close()}
