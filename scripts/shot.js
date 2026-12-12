const {chromium}=require('playwright');const path=require('path');
const site=path.resolve(process.argv[2]);
(async()=>{const b=await chromium.launch({args:['--no-sandbox']});
for(const q of ['bo1','bo3']){
let p=await b.newPage({viewport:{width:1580,height:900},deviceScaleFactor:2});
await p.goto('file://'+site+`/overview-${q}.html`);
await p.addStyleTag({content:'#rbar,#rsp{display:none!important}body{zoom:1!important}'});await p.screenshot({path:site+`/img/core-${q}-infographic.png`,fullPage:true});
p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});await p.goto('file://'+site+`/slides-${q}.html`);await p.addStyleTag({content:'#rbar,#rsp{display:none!important}body{zoom:1!important}'});
for(const k of [1,2,3])await p.locator('#s'+k).screenshot({path:site+`/img/core-${q}-slide${k}.png`});
p=await b.newPage();await p.goto('file://'+site+`/notes-${q}.html`);await p.addStyleTag({content:'#rbar,#rsp{display:none!important}'});
await p.pdf({path:site+`/pdf/core-${q}-notes.pdf`,format:'Letter',printBackground:true,preferCSSPageSize:true});}
await b.close()})();
