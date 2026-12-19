let taskMode = false;
const PH = "Piši ili pritisni za razgovor";
const MODELS_Q = ["gemini-flash-lite-latest", "gemini-flash-latest"];
const MODELS_T = ["gemini-flash-latest", "gemini-flash-lite-latest"];
const SEARCH = [{google_search: {}}, {url_context: {}}];

async function gen(contents, o){
  o = o || {};
  const models = o.models || MODELS_Q;
  let last = '';
  for(let a = 0; a < 3; a++){
    for(const m of models){
      let r, j;
      try{
        const body = {system_instruction: {parts: [{text: o.system || SYSTEM_TEXT}]}, contents};
        if(o.tools) body.tools = o.tools;
        if(o.json) body.generationConfig = {responseMimeType: 'application/json'};
        r = await fetch(BASE + m + ':generateContent', {
          method: 'POST',
          headers: {'Content-Type': 'application/json', 'x-goog-api-key': key},
          body: JSON.stringify(body)
        });
        j = await r.json();
      }catch(e){ last = String(e); continue; }
      if(r.ok){
        const c = j.candidates && j.candidates[0];
        const parts = (c && c.content && c.content.parts) || [];
        return {text: parts.map(p => p.text || '').join('').trim(), meta: c && c.groundingMetadata};
      }
      last = r.status + ' ' + JSON.stringify(j).slice(0, 200);
      if(![429, 500, 503].includes(r.status)){
        if(o.tools) return gen(contents, Object.assign({}, o, {tools: null}));
        throw new Error(last);
      }
    }
    await new Promise(s => setTimeout(s, 2000 * (a + 1)));
  }
  throw new Error(last);
}
function srcLinks(meta, el){
  const ch = (meta && meta.groundingChunks) || [];
  const seen = {};
  const list = ch.map(c => c.web).filter(w => w && w.uri && !seen[w.uri] && (seen[w.uri] = 1)).slice(0, 4);
  if(!list.length) return;
  const d = document.createElement('div');
  d.style.cssText = 'margin-top:10px;font:13px system-ui,sans-serif;color:#9aa4b2';
  d.append('Izvori: ');
  list.forEach(w => {
    const a = document.createElement('a');
    a.href = w.uri;
    a.target = '_blank';
    a.textContent = w.title || w.uri;
    a.style.cssText = 'color:#58a6ff;margin-right:8px';
    d.appendChild(a);
  });
  el.appendChild(d);
}
function recent(){
  const r = history.slice(-40);
  while(r.length && r[0].role !== 'user') r.shift();
  return r;
}
async function sendText(){
  const text = $('inp').value.trim();
  if(!text) return;
  if(!key){ $('setup').classList.add('show'); return; }
  $('inp').value = '';
  syncAct();
  add('user', text);
  if(taskMode){
    taskMode = false;
    $('inp').placeholder = PH;
    await runTask(text);
    return;
  }
  const ctx = recent().concat([{role: 'user', parts: [{text}]}]);
  const wait = add('bot', '...');
  try{
    const r = await gen(ctx, {tools: SEARCH});
    const ans = r.text || '(prazan odgovor)';
    history.push({role: 'user', parts: [{text}]}, {role: 'model', parts: [{text: ans}]});
    save();
    wait.textContent = ans;
    srcLinks(r.meta, wait);
  }catch(e){ wait.textContent = 'Greška: ' + e.message; }
}
async function runTask(task){
  const box = add('bot', 'Pravim plan...');
  try{
    const p = await gen([{role: 'user', parts: [{text: 'Zadatak: ' + task + '\n\nRazbij zadatak na 3 do 5 konkretnih koraka istraživanja. Vrati JSON oblika {"steps":["...","..."]}.'}]}], {json: true, models: MODELS_T});
    let steps = [];
    try{ steps = JSON.parse(p.text).steps || []; }catch(e){}
    steps = steps.slice(0, 5);
    if(!steps.length) steps = [task];
    box.textContent = 'Plan:\n' + steps.map((s, i) => (i + 1) + '. ' + s).join('\n');
    const found = [];
    for(let i = 0; i < steps.length; i++){
      const st = add('bot', 'Korak ' + (i + 1) + '/' + steps.length + ': ' + steps[i] + ' ...');
      const prev = found.join('\n\n').slice(-6000);
      const r = await gen([{role: 'user', parts: [{text: 'Veliki zadatak: ' + task + '\n\nDosadašnji nalazi:\n' + (prev || '(nema)') + '\n\nSada uradi samo ovaj korak: ' + steps[i] + '\nKoristi pretragu interneta po potrebi. Vrati sažete, tačne nalaze sa konkretnim činjenicama i brojevima.'}]}], {tools: SEARCH, models: MODELS_T});
      found.push('Korak ' + (i + 1) + ' (' + steps[i] + '):\n' + r.text);
      st.textContent = 'Korak ' + (i + 1) + '/' + steps.length + ' gotov: ' + steps[i];
    }
    const fin = add('bot', 'Sastavljam izvještaj...');
    const f = await gen([{role: 'user', parts: [{text: 'Zadatak: ' + task + '\n\nNalazi:\n' + found.join('\n\n').slice(-12000) + '\n\nNapiši konačan, jasan i kompletan odgovor na zadatak na srpskom jeziku, latinicom, strukturisano i konkretno. Ne izmišljaj ono što nije u nalazima.'}]}], {models: MODELS_T});
    fin.textContent = f.text || '(prazan odgovor)';
    history.push({role: 'user', parts: [{text: 'Veliki zadatak: ' + task}]}, {role: 'model', parts: [{text: fin.textContent}]});
    save();
  }catch(e){ add('bot', 'Greška: ' + e.message); }
}
$('mtask').onclick = () => {
  taskMode = !taskMode;
  $('menu').classList.remove('show');
  $('inp').placeholder = taskMode ? 'Opiši veliki zadatak...' : PH;
  if(taskMode) $('inp').focus();
};
