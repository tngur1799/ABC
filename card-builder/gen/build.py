import html, math, json, sys
import os
G = os.path.dirname(os.path.abspath(__file__))  # 이 프로그램이 있는 gen 폴더
D = os.path.join(os.path.dirname(G), "design", "project") + "/"  # 시안 파일 폴더(gen 옆의 design/project)
sys.path.insert(0, G)
from data import CARDS, CASES, SKIP_CASE, BESPOKE

OUT = D.rstrip("/")
E = lambda s: html.escape(str(s), quote=True)

TONES = {"계약 전": "#1F5A46", "계약할 때": "#2D5F6E", "살면서": "#6B5417",
         "이사·계약 끝": "#1F3C68", "문제가 생겼을 때": "#8A2F2A", "지원·혜택": "#5B3F7A"}
GROUP_ORDER = ["계약 전", "계약할 때", "살면서", "이사·계약 끝", "문제가 생겼을 때", "지원·혜택"]
KIND = {  # 제목, 세 줄 이름, 작은 표시, 우선순위
    "분쟁조정": ("실제 조정 사례", ("상황", "판단", "결과"), "조정 사례", 0),
    "판례": ("실제 판결", ("상황", "판단", "결과"), "판결", 1),
    "이용 예시": ("실제 이용 예시", ("상황", "제도", "결과"), "이용 예시", 2),
    "상담": ("실제 상담 사례", ("질문", "답변", "정리"), "상담 사례", 3),
    "언론·통계": ("실제 보도", ("상황", "내용", "결과"), "보도", 4),
}
LINKTXT = {"사례집 내려받기": "사례집 원문 보기", "조정사례 게시판": "조정사례 게시판 보기", "게시글": "게시글 원문 보기",
           "기사": "기사 원문 보기", "보도": "보도 원문 보기", "보도자료": "보도자료 원문 보기", "판결문": "판결문 보기",
           "판례 전문": "판례 전문 보기", "정리 글": "정리 글 보기", "HUG 안내": "HUG 안내 보기"}
NO_CALC = {"없음", "없음(요청 방법 안내)"}

CALC = {n: ("CalcDate", ' focus="%d"' % n, 2620 if n == 30 else 2380) for n in (5, 19, 20, 23, 24, 25, 26, 27, 29, 30, 49)}
CALC.update({16: ("CalcFee", ' mode="cap"', 1260), 17: ("CalcFee", ' mode="refund"', 1340),
             18: ("CalcDouble", "", 1310), 28: ("CalcRaise", "", 1200), 48: ("CalcLate", "", 1410)})
H2 = json.load(open(os.path.join(G, "heights2.json")))
CALC.update({9: ("CalcPriority", "", H2["CalcPriority"]),
             2: ("CalcSenior", ' kind="multi"', H2["CalcSenior"]), 11: ("CalcSenior", ' kind="multi"', H2["CalcSenior"]),
             10: ("CalcSenior", ' kind="apt"', H2["CalcSenior"]),
             38: ("CalcRentTax", ' mode="year"', H2["CalcRentTax-year"]), 39: ("CalcRentTax", ' mode="missed"', H2["CalcRentTax-missed"])})
H3 = json.load(open(os.path.join(G, "heights3.json")))
CALC.update({15: ("CalcGuarantee", "", H3["CalcGuarantee"]), 37: ("CalcArrears", "", H3["CalcArrears"]),
             46: ("CalcLeaseReg", "", H3["CalcLeaseReg"]), 61: ("CalcYouth", "", H3["CalcYouth"]),
             62: ("CalcBenefit", "", H3["CalcBenefit"]), 64: ("CalcLoan", "", H3["CalcLoan"]),
             59: ("CalcFraud", ' mode="priority"', H3["CalcFraud-check"]), 60: ("CalcFraud", ' mode="support"', H3["CalcFraud-check"]),
             65: ("CalcFraud", ' mode="min"', H3["CalcFraud-min"]),
             6: ("CheckDocs", ' mode="trust"', H3["CheckDocs-trust"]), 7: ("CheckDocs", ' mode="neighborhood"', H3["CheckDocs-neighborhood"]),
             8: ("CheckDocs", ' mode="violation"', H3["CheckDocs-violation"]), 14: ("CheckDocs", ' mode="agent"', H3["CheckDocs-agent"])})
LAW = lambda name, art: "https://www.law.go.kr/" + __import__("urllib.parse").parse.quote("법령/%s/%s" % (name, art))
GUIDE = {  # 계산기 대신 공식 화면으로 안내하는 카드: 제목, 설명, 근거, 링크 글, 링크
    22: ("지금 전환율 상한은 연 5.25%입니다",
         "한국은행 기준금리 연 3.25%(2026년 11월 26일 결정)에 2%p를 더한 값이 연 10%보다 낮아 이 값이 상한입니다. 예를 들어 보증금 1천만 원을 월세로 바꾸면 월세는 4만 3,750원까지만 올릴 수 있습니다(1천만 원 × 5.25% ÷ 12). 기준금리가 바뀌면 상한도 바뀌니 바꾸기 전에 다시 확인하십시오.",
         "주택임대차보호법 제7조의2, 같은 법 시행령 제9조", "한국은행 기준금리 확인하기", "https://www.bok.or.kr/portal/singl/baseRate/list.do?dataSeCd=01&amp;menuNo=200643"),
    40: ("공제받을 금액은 홈택스에서 확인하십시오",
         "한 해 동안 갚은 전세대출 원리금의 40%를, 주택청약저축 공제와 합쳐 연 400만 원까지 근로소득에서 뺍니다. 무주택 세대주, 국민주택규모 이하 주택, 대출 시기 같은 요건이 있어 대상인지와 금액은 홈택스 연말정산 간소화 자료와 미리보기에서 확인하시는 편이 정확합니다.",
         "소득세법 제52조 제4항, 같은 법 시행령 제112조", "홈택스 열기", "https://www.hometax.go.kr/"),
    42: ("관리비 예치금은 집주인에게 돌려받습니다",
         "관리비 예치금은 관리사무소가 집 소유자에게서 받는 돈이고, 소유자가 바뀔 때 돌려줍니다. 입주할 때 세입자가 대신 냈다면 이사 나갈 때 집주인에게 돌려받으시면 됩니다. 관리사무소에서 예치금 납부 확인서를 받아 보증금과 함께 정산하십시오.",
         "공동주택관리법 제24조", "공동주택관리법 제24조 보기", LAW("공동주택관리법", "제24조")),
    54: ("전자소송으로 신청하면 인지대가 줄어듭니다",
         "지급명령 인지대는 같은 금액으로 소송할 때의 10분의 1이고, 대법원 전자소송으로 내면 여기서 10%가 더 줄어듭니다. 신청서를 쓰면 인지대와 송달료가 계산돼 나오니, 낼 금액은 신청 화면에서 확인하십시오. 집주인이 2주 안에 이의하면 소송으로 넘어가고 모자란 인지대를 더 냅니다.",
         "민사소송 등 인지법 제7조, 민사소송법 제470조·제472조", "대법원 전자소송 열기", "https://ecfs.scourt.go.kr/"),
}

def fname(n):
    return BESPOKE.get(n, "Card%02d.dc.html" % n)

# ---------- 높이 어림 ----------
def cw(ch, fs):
    o = ord(ch)
    if 0xAC00 <= o <= 0xD7A3 or 0x3130 <= o <= 0x318F or 0x4E00 <= o <= 0x9FFF: return fs * 0.98
    if ch == " ": return fs * 0.28
    if ch in ".,·:;'\"()[]~-/%!?‘’“”「」": return fs * 0.4
    if ch.isdigit(): return fs * 0.58
    if ch.isascii(): return fs * 0.62
    return fs * 0.98
def lines(t, fs, w):
    tot = sum(cw(c, fs) for c in t)
    return max(1, math.ceil(tot * 1.06 / w))

# ---------- 사례 고르기 ----------
def cases_for(n):
    out = []
    for i, c in enumerate(CASES):
        nums = [int(x) for x in c[7].split(",") if x.strip()]
        if n in nums:
            out.append((nums.index(n), KIND[c[1]][3], i, c))
    out.sort(key=lambda x: x[:3])
    return [x[3] for x in out]

def src_text(c):
    return c[2] + (" %s쪽" % c[3] if c[3] else "")

CHEV_CASE = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true" style="flex-shrink: 0; transform: rotate({{caseDeg}}deg)"><path d="M4 6l4 4 4-4" stroke="#55605A" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def case_section(n, tone):
    cs = cases_for(n)
    if n in SKIP_CASE or not cs:
        return "", 0
    main, rest = cs[0], cs[1:4]
    head, labels, _, _ = KIND[main[1]]
    shown = 1 + len(rest)
    h = 2 + 52 + 1
    rows = []
    for j, (lab, txt) in enumerate(zip(labels, main[4:7])):
        last = j == 2
        rows.append('            <div style="display: flex; gap: 12px; padding: 12px 14px%s">\n'
                    '              <dt style="width: 40px; flex-shrink: 0; font-size: 13px; font-weight: 600; color: %s">%s</dt>\n'
                    '              <dd style="margin: 0; font-size: 14px; line-height: 1.6">%s</dd>\n'
                    '            </div>' % ("" if last else "; border-bottom: 1px solid #ECEFE9", tone, E(lab), E(txt)))
        h += 24 + lines(txt, 14, 228) * 22.4 + (0 if last else 1)
    h += 20 + lines("출처: " + src_text(main), 12.5, 280) * 20 + 2 + 44
    s = ['    <section style="border: 1px solid #D6DBD3; border-radius: 10px; overflow: hidden; display: flex; flex-direction: column">',
         '      <h2 style="margin: 0; font-size: 14.5px; font-weight: 600">',
         '        <button type="button" aria-expanded="{{caseExpanded}}" onClick="{{toggleCase}}" style="width: 100%; font: inherit; min-height: 52px; padding: 12px 14px; border: 0; background: #F7F8F5; color: #1D2A24; display: flex; align-items: center; justify-content: space-between; gap: 10px; text-align: left">',
         '          <sc-if value="{{caseClosed}}" hint-placeholder-val="{{ true }}"><span>%s 보기</span></sc-if>' % E(head),
         '          <sc-if value="{{caseOpen}}" hint-placeholder-val="{{ false }}"><span>%s 접기</span></sc-if>' % E(head),
         '          <span style="display: flex; align-items: center; gap: 8px; flex-shrink: 0"><span style="font-size: 13px; font-weight: 400; color: #55605A">%d건</span>%s</span>' % (shown, CHEV_CASE),
         '        </button>',
         '      </h2>',
         '      <sc-if value="{{caseOpen}}" hint-placeholder-val="{{ false }}">',
         '        <div style="border-top: 1px solid #D6DBD3; display: flex; flex-direction: column">',
         '          <dl style="margin: 0; display: flex; flex-direction: column">', *rows, '          </dl>',
         '          <div style="background: #F7F8F5; padding: 10px 14px; display: flex; flex-direction: column; gap: 2px">',
         '            <span style="font-size: 12.5px; color: #55605A">출처: %s</span>' % E(src_text(main)),
         '            <a href="%s" target="_blank" rel="noopener" style="font-size: 13.5px; min-height: 44px; display: flex; align-items: center">%s</a>' % (E(main[9]), E(LINKTXT.get(main[8], "원문 보기"))),
         '          </div>']
    if rest:
        h += 1 + 24 + 19
        s.append('          <div style="border-top: 1px solid #ECEFE9; padding: 12px 14px; display: flex; flex-direction: column; gap: 8px">')
        s.append('            <h3 style="margin: 0; font-size: 13px; font-weight: 600">비슷한 사례</h3>')
        for c in rest:
            k = KIND[c[1]]
            s += ['            <div style="border-top: 1px solid #ECEFE9; padding-top: 8px; display: flex; flex-direction: column; gap: 4px">',
                  '              <span style="font-size: 12px; font-weight: 600; color: %s">%s</span>' % (tone, E(k[2])),
                  '              <span style="font-size: 13.5px; line-height: 1.6">%s</span>' % E(c[4]),
                  '              <span style="font-size: 13px; line-height: 1.6; color: #3C4842">%s: %s</span>' % (E(k[1][2]), E(c[6])),
                  '              <a href="%s" target="_blank" rel="noopener" style="font-size: 12.5px; line-height: 1.5; min-height: 44px; display: flex; align-items: center">%s 원문 보기</a>' % (E(c[9]), E(src_text(c))),
                  '            </div>']
            h += 8 + 9 + 17 + 4 + lines(c[4], 13.5, 284) * 21.6 + 4 + lines(k[1][2] + ": " + c[6], 13, 284) * 20.8 + 4 + max(44, lines(src_text(c) + " 원문 보기", 12.5, 284) * 18.75)
        s.append('          </div>')
    s += ['        </div>', '      </sc-if>', '    </section>']
    return "\n".join(s), h

SCRIPT_PLAIN = """class Component extends DCLogic {
  renderVals() {
    return {};
  }
}"""
SCRIPT_CASE = """class Component extends DCLogic {
  constructor(props) {
    super(props);
    this.state = { caseOpen: false };
  }
  renderVals() {
    var self = this;
    var open = !!this.state.caseOpen;
    return {
      caseOpen: open, caseClosed: !open, caseExpanded: open ? 'true' : 'false', caseDeg: open ? 180 : 0,
      toggleCase: function () { self.setState({ caseOpen: !open }); }
    };
  }
}"""
ARROW = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true" style="flex-shrink: 0"><path d="M6 3l5 5-5 5" stroke="#55605A" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
SHARE = '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true"><path d="M9 2v9M5.5 5.5L9 2l3.5 3.5M3 10v5h12v-5" stroke="#1D2A24" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
FOOT = "이 카드는 법 조문과 공개된 사례를 쉽게 풀어 쓴 안내입니다. 실제 결과는 계약서 특약과 집마다 다른 사정에 따라 달라질 수 있습니다. 다툼이 크면 대한법률구조공단(국번 없이 132)이나 주택임대차분쟁조정위원회 상담을 권합니다."

by_group = {g: [c for c in CARDS if c[1] == g] for g in GROUP_ORDER}

def related(card):
    grp = by_group[card[1]]
    i = [c[0] for c in grp].index(card[0])
    out = []
    for k in range(1, len(grp)):
        out.append(grp[(i + k) % len(grp)])
        if len(out) == 2: break
    return out

def build(card):
    n, grp, title, desc, basis, calc, short = card
    tone = TONES[grp]
    h = 70 + 16 + 6 + 40
    h += 19 + 10 + 21 + 10 + lines(title, 22, 312) * 31.9 + 10 + lines(desc, 14.5, 312) * 24.65
    parts = []
    parts.append('''    <div style="display: flex; flex-direction: column; gap: 10px">
      <span style="font-size: 13px; font-weight: 600; color: %s">%s</span>
      <span style="font-size: 14px; color: #55605A">알고 계셨습니까?</span>
      <h1 style="margin: 0; font-size: 22px; line-height: 1.45; font-weight: 600; letter-spacing: -0.4px">%s</h1>
      <p style="margin: 0; font-size: 14.5px; line-height: 1.7">%s</p>
    </div>''' % (tone, E(grp), E(title), E(desc)))
    if n in CALC:
        comp, extra, hh = CALC[n]
        parts.append('    <dc-import name="%s" tone="%s"%s hint-size="100%%,%dpx"></dc-import>' % (comp, tone, extra, hh))
        h += 22 + hh
    elif n in GUIDE:
        gt, gx, gb, gl, gu = GUIDE[n]
        parts.append('''    <section style="background: #F2F5F9; border-radius: 12px; padding: 16px; display: flex; flex-direction: column; gap: 8px">
      <span style="font-size: 12.5px; color: #55605A">공식 화면에서 확인하기</span>
      <h2 style="margin: 0; font-size: 15px; line-height: 1.5; font-weight: 600">%s</h2>
      <p style="margin: 0; font-size: 14px; line-height: 1.65">%s</p>
      <span style="font-size: 12px; line-height: 1.5; color: #55605A">근거: %s</span>
      <a href="%s" target="_blank" rel="noopener" style="align-self: flex-start; font-size: 14px; font-weight: 600; min-height: 44px; display: flex; align-items: center">%s</a>
    </section>''' % (E(gt), E(gx), E(gb), gu, E(gl)))
        h += 22 + 32 + 19 + 8 + lines(gt, 15, 280) * 22.5 + 8 + lines(gx, 14, 280) * 23.1 + 8 + lines(gb, 12, 280) * 18 + 8 + 44
    elif calc not in NO_CALC:
        if n == 10:
            act = '<a href="Calc.dc.html" style="align-self: flex-start; font-size: 14px; font-weight: 600; min-height: 44px; display: flex; align-items: center">계산기 열기</a>'
        else:
            act = '<span style="font-size: 13px; color: #55605A; border: 1px dashed #A9B3C1; border-radius: 8px; padding: 12px; text-align: center">[계산기 준비 중]</span>'
        parts.append('''    <section style="background: #F2F5F9; border-radius: 12px; padding: 16px; display: flex; flex-direction: column; gap: 6px">
      <span style="font-size: 12.5px; color: #55605A">함께 쓰는 도구</span>
      <h2 style="margin: 0; font-size: 15px; font-weight: 600">%s</h2>
      %s
    </section>''' % (E(calc), act))
        h += 22 + 32 + 18 + 6 + 22 + 6 + 46
    cs, ch = case_section(n, tone)
    if cs:
        parts.append(cs); h += 22 + ch
    parts.append('''    <section style="border-top: 1px solid #E4E8E2; padding-top: 14px; display: flex; flex-direction: column; gap: 6px">
      <h2 style="margin: 0; font-size: 14px; font-weight: 600; color: #55605A">근거</h2>
      <p style="margin: 0; font-size: 13.5px; line-height: 1.65">%s</p>
      <a href="https://www.law.go.kr/" target="_blank" rel="noopener" style="font-size: 13.5px; min-height: 44px; display: flex; align-items: center">국가법령정보센터에서 찾아보기</a>
    </section>''' % E(basis))
    h += 22 + 15 + 20 + 6 + lines(basis, 13.5, 312) * 22.3 + 6 + 44
    rel = related(card)
    rel_html = "\n".join('''    <a href="%s" style="display: flex; justify-content: space-between; align-items: center; gap: 10px; background: #FFFFFF; border: 1px solid #D6DBD3; border-radius: 10px; padding: 14px; text-decoration: none; color: #1D2A24; min-height: 44px">
      <span style="font-size: 14.5px; line-height: 1.5">%s</span>
      %s
    </a>''' % (fname(r[0]), E(r[2]), ARROW) for r in rel)
    h += 16 + 20 + sum(8 + 28 + max(44, lines(r[2], 14.5, 290) * 21.75) for r in rel) + 8 + 6 + 50
    h += 44 + lines(FOOT, 12, 350) * 19.8
    H = int(math.ceil((h + 60) / 10.0) * 10)
    doc = '''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>권리 카드 %d. %s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;500;600&display=swap" rel="stylesheet">
<style>
body{margin:0}
a{color:#1F3C68}a:hover{color:#14233A}
</style>
</helmet>
<div style="width: 390px; height: %dpx; box-sizing: border-box; background: #F5F6F2; color: #1D2A24; font-family: 'IBM Plex Sans KR', sans-serif; display: flex; flex-direction: column; overflow: hidden">

  <header style="background: #1F5A46; color: #FFFFFF; padding: 16px 20px 10px; display: flex; align-items: center; justify-content: space-between">
    <span style="font-size: 17px; font-weight: 600">[사이트 이름]</span>
    <a href="Cards.dc.html" style="color: #FFFFFF; font-size: 13px; text-decoration: underline; text-underline-offset: 3px; min-height: 44px; display: flex; align-items: center">권리 목록</a>
  </header>

  <article style="margin: 16px 20px 0; background: #FFFFFF; border: 1px solid #D6DBD3; border-top: 5px solid %s; border-radius: 14px; padding: 20px 18px; display: flex; flex-direction: column; gap: 22px">
%s
  </article>

  <section style="margin: 16px 20px 0; display: flex; flex-direction: column; gap: 8px">
    <h2 style="margin: 0; font-size: 14px; font-weight: 600; color: #55605A">함께 알아 두실 권리</h2>
%s
    <button type="button" style="margin-top: 6px; font: inherit; font-size: 15px; font-weight: 600; height: 50px; border-radius: 10px; border: 1.5px solid #1D2A24; background: transparent; color: #1D2A24; display: flex; align-items: center; justify-content: center; gap: 8px">
      %s
      이 내용 공유하기
    </button>
  </section>

  <footer style="padding: 18px 20px 26px; font-size: 12px; color: #55605A; line-height: 1.65">%s</footer>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":390,"height":%d}}'>
%s
</script>
</body>
</html>
''' % (n, E(short), H, tone, "\n\n".join(parts), rel_html, SHARE, E(FOOT), H, SCRIPT_CASE if cs else SCRIPT_PLAIN)
    return doc, H

def check(doc):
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
    p = P(); p.feed(doc)
    return p.err, p.st

heights = {}
for card in CARDS:
    if card[0] in BESPOKE: continue
    doc, H = build(card)
    err, st = check(doc)
    import re as _re
    bad = [m for m in _re.findall(r"\{\{\s*([^}]*)\}\}", doc.split("<script type")[0]) if not _re.match(r"(case\w+|toggleCase|\s*(true|false)\s*)$", m.strip())]
    assert not bad, (card[0], bad)
    if err or st: print("TAG PROBLEM", card[0], err[:3], st)
    open("%s/%s" % (OUT, fname(card[0])), "w", encoding="utf-8").write(doc)
    heights[fname(card[0])] = (H, card)

# 따로 그린 카드 41, 50에 넣을 사례 칸
for n in (41, 50):
    tone = "{{tone}}"
    s, ch = case_section(n, tone)
    open(os.path.join(G, "snip%d.html" % n), "w", encoding="utf-8").write(s)
    print("snippet", n, "height+", round(ch + 20))

json.dump({k: [v[0], v[1][0], v[1][1], v[1][6], v[1][0] in CALC or bool(case_section(v[1][0], '#000')[0])] for k, v in heights.items()}, open(os.path.join(G, "heights.json"), "w"), ensure_ascii=False)
for k, v in sorted(heights.items()):
    print(k, v[0], len(cases_for(v[1][0])))
