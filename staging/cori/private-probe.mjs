// Private test driver. Do not export this function from a public fetch handler.
import gateway from './gateway.mjs';
export function exercise(request, env) {
  const verifier = env.SYNTHETIC_SESSION;
  return gateway.fetch(request,{
    STAGE_ORIGIN:env.STAGE_ORIGIN,
    ASSETS:env.ASSETS,
    SYNTHETIC_SESSION:{fetch(check) {
      const tagged = new Request(check);
      tagged.headers.set('X-Cori-Private-Simulation','fixture-only');
      return verifier.fetch(tagged);
    }}
  });
}
