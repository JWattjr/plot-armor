import test from 'node:test';
import assert from 'node:assert/strict';
import {transactionFees} from '../lib/fees.js';

test('StudioNet submissions use the quoted distribution and ten times feeValue',()=>{
  const distribution={leader:300,validator:600};
  assert.deepEqual(transactionFees({distribution,feeValue:17n}),{distribution,feeValue:170n});
});

test('StudioNet fee quoting rejects invalid negative values',()=>{
  assert.throws(()=>transactionFees({distribution:{},feeValue:-1n}),/invalid fee estimate/i);
});
