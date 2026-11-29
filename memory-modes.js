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
const lessons = () => window.jopeyApprovedLessons?.() ?? [];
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
  for (const lesson of lessons()) {
    const label = document.createElement('label');
    const check = document.createElement('input');
    check.type = 'checkbox';
    check.dataset.lessonId = lesson.id;
    label.append(check, ' Lesson: ', lesson.title, ' (' + lesson.status + ')');
    const line = document.createElement('div');
    line.append(label);
    choices.append(line);
  }
}

mode.value = 'manual';
mode.onchange = () => {
  if (mode.value === 'automatic' && !confirm('Include saved memories and matching approved journal lessons in AI chat requests in this tab?')) {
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
  const checks = [...choices.querySelectorAll('input:checked:not([data-lesson-id])')];
  const selected = new Set(checks.map(check => check.value));
  checks.forEach(check => { check.checked = false; });
  return current.filter(entry => selected.has(entry));
};
renderSelection();

const stopWords = new Set('about after again also because before being could from have into just more most other should some than that their them then there these they this those through what when where which while will with would your'.split(' '));
function keywords(text) {
  return new Set((text.toLowerCase().match(/[\p{L}\p{N}]{4,}/gu) ?? [])
    .filter(word => !stopWords.has(word)));
}

window.jopeyChatLessons = message => {
  if (mode.value === 'disabled') return [];
  const current = lessons();
  if (mode.value === 'manual') {
    const checks = [...choices.querySelectorAll('input[data-lesson-id]:checked')];
    const selected = new Set(checks.map(check => check.dataset.lessonId));
    checks.forEach(check => { check.checked = false; });
    return current.filter(lesson => selected.has(lesson.id)).slice(0, 3);
  }
  const words = keywords(message);
  return current.map(lesson => {
    const topic = keywords(lesson.title + ' ' + lesson.observations);
    return { lesson, score: [...words].filter(word => topic.has(word)).length };
  }).filter(item => item.score >= 2).sort((a, b) => b.score - a.score)
    .slice(0, 3).map(item => item.lesson);
};
window.addEventListener('jopey-journal-changed', renderSelection);
renderSelection();

// Read mode and selection synchronously for the same outgoing request.
window.jopeyChatLessonContext = message => ({
  learningMode: mode.value,
  learningLessons: window.jopeyChatLessons(message).map(({
    kind, status, title, observations, source, hypothesis, uncertainty, nextCheck,
  }) => ({ kind, status, title, observations, source, hypothesis, uncertainty, nextCheck })),
});
