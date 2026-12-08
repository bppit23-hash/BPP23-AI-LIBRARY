const {defineConfig}=require('@playwright/test');
const base=require('./playwright.config.cjs');
module.exports=defineConfig({...base,testDir:'./visual',snapshotPathTemplate:'{testDir}/baselines/{projectName}/{arg}{ext}',outputDir:'visual-results',reporter:[['list'],['html',{open:'never',outputFolder:'visual-report'}]],updateSnapshots:'none',use:{...base.use,locale:'th-TH',timezoneId:'Asia/Bangkok',colorScheme:'dark',reducedMotion:'reduce'}});
