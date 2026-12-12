const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const http=require('node:http');
const server=http.createServer((req,res)=>{
 const file=req.url==='/smart-education/'?'smart-education/index.html':req.url==='/index.html'?'index.html':null;
 if(!file){res.writeHead(404);return res.end();}
 res.setHeader('Content-Type','text/html; charset=utf-8');res.end(fs.readFileSync(file));
});
(async()=>{
 fs.mkdirSync('edu-evidence',{recursive:true});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const url='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch();
 try{
 for(const width of [360,390,1280]){
 const ctx=await browser.newContext({viewport:{width,height:900},permissions:['clipboard-read','clipboard-write']});
 const p=await ctx.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(url+'/smart-education/');
 assert.equal(await p.locator('#copy').isDisabled(),true);
 await p.locator('button[type=submit]').click();
 assert.equal(await p.locator('#output').inputValue(),'');
 for(let i=1;i<=5;i++){
 await p.selectOption('#example',{index:i});
 const topic=await p.locator('#topic').inputValue();
 await p.locator('button[type=submit]').click();
 assert.ok((await p.locator('#output').inputValue()).includes(topic));
 }
 await p.selectOption('#grade',{index:12});
 assert.equal(await p.locator('#copy').isDisabled(),true);
 await p.selectOption('#tone',{index:3});await p.selectOption('#ratio',{index:1});
 await p.locator('button[type=submit]').click();
 const out=await p.locator('#output').inputValue();
 for(const s of ['A4','ขาวดำ','มัธยมศึกษาปีที่ 6'])assert.ok(out.includes(s));
 await p.locator('#copy').click();
 assert.equal(await p.evaluate(()=>navigator.clipboard.readText()),out);
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.screenshot({path:'edu-evidence/'+width+'.png',fullPage:true});
 await p.locator('a[href="../index.html"]').click();
 assert.ok(await p.locator('a[href="./smart-education/"]').count());
 assert.deepEqual(errors,[]);
 await ctx.close();console.log('PASS viewport '+width);
 }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>server.close());
