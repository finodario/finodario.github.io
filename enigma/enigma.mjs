const AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const forward = ["EKMFLGDQVZNTOWYHXUSPAIBRCJ","AJDKSIRUXBLHWTMCQGZNPYFVOE","BDFHJLCPRTXVZNYEIWGAKMUSQO"].map(w=>[...w].map(c=>AZ.indexOf(c)));
const reverse = forward.map(w=>[...AZ].map((_, i)=>w.indexOf(i)));
const reflector = [..."YRUHQSLDPXNGOKMIEBFZCWVJAT"].map(c=>AZ.indexOf(c));
const mod = n => (n % 26 + 26) % 26;
function setup(s) {
  s = s.trim().toUpperCase();
  if (!/^[A-Z]{3}$/.test(s)) throw Error("Inserisca tre lettere A–Z, per esempio AAA.");
  return [...s].map(c=>AZ.indexOf(c));
}
export class Enigma {
  constructor(start="AAA", rings="AAA") { this.pos=setup(start); this.rings=setup(rings); }
  get windows() { return this.pos.map(n=>AZ[n]).join(""); }
  step() {
    const [l,m,r]=this.pos;
    const middle=m===4, right=r===21;
    this.pos=[mod(l+Number(middle)),mod(m+Number(middle||right)),mod(r+1)];
  }
  process(text) {
    const out=[];
    for (const c of text) {
      if (!/^[A-Za-z]$/.test(c)) { out.push(c); continue; }
      this.step();
      let x=AZ.indexOf(c.toUpperCase());
      const off=this.pos.map((v,i)=>v-this.rings[i]);
      for (const i of [2,1,0]) x=mod(forward[i][mod(x+off[i])]-off[i]);
      x=reflector[x];
      for (const i of [0,1,2]) x=mod(reverse[i][mod(x+off[i])]-off[i]);
      out.push(AZ[x]);
    }
    return out.join("");
  }
}
