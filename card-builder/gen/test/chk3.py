import re, sys, json, subprocess
import os
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # gen 폴더(test의 위)
D = os.path.join(os.path.dirname(G), "design", "project") + "/"  # 시안 파일 폴더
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
FILES = [("CalcGuarantee.dc.html", [{}]), ("CalcArrears.dc.html", [{}]), ("CalcLeaseReg.dc.html", [{}]), ("CalcYouth.dc.html", [{}]),
         ("CalcBenefit.dc.html", [{}]), ("CalcLoan.dc.html", [{}]), ("CalcFraud.dc.html", [{"mode": "priority"}, {"mode": "support"}, {"mode": "min"}]),
         ("CheckDocs.dc.html", [{"mode": m} for m in ["trust", "neighborhood", "violation", "agent"]])]
ok = True
for f, props in FILES:
    doc = open(D + f, encoding="utf-8").read()
    p = P(); p.feed(doc)
    markup = doc.split('<script type="text/x-dc"')[0]
    holes = set(m.strip() for m in re.findall(r"\{\{([^}]*)\}\}", markup))
    loopvars = set(re.findall(r'as="(\w+)"', markup))
    top = sorted(h for h in holes if h not in ("true", "false") and h.split(".")[0] not in loopvars)
    pj = re.search(r"data-props='([^']*)'", doc).group(1); json.loads(pj)
    for pr in props:
        js = "const fs=require('fs');const html=fs.readFileSync('" + D + "%s','utf8');const js=html.split('data-dc-script')[1].split('>').slice(1).join('>').split('</script>')[0];class DCLogic{constructor(p){this.props=p||{}}setState(o){this.state=Object.assign({},this.state,o)}};const C=new Function('DCLogic',js+'\\nreturn Component;')(DCLogic);const v=new C(%s).renderVals();console.log(JSON.stringify(Object.keys(v)))" % (f, json.dumps(pr))
        try:
            keys = set(json.loads(subprocess.check_output(["node", "-e", js], stderr=subprocess.STDOUT).decode()))
        except subprocess.CalledProcessError as e:
            print("JS ERROR", f, pr, e.output.decode()[:400]); ok = False; continue
        missing = [h for h in top if h not in keys]
        if p.err or p.st or missing: ok = False
        print(f, pr, "tags:", p.err[:3], p.st, "| missing:", missing)
print("ALL OK" if ok else "PROBLEMS")
