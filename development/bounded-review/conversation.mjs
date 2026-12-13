import { knownObjective } from './controller.mjs';
import { objectiveFor } from './thresholds.mjs';
import { validId } from './journal.mjs';

// Internal adapter. The host must validate the owner session and supply the private transport.
export async function handleOwnerDevelopment(message, context) {
  if (typeof message !== 'string' || !message.startsWith('/develop ')) return { handled: false };
  if (context?.ownerVerified !== true || typeof context.programmingRequest !== 'function') {
    return { handled: true, error: 'DEVELOPMENT_UNAVAILABLE' };
  }
  const request = /^\/develop build ([a-z0-9-]{8,48}) (.{1,80})$/.exec(message);
  const derived = request && objectiveFor(request[2]);
  if (derived) message = '/develop build '+request[1]+' '+derived;
  const [action, id, objective, ...extra] = message.slice(9).trim().split(/\s+/);
  if (!validId(id) || extra.length || !(
    (action === 'build' && knownObjective(objective)) || (action === 'recall' && objective === undefined)
  )) return { handled: true, error: 'REQUEST_INVALID' };
  const command = action === 'build' ? { operation: action, id, objective } : { operation: action, id };
  return { handled: true, result: await context.programmingRequest(command) };
}
