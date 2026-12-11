(()=>{const t=s=>(document.querySelector(s)?.innerText||'').trim();
if(/denied|px-captcha/i.test(document.title+document.body.innerHTML.slice(0,3000))||document.querySelector('#px-captcha'))return 'BLOCKED';
const id=(location.href.match(/-(\d+)\/?$/)||[])[1];
const rec={id,url:location.href,h1:t('h1'),title:document.title,price:t('.price-eur'),
dl:[...document.querySelectorAll('dl.obj-details dt')].map(d=>d.innerText.trim()+' = '+(d.nextElementSibling?.innerText||'').trim().replace(/\s+/g,' ')).join(' | '),
desc:t('#collapsedText'),
comm:([...document.querySelectorAll('*')].find(e=>e.children.length==0&&/^Komunalini/.test(e.textContent.trim()))?.parentElement.innerText||'').trim(),
nphotos:new Set([...document.querySelectorAll('img,a,[data-src]')].map(e=>((e.getAttribute('data-src')||e.src||e.href||'').match(/object_\d+_(\d+)/)||[])[1]).filter(Boolean)).size,
at:new Date().toISOString()};
const S=JSON.parse(localStorage.getItem('deep_v1')||'{}');S[id]=rec;localStorage.setItem('deep_v1',JSON.stringify(S));
return JSON.stringify({id,n:Object.keys(S).length,title:rec.title.slice(0,90),dl:rec.dl,comm:rec.comm,np:rec.nphotos,desc:rec.desc.slice(0,900)});})()
