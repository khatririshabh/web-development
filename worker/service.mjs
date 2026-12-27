const schema = __SCHEMA__;
const encoder = __ENCODER__;
const forest = __FOREST__;
const html = __PAGE__;
const json = (obj,status=200) => Response.json(obj,{status, headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}});
const fail = error => json({error},400);
function check(row) {
  if (!row || Array.isArray(row) || typeof row !== 'object' ||
      Object.keys(row).length !== schema.columns.length ||
      !schema.columns.every(k => Object.hasOwn(row,k))) return 'Supply exactly the 13 predictor fields.';
  for (const [name, choices] of Object.entries(schema.categories))
    if (!choices.includes(row[name])) return 'Invalid category for '+name+'.';
  for (const name of Object.keys(schema.bounds)) {
    const v = row[name];
    if (!Number.isFinite(v) || v < 0 || v > 1e9) return 'Invalid number for '+name+'.';
    if (name !== 'page_views_per_visit' && !Number.isInteger(v)) return 'Use a whole number for '+name+'.';
  }
  if (row.age < 1 || row.age > 120) return 'Age is outside the accepted range.';
  if (!row.website_visits && (row.time_spent_on_website || row.page_views_per_visit))
    return 'Zero visits require zero time and zero page views.';
}
export function predict(row) {
  // Match the float32 comparison used by scikit-learn at each tree node.
  const x = encoder.map(([key, cat]) => cat === undefined ? Math.fround(row[key]) : +(row[key] === cat));
  let pos = 0, neg = 0;
  for (const tree of forest) {
    let i = 0;
    while (Array.isArray(tree[i])) {
      const [field,cut,right] = tree[i];
      i = x[field] <= cut ? i + 1 : right;
    }
    pos += tree[i];
    neg += 1 - tree[i];
  }
  const review = Object.entries(schema.bounds).filter(([k,[lo,hi]]) => row[k]<lo || row[k]>hi).map(([k])=>k);
  return {status: +(pos>neg), score: Number((pos/forest.length).toFixed(6)), outside_training_range: review};
}
export default {
  async fetch(request) {
    const {pathname} = new URL(request.url);
    if (pathname === '/' && ['GET','HEAD'].includes(request.method))
      return new Response(request.method === 'HEAD'? null: html, {headers:{
        'Content-Type':'text/html; charset=utf-8',
        'Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; connect-src 'self'; base-uri 'none'; form-action 'none'",
        'Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff','Cache-Control':'no-store'}});
    if (pathname === '/health' && request.method === 'GET') return json({ready:true,model:schema.model,trees:forest.length});
    if (pathname === '/predict') {
      if (request.method !== 'POST') return json({error:'Use POST with one JSON enquiry.'},405);
      if (!request.headers.get('content-type')?.toLowerCase().startsWith('application/json')) return fail('Expected JSON.');
      const large = () => json({error:'Request is too large.'},413);
      if (+request.headers.get('Content-Length') > 16384) return large();
      let row;
      try {
        const reader = request.body.getReader(), buf = new Uint8Array(16384);
        let used = 0;
        while(true) {
          const {done,value}=await reader.read();
          if(done) break;
          if(value.byteLength > buf.length-used) { await reader.cancel(); return large(); }
          buf.set(value,used); used+=value.byteLength;
        }
        row = JSON.parse(new TextDecoder().decode(buf.subarray(0,used)));
      } catch { return fail('Invalid JSON body.'); }
      const error = check(row);
      return error ? fail(error) : json(predict(row));
    }
    return json({error:'Unknown route.'},404);
  }
};
