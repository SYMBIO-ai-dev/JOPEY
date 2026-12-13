// These trusted cases are installed with the release. Requests cannot set expected answers.
const samples = [
  [], [0], [-1], [1], [-2, 0, 3], [3, 5, 9], [-3, -5, -9], [3, 3, -3],
  [10000, -10000], [0, 0, -9], [42, -17, 0, 1], Array(16).fill(-1), Array(16).fill(1),
];
import {thresholdSpecs} from './thresholds.mjs';
export const SPECIFICATIONS = Object.freeze({
  ...thresholdSpecs(),
  'clamp-list': Object.freeze({ type: 'list-list', version: 1, cases: samples.map(input => [input, input.map(x => Math.max(0, x))]) }),
  'select-positive': Object.freeze({ type: 'list-list', version: 1, cases: samples.map(input => [input, input.filter(x => x > 0)]) }),
  'count-positive': Object.freeze({ type: 'list-number', version: 1, cases: samples.map(input => [input, input.filter(x => x > 0).length]) }),
  'is-negative': Object.freeze({ type: 'number-boolean', version: 1, cases: [-10000, -11, -2, -1, 0, 1, 2, 10, 10000].map(input => [input, input < 0]) }),
});
