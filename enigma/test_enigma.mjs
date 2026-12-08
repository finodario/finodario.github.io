import assert from "node:assert/strict";
import { Enigma } from "./enigma.mjs";
assert.equal(new Enigma().process("AAAAA"),"BDZGO");
const stepping=new Enigma("ADU");
assert.deepEqual(Array.from({length:4},()=>{stepping.step();return stepping.windows;}),["ADV","AEW","BFX","BFY"]);
const text="ENIGMA: CIAO, È L’ORA!";
assert.equal(new Enigma("ETN","BCD").process(new Enigma("ETN","BCD").process(text)),text);
assert.throws(()=>new Enigma("A4A"));
console.log("4 verifiche JavaScript superate.");
