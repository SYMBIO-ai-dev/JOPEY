/* JOPEY 5.6.0 owner-only control. The local marker controls display
   only. Real authentication is enforced by the production Worker.
   Initial owner entry: https://jopey.uk/#owner-sign-in */
(() => {
  'use strict';
  const ORIGIN = 'https://api.jopey.uk';
  const MARKER = 'jopey_owner_ui_optin_v1';
  const ENTRY = '#owner-sign-in';
  const el = id => document.getElementById(id);
  const button = el('jopeyOwnerButton');
  const panel = el('jopeyOwnerPanel');
  const keyField = el('jopeyOwnerKey');
  const status = el('jopeyOwnerStatus');
  const close = el('jopeyOwnerClose');
  const submit = el('jopeyOwnerSubmit');
  const recovery = el('jopeyOwnerRecovery');
  if (!button || !panel || !keyField || !status || !close || !submit || !recovery) return;
  let token = null;
  let expires = 0;
  let busy = false;
  const hasSession = () => Boolean(token && expires > Math.floor(Date.now() / 1000));
  const known = () => { try { return localStorage.getItem(MARKER) === '1'; } catch { return false; } };
  const remember = () => { try { localStorage.setItem(MARKER, '1'); } catch { /* session still works */ } };
  const show = message => { status.textContent = message; panel.hidden = false; keyField.value = ''; if (!hasSession()) keyField.focus(); };
  const hide = () => { panel.hidden = true; keyField.value = ''; status.textContent = ''; };
  const forgetSession = () => { token = null; expires = 0; keyField.value = ''; };
  const refresh = () => {
    button.hidden = !known();
    button.textContent = hasSession() ? 'Sign Out' : 'Sign In';
    button.setAttribute('aria-label', hasSession() ? 'Sign Out of JOPEY' : 'Owner Sign In to JOPEY');
    recovery.hidden = !hasSession();
    submit.hidden = hasSession();
    keyField.hidden = hasSession();
  };
  const request = async (route, method = 'GET', data) => {
    const headers = {};
    if (data !== undefined) headers['Content-Type'] = 'application/json';
    if (hasSession()) headers.Authorization = 'Bearer ' + token;
    const response = await fetch(ORIGIN + '/account/' + route, {
      method, mode: 'cors', credentials: 'omit', cache: 'no-store', redirect: 'error',
      referrerPolicy: 'no-referrer', headers,
      body: data === undefined ? undefined : JSON.stringify(data)
    });
    const value = await response.json().catch(() => ({ error: 'INVALID_RESPONSE' }));
    if (!response.ok) throw Error(value.error || 'HTTP ' + response.status);
    return value;
  };
  window.jopeyRunOwnerTool = async command => {
    if (busy || !hasSession()) throw Error('Sign in to your personal JOPEY account first.');
    busy = true;
    const session = token;
    try {
      const reply = await request('develop','POST',{command,seq:crypto.randomUUID()});
      if (token !== session || !hasSession()) throw Error('Session expired.');
      const result = reply?.result;
      if (result?.state === 'VERIFIED_REASONING' && Array.isArray(result.steps)) return result;
      if (result?.state === 'VERIFIED_BOUNDED' && result.receipt &&
          typeof result.evidence?.source === 'string') return result;
      throw Error('Invalid owner tools response.');
    } finally { busy = false; }
  };
  async function signOut() {
    if (busy) return;
    busy = true;
    try {
      await request('sign-out', 'POST', {});
      forgetSession();
      refresh();
      hide();
    } catch {
      // Preserve the session on a network failure so revocation can be retried.
      status.textContent = 'Sign Out could not be confirmed. Retry Sign Out before leaving this device.';
      panel.hidden = false;
    } finally { busy = false; }
  }
  async function signIn() {
    if (busy) return;
    const accessKey = keyField.value;
    if (!/^[a-f0-9]{64}$/.test(accessKey)) { status.textContent = 'Enter your private 64-character Owner access key.'; return; }
    busy = true;
    submit.disabled = true;
    try {
      const result = await request('sign-in', 'POST', { accessKey });
      if (typeof result.session !== 'string' || !/^[a-f0-9]{64}$/.test(result.session) || !Number.isInteger(result.expiresAt) || result.expiresAt <= Math.floor(Date.now() / 1000)) throw Error('INVALID_SESSION');
      token = result.session;
      expires = result.expiresAt;
      const state = await request('private-state');
      if (!state.document || state.document.memoryMode !== 'manual' || !Array.isArray(state.document.memories) || state.document.memories.length !== 9) {
        forgetSession(); throw Error('NINE_MEMORY_RECOVERY_NOT_VERIFIED');
      }
      remember();
      status.textContent = 'Signed in. Nine encrypted memories verified; Manual mode.';
      keyField.value = '';
      refresh();
    } catch (error) {
      forgetSession();
      status.textContent = 'Sign In stopped: ' + error.message;
      refresh();
    } finally { busy = false; submit.disabled = false; keyField.value = ''; }
  }
  button.addEventListener('click', () => { if (hasSession()) signOut(); else show('Private Owner Sign In'); });
  submit.addEventListener('click', signIn);
  keyField.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); signIn(); } });
  recovery.addEventListener('click', async () => {
    if (!hasSession() || busy) return;
    try {
      const state = await request('private-state');
      status.textContent = state.document?.memoryMode === 'manual' && state.document.memories?.length === 9 ?
        'Nine encrypted memories verified; Manual mode; revision ' + state.revision + '.' : 'Recovery verification failed.';
    } catch (error) { status.textContent = 'Recovery check failed: ' + error.message; }
  });
  close.addEventListener('click', hide);
  panel.addEventListener('keydown', e => { if (e.key === 'Escape') hide(); });
  if (location.hash === ENTRY) {
    history.replaceState(history.state, '', location.pathname + location.search);
    show('Private Owner Sign In');
  }
  // Neither access key nor bearer token is ever stored in localStorage or a URL.
  window.addEventListener('pagehide', forgetSession);
  refresh();
})();