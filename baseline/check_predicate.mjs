// Evaluate the original predicate on EVM-style shifted 32-byte loads.
import { readFileSync } from 'node:fs';
import { isValidPackedFp5 } from './data/koalabear5.mjs';

const loads = readFileSync(0, 'utf8').trimEnd().split('\n');
const results = loads.map((load, i) => {
  if (!/^[0-9a-f]{64}$/.test(load)) {
    throw new Error(`Invalid load on line ${i + 1}`);
  }
  return isValidPackedFp5(BigInt(`0x${load}`) >> 96n) ? '1' : '0';
});
process.stdout.write(results.join('\n') + '\n');
