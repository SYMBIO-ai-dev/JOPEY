/* Independent, fail-open speech coordinator. No network or secrets.
 * The caller supplies a browser-speech fallback and an optional Piper loader.
 */
export class PiperFallbackCoordinator {
  constructor({loadBridge, fallback, timeoutMs=12000, timerSet=(callback,ms)=>globalThis.setTimeout(callback,ms), timerClear=id=>globalThis.clearTimeout(id)}={}) {
    if(typeof loadBridge!=='function'||typeof fallback!=='function')throw Error('INVALID_COORDINATOR');
    this.loadBridge=loadBridge;this.fallback=fallback;this.timeoutMs=timeoutMs;
    this.timerSet=timerSet;this.timerClear=timerClear;this.generation=0;this.bridge=null;
  }
  isSpeaking(){return Boolean(this.bridge?.isSpeaking());}
  stop(){++this.generation;this.bridge?.stop();this.bridge=null;}
  async speak(text, callbacks={}){
    this.stop();
    const id=this.generation;
    const active=()=>this.generation===id;
    let timer;
    const useFallback=(reason)=>{
      if(!active())return {status:'cancelled'};
      this.stop();
      this.fallback(text,reason);
      return {status:'fallback'};
    };
    try{
      const work=(async()=>{
        const bridge=await this.loadBridge();
        if(!active()){bridge?.stop?.();return {status:'cancelled'};}
        this.bridge=bridge;
        return bridge.speak(text,{
          onStart:()=>{if(active())callbacks.onStart?.();},
          onEnd:()=>{if(active())callbacks.onEnd?.();},
          onError:error=>{if(active())useFallback(error);}
        });
      })();
      // A stalled local model initialization must not leave visitor speech silent forever.
      const deadline=new Promise((_,reject)=>{
        timer=this.timerSet(()=>reject(Error('PIPER_TIMEOUT')),this.timeoutMs);
      });
      const result=await Promise.race([work,deadline]);
      return active()?result:{status:'cancelled'};
    }catch(error){return useFallback(error);}
    finally{if(timer!==undefined)this.timerClear(timer);}
  }
}
