/* JOPEY — experimental browser Piper bridge. Candidate only, NOT production audited.
 * No account, memory or chat APIs. All speech engine assets must be same-origin.
 * No model is loaded until speak() is explicitly invoked.
 */
export class PiperVoiceBridge {
  constructor({
    loadEngine = () => import('./cori-isolated.mjs'),
    AudioCtor = globalThis.Audio,
    URLApi = globalThis.URL,
    voiceId = 'en_GB-cori-medium',
  } = {}) {
    this.loadEngine = loadEngine;
    this.AudioCtor = AudioCtor;
    this.URLApi = URLApi;
    this.voiceId = voiceId;
    this.generation = 0;
    this.audio = null;
    this.audioUrl = null;
    this.busy = false;
  }
  isSpeaking() { return this.busy || Boolean(this.audio && !this.audio.paused); }
  _release() {
    if (this.audio) {
      this.audio.onended = null;
      this.audio.onerror = null;
      this.audio.pause();
      this.audio.removeAttribute?.('src');
      this.audio = null;
    }
    if (this.audioUrl) {
      this.URLApi.revokeObjectURL(this.audioUrl);
      this.audioUrl = null;
    }
  }
  stop() {
    this.pending?.abort();
    this.pending=null;
    ++this.generation;
    this.busy = false;
    this._release();
  }
  async speak(text, callbacks = {}) {
    if (typeof text !== 'string' || !text.trim()) throw new Error('EMPTY_SPEECH_TEXT');
    if (text.length > 3000) throw new Error('SPEECH_TEXT_TOO_LONG');
    this.stop();
    const generation = this.generation;
    this.busy = true;
    const active = () => generation === this.generation;
    try {
      const engine = await this.loadEngine();
      if (!active()) return { status: 'cancelled' };
      if (typeof engine?.predict !== 'function') throw new Error('PIPER_PREDICT_UNAVAILABLE');
      this.pending=new AbortController();
      const blob = await engine.predict({ text, voiceId: this.voiceId, signal:this.pending.signal });
      if(active())this.pending=null;
      if (!active()) return { status: 'cancelled' };
      if (!(blob instanceof Blob) || blob.size < 44) throw new Error('INVALID_PIPER_AUDIO');
      this.audioUrl = this.URLApi.createObjectURL(blob);
      this.audio = new this.AudioCtor(this.audioUrl);
      this.audio.onended = () => {
        if (!active()) return;
        this.busy = false;
        this._release();
        callbacks.onEnd?.();
      };
      this.audio.onerror = () => {
        if (!active()) return;
        this.busy = false;
        this._release();
        callbacks.onError?.(new Error('PIPER_AUDIO_PLAYBACK_FAILED'));
      };
      await this.audio.play();
      if (!active()) return { status: 'cancelled' };
      this.busy = false;
      callbacks.onStart?.();
      return { status: 'playing' };
    } catch (error) {
      if (!active()) return { status: 'cancelled' };
      this.busy = false;
      this._release();
      throw error;
    }
  }
}
