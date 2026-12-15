import {WorkerEntrypoint} from 'cloudflare:workers';
import {exercise} from './private-probe.mjs';
export {default} from './gateway.mjs';

// Only a private Cloudflare service binding can select this named entrypoint.
// Restrict it to the harmless probe inventory. Never serve a real file here.
export class SyntheticProbe extends WorkerEntrypoint {
  async fetch(request) {
    const result = await exercise(request,this.env);
    if (![200,206].includes(result.status)) return new Response(null,{status:403});
    if (request.method==='HEAD') return new Response(null,{status:result.status});
    const body = await result.text();
    if (result.status===206 ? body!=='C' : !/^CORI-INERT-[a-f0-9]{64}\n$/.test(body)) {
      return new Response(null,{status:403});
    }
    return new Response(body,{status:result.status,headers:result.headers});
  }
}
