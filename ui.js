const $ = id => document.getElementById(id);
let sample = 'reminder', revision = 0;
const confirmIntent = document.createElement('button');
confirmIntent.className = 'primary';
confirmIntent.textContent = 'I heard “check the shipment tomorrow” · Draft locally';
confirmIntent.style.cssText = 'white-space:normal;height:auto;line-height:1.5;max-width:100%';
$('ack').before(confirmIntent);
$('confidence').style.overflowWrap = 'anywhere';
function reset() {
  confirmIntent.hidden = true;
  confirmIntent.style.display = 'none';
  $('ack').disabled = true;
  $('transcript').textContent = 'Ready to review';
  $('decision').textContent = '—';
  document.querySelector('.decision-card').removeAttribute('data-state');
  for (const id of ['draft','reason','confidence','status']) $(id).textContent = '';
}
reset();
document.querySelectorAll('[data-sample]').forEach(b => b.onclick = () => {
  revision++;
  sample = b.dataset.sample;
  document.querySelectorAll('[data-sample]').forEach(x => {
    x.classList.toggle('active',x===b);
    x.setAttribute('aria-pressed',String(x===b));
  });
  $('audio').src = '/samples/'+sample+'.wav';
  reset();
});
$('review').onclick = async () => {
  const rev = ++revision;
  reset();
  $('status').textContent = 'Reviewing…';
  try {
    const r = await fetch('/review',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({sample})});
    const d = await r.json();
    if (rev!==revision) return;
    if (!r.ok || d.sample!==sample) throw Error('Select a sample and retry.');
    const live = d.mode==='recorded-live-deepgram';
    $('mode').textContent = live?'RECORDED DEEPGRAM RESULT':'SCRIPTED REFERENCE ONLY';
    $('transcript').textContent = d.transcript;
    $('confidence').textContent = live?'Transcript confidence '+Math.round(d.confidence*100)+'% · Weakest word '+Math.round(Math.min(...d.word_confidence)*100)+'% · Request '+d.request_id:'Reference example. No recognition performed.';
    const decision = d.decision;
    $('decision').textContent = decision.status;
    document.querySelector('.decision-card').dataset.state = decision.status;
    $('reason').textContent = decision.reason;
    if (sample==='reminder' && decision.status==='DRAFT') {
      $('draft').textContent = decision.draft.task+' · '+decision.draft.when;
      $('ack').disabled = false;
    }
    if (sample==='reminder' && decision.status==='REVIEW') {
      $('reason').textContent += '. Listen to the clip before confirming the intended task.';
      confirmIntent.hidden = false;
      confirmIntent.style.display = 'block';
    }
    $('status').textContent = 'No external action taken.';
  } catch(e) {
    if (rev===revision) $('status').textContent = 'Review unavailable. Please try again.';
  }
};
confirmIntent.onclick = () => {
  if (sample!=='reminder'||confirmIntent.hidden||$('decision').textContent!=='REVIEW') return;
  confirmIntent.hidden = true;
  confirmIntent.style.display = 'none';
  $('draft').textContent = 'Human-confirmed draft · Check the shipment tomorrow. Confirm the date before scheduling.';
  $('ack').disabled = false;
  $('status').textContent = 'Original review preserved. Nothing scheduled.';
};
$('ack').onclick = () => {
  $('ack').disabled = true;
  $('status').textContent = 'Draft acknowledged locally. No reminder created.';
};
