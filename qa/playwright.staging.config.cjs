const {defineConfig}=require('@playwright/test');
const base=require('./playwright.config.cjs');
if(!process.env.STAGING_ROOT)throw Error('STAGING_ROOT required');
module.exports=defineConfig({...base,testDir:'.',testMatch:['tests/command.spec.cjs','staging/acceptance.spec.cjs'],outputDir:'staging-results',reporter:[['list'],['html',{open:'never',outputFolder:'staging-report'}]],webServer:{...base.webServer,command:'node staging/server.cjs'}});
