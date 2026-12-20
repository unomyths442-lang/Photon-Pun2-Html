import test from 'node:test';
import assert from 'node:assert/strict';
import {encodeArguments,decodeValues} from '../src/protocol.js';

test('GpBinaryV18 scalar values round-trip',()=>{
 const values=[null,true,false,'ROOMSCAN',0,1,-255,256,-256,65535,-65535,2147483647,-2147483648,1.25,-0.5];
 assert.deepEqual(decodeValues(encodeArguments(values)),values);
});
test('invalid argument forms and unsupported values fail clearly',()=>{
 assert.throws(()=>encodeArguments({}),/JSON array/);
 assert.throws(()=>encodeArguments([[1,2]]),/Unsupported value/);
 assert.throws(()=>encodeArguments([NaN]),/Unsupported value/);
});
