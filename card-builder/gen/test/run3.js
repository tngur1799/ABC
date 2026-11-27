const fs = require('fs');
const D = require('path').join(__dirname, '..', '..', 'design', 'project') + '/';  // 시안 파일 폴더
function load(f) {
  const html = fs.readFileSync(D + f, 'utf8');
  const js = html.split('data-dc-script')[1].split('>').slice(1).join('>').split('</script>')[0];
  class DCLogic { constructor(p) { this.props = p || {}; } setState(o) { this.state = Object.assign({}, this.state, o); } }
  return new Function('DCLogic', js + '\nreturn Component;')(DCLogic);
}
function run(f, props, st, keys) {
  const C = load(f); const c = new C(props || {}); if (st) c.state = Object.assign({}, c.state, st);
  const v = c.renderVals(); return keys.map(k => typeof v[k] === 'object' ? JSON.stringify(v[k]) : v[k]).join(' | ');
}
const K = ['resultText', 'resultLine', 'capLine'];
const T = (f, p, st) => console.log(f.replace('.dc.html', ''), JSON.stringify(p), JSON.stringify(st || {}), '=>', run(f, p, st, K));
T('CalcGuarantee.dc.html', {}, {}); T('CalcGuarantee.dc.html', {}, { kind: 'other', fee: 500000 }); T('CalcGuarantee.dc.html', {}, { kind: 'youth', inc: 5500 });
T('CalcGuarantee.dc.html', {}, { dep: 35000 }); T('CalcGuarantee.dc.html', {}, { kind: 'other', fee: 300000 });
T('CalcArrears.dc.html', {}, {}); T('CalcArrears.dc.html', {}, { owe: 100 }); T('CalcArrears.dc.html', {}, { owe: 160 }); T('CalcArrears.dc.html', {}, { owe: 0 });
T('CalcLeaseReg.dc.html', {}, {}); T('CalcLeaseReg.dc.html', {}, { way: 'paper', own: 2, etc: 2000 });
T('CalcYouth.dc.html', {}, {}); T('CalcYouth.dc.html', {}, { inc: 220 }); T('CalcYouth.dc.html', {}, { inc: 150 }); T('CalcYouth.dc.html', {}, { inc: 150, pinc: 900 });
T('CalcYouth.dc.html', {}, { born: 1990 }); T('CalcYouth.dc.html', {}, { inc: 100, born: 1995, free: [true] }); T('CalcYouth.dc.html', {}, { rent: 15 });
T('CalcBenefit.dc.html', {}, {}); T('CalcBenefit.dc.html', {}, { inc: 110 }); T('CalcBenefit.dc.html', {}, { inc: 130 }); T('CalcBenefit.dc.html', {}, { reg: '4', size: 4, rent: 35, dep: 0, inc: 290 });
T('CalcBenefit.dc.html', {}, { rent: 25, dep: 0 });
T('CalcLoan.dc.html', {}, {}); T('CalcLoan.dc.html', {}, { age: 40 }); T('CalcLoan.dc.html', {}, { inc: 6000 }); T('CalcLoan.dc.html', {}, { kind: 'newly', inc: 7000, age: 33, dep: 35000 });
T('CalcLoan.dc.html', {}, { area: 'local', dep: 25000 }); T('CalcLoan.dc.html', {}, { age: 23, dep: 20000 }); T('CalcLoan.dc.html', {}, { asset: 40000 });
T('CalcFraud.dc.html', { mode: 'priority' }, {}); T('CalcFraud.dc.html', { mode: 'support' }, {}); T('CalcFraud.dc.html', { mode: 'priority' }, { dep: 60000 });
T('CalcFraud.dc.html', { mode: 'priority' }, { items: [false, true, true, true, true] }); T('CalcFraud.dc.html', { mode: 'priority' }, { items: [true, false, false, true, true] });
T('CalcFraud.dc.html', { mode: 'min' }, {}); T('CalcFraud.dc.html', { mode: 'min' }, { dep: 18000, back: 2000 }); T('CalcFraud.dc.html', { mode: 'min' }, { dep: 9000, back: 4000 });
T('CalcFraud.dc.html', { mode: 'min' }, { kind: 'trust', dep: 15000, aid: 500 });
for (const m of ['trust', 'neighborhood', 'violation', 'agent']) {
  T('CheckDocs.dc.html', { mode: m }, {}); T('CheckDocs.dc.html', { mode: m }, { items: [true, true, true, true] }); T('CheckDocs.dc.html', { mode: m }, { flag: [false] });
}
const C = load('CheckDocs.dc.html'); const c = new C({ mode: 'agent' }); let v = c.renderVals(); v.items[1].pick(); v = c.renderVals(); console.log('pick ->', v.resultText, JSON.stringify(c.state.items));
const F = load('CalcFraud.dc.html'); const f = new F({ mode: 'min' }); v = f.renderVals(); v.kinds[1].pick(); v = f.renderVals(); console.log('kind ->', f.state.kind, v.capLine, v.title);
