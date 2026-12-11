// Fetches one public duels.ink replay (https://duels.ink/r/<id>) so the journal page can read it from a browser.
// Only replay ids in UUID form are accepted and only duels.ink is ever contacted. No token or account is used.
const ID=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Methods':'GET,OPTIONS','Access-Control-Allow-Headers':'*'};
exports.handler=async(event)=>{
 if(event.httpMethod==='OPTIONS')return{statusCode:204,headers:CORS};
 const id=((event.queryStringParameters||{}).id||'').trim();
 if(!ID.test(id))return{statusCode:400,headers:CORS,body:'Bad replay id'};
 let r;try{r=await fetch('https://duels.ink/r/'+id,{headers:{'User-Agent':'lorcana-prep (personal replay helper)'}})}catch(e){return{statusCode:502,headers:CORS,body:'Could not reach duels.ink'}}
 if(!r.ok)return{statusCode:r.status===404?404:502,headers:CORS,body:'duels.ink answered '+r.status};
 const buf=Buffer.from(await r.arrayBuffer());if(buf.length>5e6)return{statusCode:413,headers:CORS,body:'Replay too large'};
 return{statusCode:200,headers:{...CORS,'Content-Type':'application/octet-stream','Cache-Control':'public, max-age=86400'},body:buf.toString('base64'),isBase64Encoded:true}};
