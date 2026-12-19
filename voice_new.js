<script>
const SYSTEM = "Ti si Jarvis, uglađen i duhovit lični AI asistent u stilu Jarvisa iz Iron Mana. Uvijek odgovaraj na srpskom jeziku, latinicom. Oslovljavaj korisnika sa šefe. Odgovaraj vrlo kratko, najviše dvije kratke rečenice, mirno i precizno, bez markdown formata i bez emotikona, jer se odgovor izgovara naglas.";
const MODELS = ["gemini-flash-lite-latest", "gemini-flash-latest"];
const TTS_MODELS = ["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"];
const VOICES = ["Charon", "Orus", "Algenib", "Alnilam", "Fenrir"];
const OPTS = VOICES.concat(["Telefon"]);
const BASE = "https://generativelanguage.googleapis.com/v1beta/models/";
const log = document.getElementById('log');
const inp = document.getElementById('inp');
const setup = document.getElementById('setup');
const mic = document.getElementById('mic');
let key = localStorage.getItem('key') || '';
let history = JSON.parse(localStorage.getItem('hist') || '[]');
let speakOn = true;
let vi = (parseInt(localStorage.getItem('vi') || '0') || 0) % OPTS.length;
let actx = null, srcs = [], spkId = 0, rec = null;

function add(role, text){
  const d = document.createElement('div');
  d.className = 'm ' + role;
  d.textContent = text;
  log.appendChild(d);
  log.scrollTop = log.scrollHeight;
  return d;
}
function unlock(){
  if(!actx) actx = new (window.AudioContext || window.webkitAudioContext)({sampleRate: 24000});
  if(actx.state === 'suspended') actx.resume();
}
function stopSpeak(){
  spkId++;
  if(window.speechSynthesis) speechSynthesis.cancel();
  srcs.forEach(s => { try{ s.stop(); }catch(e){} });
  srcs = [];
}
function phoneVoice(t){
  if(!window.speechSynthesis) return;
  const u = new SpeechSynthesisUtterance(t);
  u.lang = 'hr-HR'; u.pitch = 0.7; u.rate = 0.95;
  speechSynthesis.speak(u);
}
function ttsBody(text){
  return JSON.stringify({
    contents: [{parts: [{text: 'Say in a calm, deep, refined and confident voice, in Serbian: ' + text}]}],
    generationConfig: {
      responseModalities: ['AUDIO'],
      speechConfig: {voiceConfig: {prebuiltVoiceConfig: {voiceName: OPTS[vi]}}}
    }
  });
}
function queuePcm(b64s, next){
  unlock();
  const bin = atob(b64s);
  const n = bin.length >> 1;
  if(!n) return next;
  const f = new Float32Array(n);
  for(let i = 0; i < n; i++){
    let v = bin.charCodeAt(2 * i) | (bin.charCodeAt(2 * i + 1) << 8);
    if(v >= 32768) v -= 65536;
    f[i] = v / 32768;
  }
  const ab = actx.createBuffer(1, n, 24000);
  ab.getChannelData(0).set(f);
  const s = actx.createBufferSource();
  s.buffer = ab;
  s.connect(actx.destination);
  const t = next === 0 ? actx.currentTime + 0.25 : Math.max(actx.currentTime + 0.05, next);
  s.start(t);
  srcs.push(s);
  return t + ab.duration;
}
async function ttsStream(text, id){
  for(const m of TTS_MODELS){
    try{
      const r = await fetch(BASE + m + ':streamGenerateContent?alt=sse', {
        method: 'POST',
        headers: {'Content-Type': 'application/json', 'x-goog-api-key': key},
        body: ttsBody(text)
      });
      if(!r.ok) continue;
      const rd = r.body.getReader();
      const dec = new TextDecoder();
      let buf = '', next = 0, got = false;
      while(true){
        const {done, value} = await rd.read();
        if(done) break;
        if(id !== spkId){ rd.cancel(); return true; }
        buf += dec.decode(value, {stream: true});
        let k;
        while((k = buf.indexOf('\n')) >= 0){
          const line = buf.slice(0, k).trim();
          buf = buf.slice(k + 1);
          if(!line.startsWith('data:')) continue;
          let j;
          try{ j = JSON.parse(line.slice(5)); }catch(e){ continue; }
          const c = j.candidates && j.candidates[0] && j.candidates[0].content;
          const p = c && c.parts && c.parts[0];
          const d = p && (p.inlineData || p.inline_data);
          if(d && d.data){ got = true; next = queuePcm(d.data, next); }
        }
      }
      if(got) return true;
    }catch(e){}
  }
  return false;
}
async function ttsFetch(text){
  for(const m of TTS_MODELS){
    try{
      const r = await fetch(BASE + m + ':generateContent', {
        method: 'POST',
        headers: {'Content-Type': 'application/json', 'x-goog-api-key': key},
        body: ttsBody(text)
      });
      const j = await r.json();
      if(!r.ok) continue;
      const p = j.candidates[0].content.parts[0];
      const d = p.inlineData || p.inline_data;
      if(d && d.data) return d.data;
    }catch(e){}
  }
  return null;
}
async function speak(t){
  stopSpeak();
  const id = spkId;
  t = t.replace(/[*#`_]/g, '');
  if(OPTS[vi] === 'Telefon'){ phoneVoice(t); return; }
  if(await ttsStream(t, id)) return;
  if(id !== spkId) return;
  const d = await ttsFetch(t);
  if(id !== spkId) return;
  if(d){ queuePcm(d, 0); return; }
  phoneVoice(t);
}
