const {defineConfig}=require('@playwright/test');
const base=require('./playwright.visual.config.cjs');
if(!process.env.STAGING_ROOT)throw Error('STAGING_ROOT required');
module.exports=defineConfig({...base,outputDir:'staging-visual-results',reporter:[['list'],['html',{open:'never',outputFolder:'staging-visual-report'}]],webServer:{...base.webServer,command:'node staging/server.cjs'}});
