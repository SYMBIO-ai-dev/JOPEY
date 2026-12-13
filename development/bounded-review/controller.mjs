import { COMPONENTS, execute, inspect } from './program.mjs';
import { SPECIFICATIONS } from './specifications.mjs';

import {enumerate} from './thresholds.mjs';
export const CONTRACT = 1;
export async function hash(text) {
  return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text))),
    byte => byte.toString(16).padStart(2, '0')).join('');
}
export function knownObjective(objective) {
  return typeof objective === 'string' && Object.hasOwn(SPECIFICATIONS, objective);
}
// Derive candidates from input/output shapes, never from expected test values.
function* candidates(specification) {
  const type = specification.type;
  if (type.startsWith('threshold-')) { yield* enumerate(type); return; }
  const input = ['input'];
  const item = ['item'];
  const zero = ['literal', 0];
  if (type === 'number-boolean') {
    yield ['less', zero, input];
    yield ['equal', input, zero];
    yield ['less', input, zero];
    return;
  }
  if (type === 'list-number') yield ['length', input];
  else yield input;
  for (const component of ['positive', 'nonnegative']) {
    const application = ['call', component, item];
    for (const operation of ['filter', 'map']) {
      const result = [operation, input, application];
      yield type === 'list-number' ? ['length', result] : result;
    }
  }
}
export async function develop(objective) {
  if (!knownObjective(objective)) throw new Error('OBJECTIVE_UNSUPPORTED');
  const specification = SPECIFICATIONS[objective];
  const provenance = { contract: CONTRACT, objective, version: specification.version,
    specificationSha256: await hash(JSON.stringify(specification)) };
  const attempts = [];
  for (const program of candidates(specification)) {
    const source = JSON.stringify(program);
    const sourceSha256 = await hash(source);
    const failures = [];
    for (const [index, [input, expected]] of specification.cases.entries()) {
      try {
        if (JSON.stringify(execute(program, input)) !== JSON.stringify(expected)) failures.push([index, 'MISMATCH']);
      } catch (error) { failures.push([index, error.message]); }
    }
    attempts.push({ sourceSha256, failures });
    if (failures.length === 0) {
      const dependencies = [];
      for (const component of inspect(program)) {
        dependencies.push({ component, sha256: await hash(JSON.stringify(COMPONENTS[component])) });
      }
      return { status: 'VERIFIED_BOUNDED', provenance, source, sourceSha256, dependencies,
        tests: specification.cases.length, attempts };
    }
  }
  return { status: 'FAILED', provenance, attempts };
}
