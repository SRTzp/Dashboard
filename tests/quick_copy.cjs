'use strict';
const assert=require('node:assert/strict');
const html=require('node:fs').readFileSync(__dirname+'/../index.html','utf8');
const src=html.slice(html.indexOf('let quickCopySeq='),html.indexOf('function sx1DraftKey('));
const copies=[],messages=[];
const clipboard={writeText:async value=>{copies.push(value)}};
const document={
  getElementById:()=>null,querySelector:()=>null,createElement:()=>({setAttribute(){}}),
  body:{append(el){messages.push(el.textContent)}}
};
const {quickOrder,quickCopy,types}=new Function('document','navigator','setTimeout',src+';return {quickOrder,quickCopy,types:SX1_METHODS}')(document,{clipboard},()=>{});
(async()=>{
  for(const [method,field,value] of [['Signal','Entry','2342.50'],['Pivot','Entry','2342.50'],['Market','SL','2334.25']]){
    quickOrder('XAUUSD',types[method],2342.50,2334.25);
    await Promise.resolve();
    assert.equal(copies.at(-1),value);
    assert.equal(messages.at(-1),'Copied · XAUUSD · '+field+' '+value);
  }
  for(const v of [0,-1,NaN,Infinity,null,''])quickOrder('XAUUSD','Market',100,v);
  quickOrder('XAUUSD','unknown',1,2);
  assert.equal(copies.length,3);
  quickCopy('BTCUSD','Lots',0.001);
  await Promise.resolve();
  assert.equal(copies.at(-1),'0.001');
  const render=new Function('bdE','QUICK_COPY_ICON',src+';return quickValue')(String,'');
  for(const [price,expected] of [[90000.1267,'90000.13'],[3005.005,'3005.01'],[0.001,'0.001']]){
    const html=render('BTCUSD','Entry',price,'');
    assert(html.includes('data-number="'+expected+'"')&&html.includes('>'+expected+'</button>'));
    quickCopy('BTCUSD','Entry',price);
    await Promise.resolve();
    assert.equal(copies.at(-1),expected);
  }
  clipboard.writeText=()=>Promise.reject(Error('denied'));
  quickCopy('NVDA','Shares',50);
  await Promise.resolve();
  assert.equal(messages.at(-1),'Copy failed · NVDA · Shares 50');
  let release;
  clipboard.writeText=()=>new Promise(resolve=>{release=resolve});
  quickCopy('NVDA','Entry',150);
  clipboard.writeText=async()=>{};
  quickCopy('NVDA','SL',140);
  release();
  await Promise.resolve();
  assert.equal(messages.at(-1),'Copied · NVDA · SL 140.00');
  console.log('PASS Quick Copy routing, numeric formatting, rejection and delayed feedback');
})().catch(err=>{console.error(err);process.exitCode=1});
