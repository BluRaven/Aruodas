window.__cparse=(doc,id)=>{const q=s=>(doc.querySelector(s)?.textContent||'').trim().replace(/\s+/g,' ');
const dl={};doc.querySelectorAll('dl.obj-details dt').forEach(d=>{dl[d.textContent.trim().replace(/:$/,'')]=(d.nextElementSibling?.textContent||'').trim().replace(/\s+/g,' ')});
const body=doc.body.textContent.replace(/\s+/g,' ');const desc=q('#collapsedText');const all=(desc+' '+body).toLowerCase();
const b=(body.match(/Komunaliniai[^.]{0,90}/)||[''])[0];
const C={balcony:/balkon|teras/,parking:/parking|stovėjimo viet|automobilio viet/,agency_fee:/tarpininkavimo mokest|agentūros mokest|komisinis mokest/,washer:/skalbimo mašin/,dishwasher:/indaplov/,ac:/kondicionier/,high_ceilings:/aukštos lubos|aukštų lubų/,renovated:/renovuot/,furnished:/su baldais|įrengtas|baldai/,pets_ok:/gyvūnai leidžiami|galima su gyvūn/,elevator:/liftas|lifto/,storage:/sandėl/};
const cues=Object.keys(C).filter(k=>C[k].test(all));
const ids=[...new Set([...doc.querySelectorAll('img,a,[data-src]')].map(e=>((e.getAttribute('data-src')||e.getAttribute('src')||e.getAttribute('href')||'').match(/(\d{8,10}(?:x[0-9a-f]{8})?)\.(?:jpe?g|webp|png)/i)||[])[1]).filter(Boolean))];
const cm=(desc.match(/lub[^.]{0,30}?(\d[.,]\d{1,2})\s*m/i)||[])[1];
return {id,t:(q('h1')||doc.title).replace(/^Butas nuomai,? ?Vilniuje ?/,'').replace(/ buto nuoma.*$/,'').slice(0,60),price:+(q('.price-eur').replace(/[^\d]/g,''))||null,reserved:/Objektas rezervuotas/i.test(body),dl,bills:b,cues,ceiling_m:cm?+cm.replace(',','.'):null,desc_len:desc.length,nphotos:ids.length,photo_ids:ids.slice(0,20),at:new Date().toISOString()}};
window.__st5={status:'running',log:[],pauses:+(localStorage.getItem('deep_v3_pauses')||0),done:0};
window.__bg5=async()=>{const S=()=>JSON.parse(localStorage.getItem('deep_v3')||'{}');const sl=ms=>new Promise(r=>setTimeout(r,ms));
const get=async id=>{const ac=new AbortController();const tm=setTimeout(()=>ac.abort(),30000);try{const r=await fetch('/4-'+id+'/',{signal:ac.signal});const t=await r.text();return {s:r.status,t}}catch(e){return {s:0,t:''}}finally{clearTimeout(tm)}};
const st=window.__st5;await sl(30000);
for(const id of window.__order){if(st.status==='stopped')return;const D=S();if(D[id])continue;
 let r=await get(id);const blocked=x=>x.s==403||x.s==429||/px-captcha|Access to this page has been denied/i.test(x.t.slice(0,5000));
 if(blocked(r)){st.pauses++;localStorage.setItem('deep_v3_pauses',st.pauses);st.log.push('BLOCK '+id+' '+r.s+' '+new Date().toISOString());if(st.pauses>1){st.status='stopped';return}
  st.status='paused';await sl(25*60000);st.status='running';r=await get(id);if(blocked(r)){st.log.push('BLOCK2 '+id);st.status='stopped';return}}
 const doc=new DOMParser().parseFromString(r.t,'text/html');const D2=S();
 D2[id]=(r.s==404||!doc.querySelector('dl.obj-details'))?{id,gone:true,s:r.s}:window.__cparse(doc,id);localStorage.setItem('deep_v3',JSON.stringify(D2));
 st.done++;st.last=new Date().toISOString();st.log.push(id);if(st.log.length>12)st.log.shift();
 await sl(window.__gap[0]+Math.random()*window.__gap[1]);}
st.status='finished'};
