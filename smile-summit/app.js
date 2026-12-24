{
const $ = id => document.getElementById(id);
const PRESETS = [
  { id: 'full', name: 'Full Smile', plan: { changes: ['corridors', 'forward'], shade: 'keep', shape: 'own', amount: 'full', arch: 'upper', note: '' } },
  { id: 'align', name: 'Straight and Even', plan: { changes: ['gaps', 'straighten', 'edges'], shade: 'keep', shape: 'own', amount: 'moderate', arch: 'upper', note: '' } },
  { id: 'bright', name: 'Brighter', plan: { changes: [], shade: 'bright', shape: 'own', amount: 'moderate', arch: 'both', note: '' } },
  { id: 'summit', name: 'The Summit', plan: { changes: Object.keys(CHANGES), shade: 'natural', shape: 'soft', amount: 'full', arch: 'both', note: '' } }
];
const ARCHES = { upper: { label: 'Upper Only' }, both: { label: 'Upper and Lower' } };
const MODES = { slide: 'Slide', side: 'Side by Side', before: 'Before', after: 'After' };
const SWATCH = { keep: 'linear-gradient(135deg,#e8d9ae 50%,#fff 50%)', natural: '#f3ead0', bright: '#f8f4e6', bleach: '#ffffff' };
const copyPlan = p => ({ ...p, changes: [...p.changes] });
const key = p => buildPrompt(p);
const sampleShots = () => PRESETS.map(p => ({ id: p.id, name: p.name, plan: copyPlan(p.plan), src: 'img/' + p.id + '.jpg' }));

let photo = 'img/before.jpg', isSample = true, shots = sampleShots(), cur = 'align', plan = copyPlan(PRESETS[1].plan);
let mode = 'slide', busy = false, count = 0, job = 0;
let name = '', at = 0, stage = 'work', past = []; // stage 'photo' = a patient is started and waits for a photo
const clock = t => new Date(t).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' });
const pack = () => ({ photo, shots, cur, plan, mode, count, name, at, stage });

/* ---------- before and after ---------- */
function compare(host, before, after, view) {
  host.innerHTML = '<div class="cmp"><img class="a" alt="After"><img class="b" alt="Before"><i></i><b class="lb">Before</b><b class="la">After</b><input type="range" min="0" max="100" value="50" aria-label="Slide between before and after"></div>';
  const c = host.firstChild;
  c.dataset.v = view;
  c.querySelector('.a').src = after || before;
  c.querySelector('.b').src = before;
  c.querySelector('input').oninput = e => c.style.setProperty('--x', e.target.value + '%');
}
const shot = () => shots.find(s => s.id === cur);
function summary(p) {
  const list = Object.keys(CHANGES).filter(k => p.changes.includes(k)).map(k => CHANGES[k].label.toLowerCase());
  if (p.shade !== 'keep') list.push('shade ' + SHADES[p.shade].label);
  if (p.shape !== 'own') list.push(SHAPES[p.shape].label.toLowerCase() + ' tooth shape');
  if (p.note) list.push(p.note);
  const t = list.join(', ');
  return t ? t[0].toUpperCase() + t.slice(1) : 'No changes chosen';
}

/* ---------- drawing the page ---------- */
function group(id, items, isOn, pick, cls) {
  const box = $(id);
  box.replaceChildren(...items.map(([k, label, tip]) => {
    const b = document.createElement('button');
    b.type = 'button'; if (cls) b.className = cls;
    if (id === 'shade') { const u = document.createElement('u'); u.style.background = SWATCH[k]; b.append(u); }
    b.append(label);
    if (tip) b.dataset.tip = tip;
    b.dataset.k = k;
    b.setAttribute('aria-pressed', isOn(k));
    b.onclick = () => { pick(k); draw(); $(id).querySelector('[data-k="' + k + '"]')?.focus(); };
    return b;
  }));
}
function setPreset(k) {
  plan = copyPlan(PRESETS.find(p => p.id === k).plan);
  const done = shots.find(s => key(s.plan) === key(plan));
  if (done) cur = done.id;
}
function draw() {
  const s = shot(), wait = !isSample && stage === 'photo';
  $('intake').hidden = !wait || !$('frame').hidden; $('view').hidden = wait || !$('frame').hidden;
  document.querySelector('aside').inert = wait; document.querySelector('aside').style.opacity = wait ? .84 : '';
  compare($('stage'), s?.before || photo, s && s.src, s ? mode : 'before');
  $('modes').hidden = $('show').hidden = $('copy').hidden = !s;
  $('save').hidden = !s || !downloads;
  $('cap').textContent = s ? s.name + ': ' + summary(s.plan) + '.' : 'Choose the changes, then press Create Smile.';
  $('who').textContent = isSample ? 'Showing a computer-made sample smile, not a real person. Its four ready-made versions are free to show.' : "Showing this patient's photo.";
  $('sample').hidden = isSample; $('swap').hidden = isSample;
  $('whoNow').textContent = isSample ? 'Sample Smile' : (name || 'Unnamed Patient') + ', ' + clock(at);
  const now = isSample ? 0 : !$('frame').hidden || wait ? 2 : s && key(s.plan) === key(plan) ? 4 : 3;
  $('steps').replaceChildren(...['Start New Patient', 'Add Smile Photo', 'Choose Changes', 'Compare and Save'].map((t, i) => { const li = document.createElement('li'), b = document.createElement('b'); b.textContent = i + 1 < now ? '\u2713' : i + 1; li.append(b, t); if (i + 1 < now) li.className = 'done'; if (i + 1 === (now || 1)) li.setAttribute('aria-current', 'step'); return li; }));
  $('past').hidden = !past.length;
  $('pastL').replaceChildren(...past.map(p => { const b = document.createElement('button'); b.type = 'button'; b.className = 'btn'; b.textContent = 'Open Patient From ' + clock(p.at); b.onclick = () => reopen(p); return b; }));
  group('modes', Object.entries(MODES), k => k === mode, k => mode = k);
  group('presets', PRESETS.map(p => [p.id, p.name]), k => key(PRESETS.find(p => p.id === k).plan) === key(plan), setPreset, 'chip');
  group('changes', Object.entries(CHANGES).map(([k, c]) => [k, c.label, c.tip]), k => plan.changes.includes(k),
    k => plan.changes = plan.changes.includes(k) ? plan.changes.filter(x => x !== k) : [...plan.changes, k], 'chip');
  const one = (id, map) => group(id, Object.entries(map).map(([k, v]) => [k, v.label]), k => plan[id] === k, k => plan[id] = k);
  one('shade', SHADES); one('shape', SHAPES); one('amount', AMOUNTS); one('arch', ARCHES);
  if ($('note').value !== plan.note) $('note').value = plan.note;
  $('strip').replaceChildren(...shots.map(v => {
    const li = document.createElement('li'), b = document.createElement('button'), im = new Image(), sp = document.createElement('span');
    b.type = 'button'; b.className = 't'; im.src = v.src; im.alt = ''; sp.textContent = v.name; b.append(im, sp);
    b.setAttribute('aria-current', v.id === cur);
    b.onclick = () => { cur = v.id; plan = copyPlan(v.plan); if (mode === 'before') mode = 'slide'; draw(); };
    li.append(b);
    if (!isSample) {
      const x = document.createElement('button');
      x.type = 'button'; x.className = 'x'; x.textContent = '✕'; x.setAttribute('aria-label', 'Remove ' + v.name);
      x.onclick = () => { shots = shots.filter(o => o !== v); if (cur === v.id) cur = shots.length ? shots[shots.length - 1].id : null; draw(); };
      li.append(x);
    }
    return li;
  }));
  if (!shots.length) { const li = document.createElement('li'); li.className = 'fine'; li.textContent = 'None yet.'; $('strip').append(li); }
  ready();
}
function ready() {
  const s = shot(), match = v => v && key(v.plan) === key(plan) && (isSample || v.before === photo), twin = match(s) ? s : shots.find(match), same = !!twin;
  $('pick').disabled = busy; $('pick').title = busy ? 'Opens as soon as this picture is finished.' : '';
  $('again').hidden = isSample || busy || !same || s !== twin;
  const empty = !plan.changes.length && plan.shade === 'keep' && plan.shape === 'own' && !plan.note;
  $('make').disabled = busy || empty || (same && s === twin);
  $('make').textContent = busy ? 'Creating' : empty ? 'Choose a Change' : same ? (s === twin ? 'Shown in the Picture' : 'Show This Version') : isSample ? 'Start New Patient to Create This' : 'Create Smile';
}
function say(t, bad) { $('msg').hidden = !t; $('msg').textContent = t || ''; $('msg').className = bad ? 'bad' : ''; }

/* ---------- image service ---------- */
const TOOL = 'chatgpt_openai_make_api_mutating_request';
const toData = async src => {
  if (src.startsWith('data:')) return src;
  const r = await fetch(src);
  if (!r.ok) throw new Error('photo');
  const blob = await r.blob();
  return new Promise((ok, no) => { const f = new FileReader(); f.onload = () => ok(f.result); f.onerror = no; f.readAsDataURL(new Blob([blob], { type: 'image/jpeg' })); });
};
// The answer's wrapper can vary, so look for the picture itself (a JPEG in base64 starts with /9j/).
function findPicture(v, depth = 0) {
  if (depth > 8 || v == null) return null;
  if (typeof v === 'string') {
    const t = v.trim();
    if (t.startsWith('/9j/') && t.length > 5000) return t.replace(/\s/g, '');
    if (/^[\[{"]/.test(t)) { try { return findPicture(JSON.parse(t), depth + 1); } catch { return null; } }
    return null;
  }
  if (typeof v === 'object') for (const k of Object.values(v)) { const hit = findPicture(k, depth + 1); if (hit) return hit; }
  return null;
}
const WHY = {
  needs_reauth: 'Zapier needs you to sign in again. Reconnect it in Claude under Settings, Connectors.',
  server_not_connected: 'Zapier is not connected. Connect it in Claude under Settings, Connectors.',
  selection_required: 'Choose which Zapier connection to use, then try again.',
  not_in_manifest: 'Zapier is turned off for this page, so new pictures cannot be made.',
  blocked_by_policy: 'Zapier\'s image step is not available to this page.',
  approval_required: 'This needs your approval. Press Create Smile again and choose Allow.',
  server_unavailable: 'The image service took too long to answer. The picture may still have been made and billed. Press Create Smile to try again.',
  response_too_large: 'The finished picture was too large to bring back to this page.'
};
async function make(again) {
  if (busy) return;
  if (!isSample && stage === 'photo') { say('Add a smile photo first.'); return; }
  const wanted = copyPlan(plan), done = again !== true && shots.find(s => key(s.plan) === key(wanted) && (isSample || s.before === photo)); // the same changes never cost a second picture unless asked
  say('');
  if (done) { cur = done.id; mode = 'slide'; draw(); return; }
  if (isSample) { say('The sample uses only its four ready-made versions, so it never costs anything. Start New Patient to create other changes.'); return; }
  if (!plan.changes.length && plan.shade === 'keep' && plan.shape === 'own' && !plan.note) return;
  busy = true; ready();
  const mine = ++job, t0 = Date.now(), tick = () => $('secs').textContent = Math.round((Date.now() - t0) / 1000) + ' seconds';
  $('wait').hidden = false; tick(); $('stage').scrollIntoView({ block: 'nearest' });
  const timer = setInterval(tick, 1000);
  try {
    const mcp = await Promise.race([claudeUse('mcp'), new Promise(r => setTimeout(r, 15000, null))]);
    if (!mcp) throw { code: 'none' };
    const from = photo, picture = await toData(photo);
    const res = await mcp.callTool('Zapier', TOOL, {
      method: 'POST', url: 'https://api.openai.com/v1/images/edits', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: 'gpt-image-2.5-sunburst', prompt: buildPrompt(wanted), images: [{ image_url: picture }], size: '1536x1024', quality: 'medium', output_format: 'jpeg', output_compression: 80, store: false }),
      output_hint: 'the complete, untruncated base64 string at body.data[0].b64_json, plus the HTTP status and body.error.message if there is one'
    }, { cache: false });
    if (mine !== job) return; // the photo was changed while waiting
    const b64 = findPicture(res.payload) || findPicture(res.content);
    if (!b64) throw { code: 'nopic', detail: JSON.stringify(res.payload ?? '').match(/"(?:error|message|error_message)"\s*:\s*"([^"]{5,200})"/)?.[1] };
    const src = 'data:image/jpeg;base64,' + b64;
    await new Promise((ok, no) => { const i = new Image(); i.onload = ok; i.onerror = () => no({ code: 'nopic' }); i.src = src; });
    const id = 'v' + Date.now();
    shots.push({ id, name: 'Version ' + (++count), plan: wanted, src, before: from });
    cur = id; mode = 'slide';
  } catch (e) {
    if (mine !== job) return;
    say(e.code === 'none' ? 'New pictures can only be made when this page is open in Claude with Zapier connected.'
      : e.code === 'nopic' ? 'No picture came back.' + (e.detail ? ' The service said: ' + e.detail : ' Try again, or change the wording under Anything Else.')
      : WHY[e.code] || 'The picture could not be made. ' + (e.message || 'Please try again.'), true);
  } finally {
    clearInterval(timer);
    if (mine === job) { busy = false; $('wait').hidden = true; draw(); }
  }
}
const SITE = document.documentElement.hasAttribute('data-site'); // website copy: sample only
const SOON = "Start New Patient isn't open on the website yet. Explore the sample: tap a Quick Start, then slide between before and after.";
const claudeUse = async n => { try { return self.claude?.use ? await self.claude.use(n) : null; } catch { return null; } };

/* ---------- voice and typing ---------- */
const HEAR = {
  corridors: /corner|corridor|full(er)? smile|wide|fill/, forward: /forward|pull|prominent/, gaps: /\bgaps?\b|\bspac(e|es|ing)\b|diastema/,
  straighten: /straight|rotat|crowd|align|line up/, edges: /\bedges?\b|chip|worn/, canines: /canine|pointy|pointed/, gums: /\bgums?\b|gum ?line|gingiva/
};
function understand(text) {
  const got = [], extra = []; let act = null;
  const parts = text.toLowerCase().replace(/smile summit/g, ' ').split(/[,.;!?]|\band\b|\bthen\b|\bbut\b/).map(s => s.trim()).filter(Boolean);
  const put = (k, v, map) => { plan[k] = v; got.push(map[v].label); };
  for (const p of parts) {
    if (/^(please )?(create|go|make it|build it|create (it|the smile|smile))( now| please)?$/.test(p)) { act = 'make'; continue; }
    if (/\bnew patient\b/.test(p)) { act = 'patient'; continue; }
    if (/^(start over|clear|reset)/.test(p)) { plan = { changes: [], shade: 'keep', shape: 'own', amount: 'moderate', arch: 'upper', note: '' }; got.push('Cleared'); continue; }
    if (/side by side/.test(p)) { act = 'side'; continue; }
    const m = p.match(/^(?:show|see)(?: me)?(?: the)? (before|after)$/); if (m) { act = m[1]; continue; }
    const off = /\b(no|not|don'?t|remove|without|leave|keep|skip)\b/.test(p);
    let hit = false;
    for (const k in HEAR) if (HEAR[k].test(p)) {
      hit = true;
      plan.changes = plan.changes.filter(x => x !== k);
      if (off) got.push('Not: ' + CHANGES[k].label); else { plan.changes.push(k); got.push(CHANGES[k].label); }
    }
    if (off && /\b(shade|colou?r)\b|whit|bright|bleach|lighter/.test(p)) { put('shade', 'keep', SHADES); hit = true; }
    else if (/bleach|om ?2|hollywood/.test(p)) { put('shade', 'bleach', SHADES); hit = true; }
    else if (/\bb ?1\b|bright|white/.test(p)) { put('shade', 'bright', SHADES); hit = true; }
    else if (/\ba ?1\b|natural shade|lighter/.test(p)) { put('shade', 'natural', SHADES); hit = true; }
    if (/\bsquare/.test(p)) { put('shape', 'square', SHAPES); hit = true; }
    else if (/\boval/.test(p)) { put('shape', 'oval', SHAPES); hit = true; }
    else if (/\bsoft(er)? (shape|corners?|teeth)|rounded/.test(p) && !/canine/.test(p)) { put('shape', 'soft', SHAPES); hit = true; }
    if (/subtle|slight/.test(p)) { put('amount', 'subtle', AMOUNTS); hit = true; }
    else if (/moderate/.test(p)) { put('amount', 'moderate', AMOUNTS); hit = true; }
    else if (/dramatic|strong|full (change|amount)/.test(p)) { put('amount', 'full', AMOUNTS); hit = true; }
    if (/upper (teeth )?only|only (the )?upper|leave the lower/.test(p)) { put('arch', 'upper', ARCHES); hit = true; }
    else if (/both arches|lower teeth|upper$/.test(p) && /both|lower/.test(p)) { put('arch', 'both', ARCHES); hit = true; }
    if (!hit) extra.push(p);
  }
  if (extra.length) { plan.note = [plan.note, ...extra].filter(Boolean).join(', ').slice(0, 300); got.push('Added to Anything Else: ' + extra.join(', ')); }
  if (act && !/^(make|patient)$/.test(act) && shot()) mode = act;
  draw();
  $('heard').textContent = got.length ? 'Set: ' + [...new Set(got)].join(', ') + '.' + (act === 'make' ? ' Creating.' : ' Say or press "create" when ready.') : act ? 'Done.' : 'Nothing to change yet.';
  if (act === 'make') make();
  if (act === 'patient') startPatient();
}
$('cmd').onsubmit = e => { e.preventDefault(); const t = $('words').value.trim(); if (t) { $('words').value = ''; understand(t); } };
const SR = self.SpeechRecognition || self.webkitSpeechRecognition;
function voice(btn, field, note, idle, done) {
  if (!SR) return;
  btn.hidden = false;
  let rec = null;
  const off = () => { rec = null; btn.classList.remove('on'); btn.setAttribute('aria-label', idle); };
  btn.onclick = () => {
    if (rec) { rec.stop(); return; }
    rec = new SR(); rec.lang = 'en-US'; rec.interimResults = true;
    let final = '';
    rec.onresult = e => { final = ''; let live = ''; for (const r of e.results) { live += r[0].transcript; if (r.isFinal) final += r[0].transcript + ' '; } field.value = live; };
    rec.onerror = e => { note.textContent = e.error === 'no-speech' ? 'I did not hear anything. Tap the microphone and try again.' : 'Voice is not available here. Type instead.'; if (/not-allowed|audio-capture|service/.test(e.error)) btn.hidden = true; };
    rec.onend = () => { off(); if (final.trim()) done(final.trim()); };
    try { rec.start(); btn.classList.add('on'); btn.setAttribute('aria-label', 'Stop listening'); note.textContent = 'Listening.'; } catch { off(); }
  };
}
voice($('mic'), $('words'), $('heard'), 'Speak your changes', t => { $('words').value = ''; understand(t); });
voice($('nmic'), $('pname'), $('nmsg'), "Say the patient's name", t => { name = t.replace(/^(?:the )?(?:patient(?:'s)?(?: name)?(?: is)?|name is|this is)\s+/i, '').replace(/[.,]+$/, '').slice(0, 60); $('pname').value = name; $('nmsg').textContent = 'Heard: ' + name + '. Tap the box to fix the spelling.'; draw(); });

/* ---------- one patient at a time ---------- */
const keep = () => { if (!isSample && shots.length) past = [pack(), ...past].slice(0, 12); }; // finished pictures are never lost to the next patient
function startPatient() {
  if (SITE) { say(SOON); $('msg').scrollIntoView({ block: 'nearest' }); return; }
  if (busy) { say('Start New Patient opens as soon as this picture is finished.'); return; }
  keep(); closeFrame();
  photo = ''; isSample = false; shots = []; cur = null; count = 0; mode = 'slide'; name = ''; at = Date.now(); stage = 'photo';
  plan = { changes: [], shade: 'keep', shape: 'own', amount: 'moderate', arch: 'upper', note: '' };
  $('pname').value = ''; $('nmsg').textContent = "The name goes in the saved picture's file name only. It is never sent with the photo."; $('heard').textContent = 'Say or tap the changes, then "create".';
  if ($('big').open) $('big').close(); say(''); draw(); scrollTo({ top: 0 }); $('inT').focus({ preventScroll: true });
}
function reopen(p) {
  if (busy) return;
  past = past.filter(x => x !== p); keep(); closeFrame();
  ({ photo, shots, cur, plan, mode, count, name, at, stage } = p); isSample = false; $('pname').value = name; say(''); draw(); scrollTo({ top: 0 });
}
$('pname').oninput = e => { name = e.target.value.trim(); $('whoNow').textContent = (name || 'Unnamed Patient') + ', ' + clock(at); };
$('pname').onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); $('add').focus(); } };
$('add').onclick = $('swap').onclick = () => { if (!busy) $('file').click(); };
$('again').onclick = () => make(true);

/* ---------- adding and framing a photo ---------- */
let bmp = null, px = 0, py = 0;
const cv = $('cv'), cx = cv.getContext('2d');
function paint() {
  if (!bmp) return;
  const z = Math.max(1536 / bmp.width, 1024 / bmp.height) * $('zoom').value;
  // keep the middle of the frame on the photo
  const lx = bmp.width * z / 2, ly = bmp.height * z / 2;
  px = Math.max(-lx, Math.min(lx, px)); py = Math.max(-ly, Math.min(ly, py));
  cx.setTransform(1, 0, 0, 1, 0, 0);
  cx.fillStyle = '#0f2a20'; cx.fillRect(0, 0, 1536, 1024);
  cx.imageSmoothingQuality = 'high';
  cx.translate(768, 512); cx.rotate($('tilt').value * Math.PI / 180); cx.translate(px, py); cx.scale(z, z);
  cx.drawImage(bmp, -bmp.width / 2, -bmp.height / 2);
}
function move(dx, dy) { const a = -$('tilt').value * Math.PI / 180; px += dx * Math.cos(a) - dy * Math.sin(a); py += dx * Math.sin(a) + dy * Math.cos(a); paint(); }
async function open(file) {
  if (!file || busy) return;
  say('');
  let b; try { b = await createImageBitmap(file, { imageOrientation: 'from-image' }); }
  catch { say('That photo could not be opened. Save it as a JPEG or PNG and try again.', true); return; }
  if (SITE) { b.close(); say(SOON); return; }
  px = py = 0; $('zoom').value = 1; $('tilt').value = 0;
  if (isSample) startPatient(); // a photo always belongs to a patient
  bmp = b; $('frame').hidden = false; draw(); paint();
  $('frame').scrollIntoView({ block: 'nearest' });
}
const closeFrame = () => { bmp?.close?.(); bmp = null; $('frame').hidden = true; };
const lastZoom = { v: 1 };
$('zoom').oninput = () => { const r = $('zoom').value / lastZoom.v; px *= r; py *= r; lastZoom.v = +$('zoom').value; paint(); };
$('tilt').oninput = paint;
let drag = null;
cv.onpointerdown = e => { drag = [e.clientX, e.clientY]; try { cv.setPointerCapture(e.pointerId); } catch {} };
cv.onpointermove = e => { if (!drag) return; const k = 1536 / cv.clientWidth; move((e.clientX - drag[0]) * k, (e.clientY - drag[1]) * k); drag = [e.clientX, e.clientY]; };
cv.onpointerup = cv.onpointercancel = () => drag = null;
cv.onkeydown = e => { const d = { ArrowLeft: [-20, 0], ArrowRight: [20, 0], ArrowUp: [0, -20], ArrowDown: [0, 20] }[e.key]; if (d) { e.preventDefault(); move(...d); } };
$('pick').onclick = startPatient;
$('file').onchange = e => { lastZoom.v = 1; open(e.target.files[0]); e.target.value = ''; };
$('cancel').onclick = () => { closeFrame(); draw(); };
function newPhoto(src) { photo = src; stage = 'work'; mode = 'slide'; cur = null; say(''); draw(); }
$('use').onclick = () => {
  let q = .9, src; do { src = cv.toDataURL('image/jpeg', q); q -= .1; } while (src.length > 700000 && q > .3); // stays under the 1 MB send limit
  closeFrame(); newPhoto(src);
};
$('sample').onclick = () => { if (busy) return; keep(); closeFrame(); photo = 'img/before.jpg'; isSample = true; stage = 'work'; shots = sampleShots(); cur = 'align'; plan = copyPlan(PRESETS[1].plan); count = 0; mode = 'slide'; name = ''; say(''); draw(); };
addEventListener('dragover', e => { e.preventDefault(); $('stage').classList.add('drop'); });
addEventListener('dragleave', () => $('stage').classList.remove('drop'));
addEventListener('drop', e => { e.preventDefault(); $('stage').classList.remove('drop'); lastZoom.v = 1; open(e.dataTransfer.files[0]); });

/* ---------- show, save, copy ---------- */
$('show').onclick = () => { compare($('hold'), shot().before || photo, shot().src, 'slide'); $('big').showModal(); };
$('shut').onclick = () => $('big').close();
let downloads = null;
claudeUse('downloads').then(d => { downloads = d; $('save').hidden = !d || !shot(); });
const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });
const stamp = () => { const d = new Date(), two = n => String(n).padStart(2, '0'), h = d.getHours(); return d.getFullYear() + '-' + two(d.getMonth() + 1) + '-' + two(d.getDate()) + ' ' + (h % 12 || 12) + '.' + two(d.getMinutes()) + (h < 12 ? ' AM' : ' PM'); };
async function sheet() {
  const [b, a] = await Promise.all([toData(shot().before || photo).then(load), toData(shot().src).then(load)]);
  const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 2480; c.height = 1010;
  g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
  g.drawImage(b, 30, 90, 1200, 800); g.drawImage(a, 1250, 90, 1200, 800);
  g.fillStyle = '#0f1a15'; g.font = '700 44px Inter, sans-serif'; g.fillText('Before', 30, 64); g.fillText('After (illustration)', 1250, 64);
  g.font = '500 30px Inter, sans-serif'; g.fillText('Smile Summit. Computer illustration for discussion. It does not predict or promise a treatment result.', 30, 954);
  return new Promise((ok, no) => c.toBlob(x => x ? ok(x) : no(new Error('save')), 'image/jpeg', .92));
}
$('save').onclick = async () => {
  say('');
  try { await downloads.save({ filename: stamp() + ' - ' + (isSample ? 'Sample' : name.replace(/[^\w .'-]/g, '') || 'Unnamed Patient') + ' - Smile Summit.jpg', data: await sheet() }); say('Picture saved.'); }
  catch (e) { if (e.code !== 'declined') say('The picture could not be saved here. Try opening this page in a browser.', true); }
};
$('copy').onclick = async () => {
  const p = shot().plan;
  const t = 'Smile Summit illustration shown to patient. Changes illustrated (' + ARCHES[p.arch].label.toLowerCase() + ' teeth): ' + summary(p) + '. Computer illustration for discussion only, not a predicted or promised result.';
  try { await navigator.clipboard.writeText(t); $('copy').textContent = 'Copied'; } catch { say(t); }
  setTimeout(() => $('copy').textContent = 'Copy Summary', 1600);
};
$('note').oninput = e => { plan.note = e.target.value.trim(); ready(); };
$('make').onclick = () => isSample && !shots.some(s => key(s.plan) === key(plan)) ? startPatient() : make();

/* ---------- keep work when the page updates ---------- */
const hot = self.claude?.hot;
hot?.snapshot?.(() => ({ ...pack(), isSample, past: past.slice(0, 3) }));
const start = d => { if (d?.shots && d.plan) { ({ photo, isSample, shots, cur, plan, mode, count } = d); name = d.name || ''; at = d.at || Date.now(); stage = d.stage || 'work'; past = d.past || []; $('pname').value = name; } draw(); };
draw();
if (hot?.ready) hot.ready(start); else if (hot?.data) start(hot.data);
self.smileTest = { understand, findPicture, plan: () => plan, sheet };
}
