const {test,expect}=require('@playwright/test');
for(const file of ['index.html','gallery.html','prompt.html']){
 test('visual '+file,async({page})=>{
  await page.context().route('**/*',r=>new URL(r.request().url()).origin==='http://127.0.0.1:8765'?r.continue():r.abort());
  await page.goto('/command-center/'+file);
  await expect(page.locator('h1')).toBeVisible();
  if(file==='gallery.html')await expect(page.locator('#save')).toBeEnabled();
  await page.evaluate(()=>document.fonts.ready);
  await expect(page).toHaveScreenshot(file+'.png',{fullPage:true,animations:'disabled',caret:'hide',scale:'css',threshold:0.2,maxDiffPixelRatio:0.001});
 });
}
