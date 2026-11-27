import re, sys, json, subprocess
import os
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # gen 폴더(test의 위)
D = os.path.join(os.path.dirname(G), "design", "project") + "/"  # 시안 파일 폴더
sys.path.insert(0, G)
from html.parser import HTMLParser
VOID = {"meta", "link", "br", "img", "input", "hr"}
class P(HTMLParser):
    def __init__(s): super().__init__(); s.st = []; s.err = []
    def handle_starttag(s, t, a):
        if t not in VOID and t != "path": s.st.append(t)
    def handle_startendtag(s, t, a): pass
    def handle_endtag(s, t):
        if t in VOID: return
        if not s.st or s.st[-1] != t: s.err.append((t, s.st[-3:]))
        else: s.st.pop()
for f, props in [("CalcPriority.dc.html", [{}]), ("CalcSenior.dc.html", [{"kind": "multi"}, {"kind": "apt"}]), ("CalcRentTax.dc.html", [{"mode": "year"}, {"mode": "missed"}])]:
    doc = open(D + f, encoding="utf-8").read()
    p = P(); p.feed(doc)
    markup = doc.split('<script type="text/x-dc"')[0]
    holes = set(m.strip() for m in re.findall(r"\{\{([^}]*)\}\}", markup))
    loopvars = set(re.findall(r'as="(\w+)"', markup))
    top = sorted(h for h in holes if h not in ("true", "false") and h.split(".")[0] not in loopvars)
    for pr in props:
        js = "const fs=require('fs');const html=fs.readFileSync('" + D + "%s','utf8');const js=html.split('data-dc-script')[1].split('>').slice(1).join('>').split('</script>')[0];class DCLogic{constructor(p){this.props=p||{}}setState(o){this.state=Object.assign({},this.state,o)}};const C=new Function('DCLogic',js+'\\nreturn Component;')(DCLogic);const v=new C(%s).renderVals();console.log(JSON.stringify(Object.keys(v)))" % (f, json.dumps(pr))
        keys = set(json.loads(subprocess.check_output(["node", "-e", js]).decode()))
        missing = [h for h in top if h not in keys]
        print(f, pr, "tags:", p.err[:3], p.st, "| missing holes:", missing)
    # props JSON
    pj = re.search(r"data-props='([^']*)'", doc).group(1); json.loads(pj)
    print("  props ok:", pj[:80])
