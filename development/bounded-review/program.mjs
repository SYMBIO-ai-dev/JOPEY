// Programs are JSON expressions. The interpreter has no host capabilities.
export const LIMITS = Object.freeze({ nodes: 64, depth: 12, steps: 512, items: 16, integer: 10000 });
const ARITY = Object.freeze({
  literal: 1, input: 0, item: 0, add: 2, multiply: 2, less: 2, equal: 2,
  choose: 3, map: 2, filter: 2, sum: 1, length: 1, call: 2,
});
export const COMPONENTS = Object.freeze({
  nonnegative: Object.freeze(['choose', Object.freeze(['less', Object.freeze(['input']), Object.freeze(['literal', 0])]),
    Object.freeze(['literal', 0]), Object.freeze(['input'])]),
  positive: Object.freeze(['less', Object.freeze(['literal', 0]), Object.freeze(['input'])]),
});
function fail(code) { throw new Error(code); }
function scalar(value) {
  if (typeof value === 'boolean') return value;
  return integer(value);
}
function integer(value) {
  if (!Number.isSafeInteger(value) || Math.abs(value) > LIMITS.integer) fail('INTEGER_LIMIT');
  return value;
}
function boolean(value) {
  if (typeof value !== 'boolean') fail('BOOLEAN_REQUIRED');
  return value;
}
function list(value) {
  if (!Array.isArray(value) || value.length > LIMITS.items) fail('LIST_LIMIT');
  return value;
}
export function inspect(program) {
  let nodes = 0;
  const dependencies = new Set();
  function visit(node, depth, insideList) {
    if (++nodes > LIMITS.nodes || depth > LIMITS.depth) fail('PROGRAM_LIMIT');
    if (!Array.isArray(node) || typeof node[0] !== 'string' || !Object.hasOwn(ARITY, node[0])
      || node.length !== ARITY[node[0]] + 1) fail('PROGRAM_INVALID');
    const [op, first, second] = node;
    if (op === 'literal') { scalar(first); return; }
    if (op === 'item' && !insideList) fail('ITEM_SCOPE');
    if (op === 'call') {
      if (typeof first !== 'string' || !Object.hasOwn(COMPONENTS, first)) fail('COMPONENT_UNKNOWN');
      dependencies.add(first);
      visit(second, depth + 1, insideList);
      return;
    }
    for (let index = 1; index < node.length; index++) {
      visit(node[index], depth + 1, insideList || (index === 2 && (op === 'map' || op === 'filter')));
    }
  }
  visit(program, 0, false);
  return [...dependencies].sort();
}
export function execute(program, input) {
  inspect(program);
  const cleanInput = Array.isArray(input) ? Array.from(list(input), scalar) : scalar(input);
  let steps = LIMITS.steps;
  function run(node, value, item) {
    if (--steps < 0) fail('INSTRUCTION_LIMIT');
    const [op, first, second, third] = node;
    const evaluate = child => run(child, value, item);
    switch (op) {
      case 'input': return value;
      case 'item': return item;
      case 'literal': return first;
      case 'choose': return evaluate(boolean(evaluate(first)) ? second : third);
      case 'add': return integer(integer(evaluate(first)) + integer(evaluate(second)));
      case 'multiply': return integer(integer(evaluate(first)) * integer(evaluate(second)));
      case 'less': return integer(evaluate(first)) < integer(evaluate(second));
      case 'equal': return scalar(evaluate(first)) === scalar(evaluate(second));
      case 'map': return list(evaluate(first)).map(entry => scalar(run(second, value, entry)));
      case 'filter': return list(evaluate(first)).filter(entry => boolean(run(second, value, entry)));
      case 'sum': return list(evaluate(first)).reduce((sum, entry) => integer(sum + integer(entry)), 0);
      case 'length': return list(evaluate(first)).length;
      case 'call': return run(COMPONENTS[first], scalar(evaluate(second)), undefined);
      default: fail('PROGRAM_INVALID');
    }
  }
  return run(program, cleanInput, undefined);
}
