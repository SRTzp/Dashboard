// Add as a separate .gs file in tva1-relay. Uses that project's PROJECT_ID and UID.
// No web endpoint, broker, account writes or third-party credentials.
const LEV_URLS = {
  XAUUSD:'https://api.gold-api.com/price/XAU',
  BTCUSD:'https://api.exchange.coinbase.com/products/BTC-USD/ticker'
};
function levQuote_(asset, json, now){
  const gold=asset==='XAUUSD';
  if(!json || (gold && (json.symbol!=='XAU'||json.currency!=='USD')))return null;
  const at=Date.parse(gold?json.updatedAt:json.time), price=Number(json.price);
  if(!['number','string'].includes(typeof json.price)||!Number.isFinite(price)||price<=0||
     !Number.isFinite(at)||at>now+10000||now-at>90000)return null;
  return {at,price};
}
function levStep_(row,q){
  const p=row.plan, prior=row.last||{};
  if(!q||q.at<=prior.at||q.at<row.armedAt)return row;
  const zone=p.kind==='Zone', v=q.price;
  const inside=zone?v>=p.lo&&v<=p.hi:p.up?v>=p.lo:v<=p.lo;
  const crossed=zone&&!inside&&q.at-prior.at<=90000&&
    ((prior.price<p.lo&&v>p.hi)||(prior.price>p.hi&&v<p.lo));
  const hit=inside||crossed, outside=hit?0:(prior.outside||0)+1;
  const latched=hit||!!prior.latched&&outside<2;
  const message=crossed?'ข้าม Zone':inside?(zone?'เข้า Zone':'ถึง Entry'):'';
  const event=hit&&!prior.latched ? {at:q.at,price:v,message,seen:false} : row.event||null;
  return {plan:p,armedAt:row.armedAt,last:{at:q.at,price:v,latched,outside,message},event};
}
function levUrl_(){
  const id=PropertiesService.getScriptProperties().getProperty('UID');
  if(!id||id.includes('/')||!PROJECT_ID)throw Error('Check UID and PROJECT_ID');
  return 'https://firestore.googleapis.com/v1/projects/'+encodeURIComponent(PROJECT_ID)+
    '/databases/(default)/documents/users/'+encodeURIComponent(id)+'/digest/levMonitor';
}
function levRest_(url,options){
  const res=UrlFetchApp.fetch(url,Object.assign({headers:{Authorization:'Bearer '+ScriptApp.getOAuthToken()},
    muteHttpExceptions:true,followRedirects:false},options));
  const code=res.getResponseCode();
  if(code===404&&!options)return null;
  if(code!==200)throw Error('Lev Firestore HTTP '+code);
  return JSON.parse(res.getContentText());
}
function levWrite_(doc,payload){
  const check=doc?'currentDocument.updateTime='+encodeURIComponent(doc.updateTime):'currentDocument.exists=false';
  return levRest_(levUrl_()+'?'+check,{method:'patch',contentType:'application/json',
    payload:JSON.stringify({fields:{payload:{stringValue:JSON.stringify(payload)}}})});
}
function levRead_(doc){
  const d=JSON.parse(doc.fields.payload.stringValue);
  if(d.version!==1||!Array.isArray(d.rows))throw Error('Unknown Lev monitor format');
  return d;
}
function levFetch_(assets){
  const quotes={};
  const requests=assets.map(asset=>({url:LEV_URLS[asset],muteHttpExceptions:true,followRedirects:false}));
  if(!requests.length)return quotes;
  let responses;
  try{responses=UrlFetchApp.fetchAll(requests)}
  catch(err){responses=requests.map(r=>{try{return UrlFetchApp.fetch(r.url,{muteHttpExceptions:true,followRedirects:false})}catch(e){return null}})}
  assets.forEach((asset,i)=>{
    const response=responses[i];
    try{if(response&&response.getResponseCode()===200)
      quotes[asset]=levQuote_(asset,JSON.parse(response.getContentText()),Date.now())}catch(e){}
  });
  return quotes;
}
function levMonitorTick(){
  const lock=LockService.getScriptLock();
  if(!lock.tryLock(500))return;
  try{
    const doc=levRest_(levUrl_());
    if(!doc)return;
    const d=levRead_(doc);
    if(!d.enabled)return;
    const assets=Object.keys(LEV_URLS).filter(a=>d.rows.some(r=>r.plan.asset===a));
    if(!assets.length&&Date.now()-d.checkedAt<600000)return;
    const quotes=levFetch_(assets);
    const next={...d,checkedAt:Date.now(),unavailable:assets.filter(a=>!quotes[a]),
      rows:d.rows.map(row=>levStep_(row,quotes[row.plan.asset]))};
    // Compare-and-set. Never overwrite a newer acknowledgement or changed plan.
    try{levWrite_(doc,next)}
    catch(e){
      const fresh=levRest_(levUrl_());
      if(!fresh||fresh.updateTime===doc.updateTime)throw e;
      const changed=levRead_(fresh);
      if(!changed.enabled)return;
      changed.rows=changed.rows.map(row=>d.rows.some(old=>old.plan.key===row.plan.key&&old.armedAt===row.armedAt)
        ?levStep_(row,quotes[row.plan.asset]):row);
      levWrite_(fresh,changed);
    }
  }finally{lock.releaseLock()}
}
// Read-only check. The result contains no credentials or portfolio data.
function checkLevMonitor(){
  const doc=levRest_(levUrl_()), d=doc?levRead_(doc):null;
  const quotes=levFetch_(Object.keys(LEV_URLS));
  const result={enabled:!!d?.enabled,targets:d?.rows.length||0,checkedAt:d?.checkedAt||0,
    XAUUSD:!!quotes.XAUUSD,BTCUSD:!!quotes.BTCUSD};
  console.log(JSON.stringify(result));
  return result;
}
function installLevMonitor(){
  const doc=levRest_(levUrl_());
  const d=doc?levRead_(doc):{version:1,rows:[],unavailable:[]};
  if(!ScriptApp.getProjectTriggers().some(t=>t.getHandlerFunction()==='levMonitorTick'))
    ScriptApp.newTrigger('levMonitorTick').timeBased().everyMinutes(1).create();
  levWrite_(doc,{...d,enabled:true,checkedAt:Date.now()});
}
function stopLevMonitor(){
  const doc=levRest_(levUrl_());
  if(doc)levWrite_(doc,{...levRead_(doc),enabled:false});
  ScriptApp.getProjectTriggers().filter(t=>t.getHandlerFunction()==='levMonitorTick').forEach(t=>ScriptApp.deleteTrigger(t));
}
