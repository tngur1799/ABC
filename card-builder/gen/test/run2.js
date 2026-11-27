const fs = require('fs');
const D = require('path').join(__dirname, '..', '..', 'design', 'project') + '/';  // 시안 파일 폴더
function load(f) {
  const html = fs.readFileSync(D + f, 'utf8');
  const js = html.split('data-dc-script')[1].split('>').slice(1).join('>').split('</script>')[0];
  class DCLogic { constructor(p) { this.props = p || {}; } setState(o) { this.state = Object.assign({}, this.state, o); } }
  return new Function('DCLogic', js + '\nreturn Component;')(DCLogic);
}
function run(f, props, st, keys) {
  const C = load(f); const c = new C(props || {});
  if (st) c.state = Object.assign({}, c.state, st);
  const v = c.renderVals();
  return keys.map(k => typeof v[k] === 'object' ? JSON.stringify(v[k]) : v[k]).join(' | ');
}
const P = (st) => console.log('P', JSON.stringify(st), '=>', run('CalcPriority.dc.html', { tone: '#1F5A46' }, st, ['resultText', 'resultLine', 'periodLabel']));
P({}); P({ region: 'gwamil' }); P({ region: 'gwamil', dep: 23000 });
P({ region: 'other', dep: 8000, none: false, date: '2018-08-15' });
P({ region: 'gwamil', dep: 8000, none: false, date: '2018-08-15' });
P({ region: 'seoul', dep: 11000, none: false, date: '2017-05-01' });
P({ none: false, date: '2009-01-01' }); P({ none: false, date: '' });
P({ dep: 9000, none: false, date: '2015-01-01' }); P({ region: 'metro', dep: 5000, none: false, date: '2012-06-01' });
P({ region: 'gimpo', dep: 14000, none: false, date: '2023-02-21' }); P({ region: 'gimpo', dep: 14000, none: false, date: '2023-02-20' });
P({ region: 'sejong', dep: 4000, none: false, date: '2015-06-01' }); P({ region: 'icheon', dep: 6500, none: false, date: '2020-01-01' });
const S = (props, st) => console.log('S', JSON.stringify(props), JSON.stringify(st || {}), '=>', run('CalcSenior.dc.html', props, st, ['resultText', 'resultLine', 'capLine', 'resultColor']));
S({ kind: 'multi' }); S({ kind: 'apt' }); S({ kind: 'multi' }, { price: 50000, loan: 20000, prior: 30000, dep: 10000 });
S({ kind: 'apt' }, { price: 0 }); S({ kind: 'apt' }, { dep: 33000 }); S({ kind: 'apt' }, { loan: 26000 });
const C = load('CalcSenior.dc.html'); const c = new C({ kind: 'multi' }); console.log(JSON.stringify(c.renderVals().howRows.map(r => r.label + '=' + r.value)));
const T = (props, st) => console.log('T', JSON.stringify(props), JSON.stringify(st || {}), '=>', run('CalcRentTax.dc.html', props, st, ['title', 'resultText', 'resultLine']));
T({ mode: 'year' }); T({ mode: 'year' }, { pay: 6000, rent: 100 }); T({ mode: 'year' }, { pay: 9000 }); T({ mode: 'year' }, { months: 5 });
T({ mode: 'missed' }); T({ mode: 'missed' }, { y2021: true, y2022: true, y2023: true }); T({ mode: 'missed' }, { pay: 7500, y2021: true, y2022: true, y2023: true });
const R = load('CalcRentTax.dc.html'); const r = new R({ mode: 'missed' }); console.log(JSON.stringify(r.renderVals().yearRows.map(y => y.label + ' ' + y.amt + ' ' + y.until)));
// toggles
const t = new (load('CalcPriority.dc.html'))({}); let v = t.renderVals(); v.toggleHow(); v = t.renderVals(); console.log('how', v.how, v.why, v.howExpanded); v.toggleWhy(); v = t.renderVals(); console.log('why', v.how, v.why); v.toggleWhy(); v = t.renderVals(); console.log('closed', v.how, v.why);
v.toggleNone(); v = t.renderVals(); console.log('none off ->', v.hasMortgage, v.resultText);
