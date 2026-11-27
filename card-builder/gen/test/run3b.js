const fs = require('fs');
const D = require('path').join(__dirname, '..', '..', 'design', 'project') + '/';  // 시안 파일 폴더
function load(f) {
  const html = fs.readFileSync(D + f, 'utf8');
  const js = html.split('data-dc-script')[1].split('>').slice(1).join('>').split('</script>')[0];
  class DCLogic { constructor(p) { this.props = p || {}; } setState(o) { this.state = Object.assign({}, this.state, o); } }
  return new Function('DCLogic', js + '\nreturn Component;')(DCLogic);
}
const T = (f, p, st) => { const C = load(f); const c = new C(p); c.state = Object.assign({}, c.state, st); const v = c.renderVals(); console.log(f, JSON.stringify(st), '=>', v.resultText, '|', v.resultLine, '|', v.capLine); };
T('CalcFraud.dc.html', { mode: 'min' }, { dep: 60000 });
T('CalcBenefit.dc.html', {}, { inc: 122, rent: 30, dep: 0, reg: '4' });
T('CalcBenefit.dc.html', {}, { rent: 200, dep: 0, inc: 50 });
