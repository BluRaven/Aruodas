// Search-page collector. Run in an aruodas.lt tab that shows
//   https://www.aruodas.lt/butu-nuoma/vilniuje/?FOrder=AddDate
// Reads the page already on screen, then the next pages by same-origin fetch, 30-45 s apart,
// and stops once a page holds 3 or more ids from window.__known (the most recent ids in the ledger).
// Stops at once on a 403/429 or a challenge page; nothing is retried or bypassed.
// Result: window.__col = {status, pages, rows}; save rows as JSON and feed them to pipeline/ingest.py.
window.__parseList = (doc) => [...doc.querySelectorAll('.object-row.advert[data-advert-id]')].map((c) => {
  const t = (s) => (c.querySelector(s)?.textContent || '').trim().replace(/\s+/g, ' ');
  const p = {};
  c.querySelectorAll('.list-detail-v2[data-param-label]').forEach((d) => {
    p[d.getAttribute('data-param-label')] = (d.querySelector('.list-detail-value-v2')?.textContent || '').trim().replace(/\s+/g, ' ');
  });
  const alt = c.querySelector('img[alt]')?.getAttribute('alt') || '';
  return { id: c.getAttribute('data-advert-id'), lat: +c.getAttribute('data-lat'), lng: +c.getAttribute('data-lng'),
    d: alt.split(',')[0].trim(), s: t('strong'), added: t('.flat-rent-dateadd'),
    price: +t('.list-item-price-v2').replace(/[^\d]/g, '') || null, dep: t('.price-deposit-v2'),
    promo: /promo/.test(c.className), cls: c.className.replace(/\s+/g, ' ').trim(), p };
});
window.__collect = async (maxPages = 8) => {
  const C = (window.__col = { status: 'running', pages: [], rows: [], log: [] });
  const sl = (ms) => new Promise((r) => setTimeout(r, ms));
  const take = (doc, n) => {
    const r = window.__parseList(doc);
    const k = r.filter((x) => window.__known.has(x.id)).length;
    C.pages.push({ n, rows: r.length, known: k });
    r.forEach((x) => { if (!C.rows.find((y) => y.id === x.id)) C.rows.push(x); });
    return k;
  };
  let k = take(document, 1);
  for (let n = 2; n <= maxPages && k < 3; n++) {
    await sl(30000 + Math.random() * 15000);
    let r;
    try { r = await fetch('/butu-nuoma/vilniuje/puslapis/' + n + '/?FOrder=AddDate'); } catch (e) { C.status = 'error'; C.log.push(String(e)); return; }
    const t = await r.text();
    if (r.status == 403 || r.status == 429 || /px-captcha|Access to this page has been denied/i.test(t.slice(0, 5000))) { C.status = 'blocked'; C.log.push('BLOCK p' + n + ' ' + r.status); return; }
    k = take(new DOMParser().parseFromString(t, 'text/html'), n);
    if (!C.pages[C.pages.length - 1].rows) { C.status = 'empty page'; return; }
  }
  C.status = 'finished';
};
