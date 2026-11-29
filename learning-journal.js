const key = 'sophia_journal_entries';
const fields = ['title', 'observations', 'source', 'hypothesis', 'uncertainty', 'nextCheck'];
const byId = id => document.getElementById(id);
let replacing = null;

function entries() {
  const value = JSON.parse(localStorage.getItem(key) ?? '[]');
  if (!Array.isArray(value)) throw new Error('Journal storage has an unexpected format.');
  return value;
}

function approved(entry) {
  return entry?.kind === 'lesson-v1' && typeof entry.id === 'string' &&
    fields.every(field => typeof entry[field] === 'string') &&
    ['open', 'supported'].includes(entry.status) && entry.observations.trim() &&
    (entry.status === 'open' || entry.source.trim());
}

function active(records) {
  const lessons = records.filter(approved);
  const replaced = new Set(lessons.map(lesson => lesson.supersedes));
  return lessons.filter(lesson => !replaced.has(lesson.id));
}

function announce() {
  window.dispatchEvent(new Event('jopey-journal-changed'));
  window.refreshLearningJournal();
}

function setDraft(visible) {
  byId('journalLessonFields').hidden = !visible;
  byId('journalTitle').closest('.field').hidden = visible;
  byId('journalBody').closest('.field').hidden = visible;
  byId('saveJournal').textContent = visible ? 'Approve and save lesson' : 'Save entry';
  byId('journalDraftHeading').textContent = visible ? 'Review lesson draft' : 'New journal entry';
}

function draft(previous = null) {
  replacing = previous?.id ?? null;
  byId('journalContext').textContent = previous
    ? 'Superseding: ' + previous.title + '. The earlier record stays in the journal.'
    : '';
  for (const field of fields) byId('lesson-' + field).value = previous?.[field] ?? '';
  byId('lesson-status').value = 'open';
  byId('journalStatus').textContent = '';
  setDraft(true);
}

byId('draftChatLesson').onclick = () => {
  const exchange = window.jopeyLatestExchange();
  if (!exchange) return;
  draft();
  byId('lesson-title').value = exchange.question.replace(/\s+/g, ' ').slice(0, 120);
  byId('journalContext').textContent =
    'Review context (excluded from the saved lesson)\nYou: ' + exchange.question + '\nJOPEY: ' + exchange.answer;
  window.openLearningJournal();
  byId('lesson-observations').focus();
};

byId('cancelLessonDraft').onclick = () => {
  replacing = null;
  setDraft(false);
  byId('journalContext').textContent = '';
  byId('journalStatus').textContent = 'Lesson draft discarded.';
};

window.jopeySaveLesson = () => {
  if (byId('journalLessonFields').hidden) return false;
  try {
    const values = Object.fromEntries(fields.map(field =>
      [field, byId('lesson-' + field).value.trim()]));
    const status = byId('lesson-status').value;
    if (!['open', 'supported'].includes(status)) throw new Error('Choose an evidence status.');
    if (!values.title || !values.observations || !values.uncertainty || !values.nextCheck) {
      throw new Error('Add a title, observations, uncertainty and a next check.');
    }
    if (status === 'supported' && !values.source) {
      throw new Error('Identify the evidence source before approving a supported lesson.');
    }
    const records = entries();
    if (replacing && !active(records).some(lesson => lesson.id === replacing)) {
      throw new Error('This lesson has already been superseded. Reopen the journal.');
    }
    const lesson = { ...values, kind: 'lesson-v1', id: crypto.randomUUID(),
      time: new Date().toISOString(), status, supersedes: replacing };
    localStorage.setItem(key, JSON.stringify([lesson, ...records]));
    replacing = null;
    setDraft(false);
    announce();
    byId('journalStatus').textContent = 'Approved lesson saved in this browser.';
  } catch (error) {
    byId('journalStatus').textContent = error.message;
  }
  return true;
};

window.jopeyRenderLesson = (entry, content, item, records) => {
  if (!approved(entry)) return false;
  const current = active(records).some(lesson => lesson.id === entry.id);
  for (const [label, field] of [['Observations', 'observations'], ['Evidence source', 'source'],
    ['Hypothesis', 'hypothesis'], ['Uncertainty', 'uncertainty'], ['Next check', 'nextCheck']]) {
    if (!entry[field]) continue;
    const paragraph = document.createElement('p');
    paragraph.textContent = label + ': ' + entry[field];
    content.append(paragraph);
  }
  const status = document.createElement('p');
  const previous = records.find(record => record?.id === entry.supersedes);
  status.textContent = (current ? entry.status : 'Superseded · ' + entry.status) +
    (previous ? ' · Revises ' + previous.title : '');
  content.append(status);
  if (current) {
    const button = document.createElement('button');
    button.className = 'soft-button';
    button.textContent = 'Supersede';
    button.onclick = () => { draft(entry); byId('lesson-observations').focus(); };
    item.append(button);
  }
  return true;
};

window.jopeyApprovedLessons = () => {
  try { return active(entries()); } catch { return []; }
};
window.addEventListener('storage', event => {
  if (event.key === key || event.key === null) announce();
});
window.refreshLearningJournal();
