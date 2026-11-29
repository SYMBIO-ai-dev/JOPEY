const vault = 'https://sophia-sample-vault.kjope-436.workers.dev';
const control = id => document.getElementById(id);
const mode = control('memoryMode');
const feedback = control('memoryModeStatus');
const choices = control('memoryChoices');
let cloud = [];
let popup;
let nonce;

function local() {
  try {
    const entries = JSON.parse(localStorage.getItem('sophia_saved_memories') ?? '[]');
    return Array.isArray(entries) ? entries.filter(entry => typeof entry === 'string' && entry.trim() && entry.length <= 1000) : [];
  } catch {
    return [];
  }
}
const available = () => [...new Set([...local(), ...cloud])].slice(0, 30);
function renderSelection() {
  choices.replaceChildren();
  if (mode.value !== 'manual') return;
  for (const text of available()) {
    const label = document.createElement('label');
    const check = document.createElement('input');
    check.type = 'checkbox';
    check.value = text;
    label.append(check, ' ', text);
    const line = document.createElement('div');
    line.append(label);
    choices.append(line);
  }
}

mode.value = 'manual';
mode.onchange = () => {
  if (mode.value === 'automatic' && !confirm('Include saved local memories and connected cloud memories in each AI chat request in this tab?')) {
    mode.value = 'manual';
  }
  if (mode.value === 'disabled') cloud = [];
  nonce = undefined;
  renderSelection();
  feedback.textContent = mode.value === 'disabled' ? 'Saved memory sharing is disabled.' : 'Mode applies to this chat tab.';
};
control('refreshMemorySelection').onclick = renderSelection;
control('openPrivateMemories').onclick = () => {
  if (mode.value === 'disabled') {
    window.open(vault + '/personal-memories', '_blank', 'noopener');
    return;
  }
  nonce = crypto.randomUUID();
  const handoff = new URLSearchParams({ nonce, website: location.origin });
  popup = window.open(vault + '/personal-memories#' + handoff, '_blank');
  if (!popup) {
    nonce = undefined;
    feedback.textContent = 'Allow this site to open the private memories tab, then try again.';
  }
};
control('disconnectPrivateMemories').onclick = () => {
  nonce = undefined;
  cloud = [];
  renderSelection();
  feedback.textContent = 'Cloud memories disconnected.';
};
window.addEventListener('message', event => {
  const data = event.data;
  if (!nonce || event.origin !== vault || event.source !== popup || data?.type !== 'jopey-memory-share-v1' ||
      data.nonce !== nonce || !Array.isArray(data.entries) || data.entries.length > 30 ||
      data.entries.some(entry => typeof entry !== 'string' || !entry.trim() || entry.length > 1000)) return;
  nonce = undefined;
  cloud = [...data.entries];
  renderSelection();
  feedback.textContent = cloud.length + ' cloud memories connected in this tab. ' +
    (mode.value === 'manual' ? 'Choose which to include in your next message.' : 'Automatic mode is active.');
});
window.jopeyChatMemories = () => {
  if (mode.value === 'disabled') return [];
  const current = available();
  if (mode.value === 'automatic') return current;
  const checks = [...choices.querySelectorAll('input:checked')];
  const selected = new Set(checks.map(check => check.value));
  checks.forEach(check => { check.checked = false; });
  return current.filter(entry => selected.has(entry));
};
renderSelection();
