import sys, json, math
import os
G = os.path.dirname(os.path.abspath(__file__))  # 이 프로그램이 있는 gen 폴더
D = os.path.join(os.path.dirname(G), "design", "project") + "/"  # 시안 파일 폴더(gen 옆의 design/project)
sys.path.insert(0, G)
from dclib import *

REB = URL("C25")
H3 = {}

def pills(hole, lid, label, cols=2, count=2):
    return '\n'.join([
        '  <div style="display: flex; flex-direction: column; gap: 8px">',
        '    <span id="%s" style="font-size: 13.5px; font-weight: 600">%s</span>' % (lid, label),
        '    <div role="group" aria-labelledby="%s" style="display: grid; grid-template-columns: repeat(%d, minmax(0, 1fr)); gap: 6px">' % (lid, cols),
        '      <sc-for list="{{%s}}" as="p" hint-placeholder-count="%d">' % (hole, count),
        '        <button type="button" aria-pressed="{{p.pressed}}" onClick="{{p.pick}}" style="font: inherit; font-size: 14px; line-height: 1.4; min-height: 44px; padding: 8px; border-radius: 8px; border: 1px solid {{p.border}}; background: {{p.bg}}; color: #1D2A24; font-weight: {{p.weight}}">{{p.label}}</button>',
        '      </sc-for>', '    </div>', '  </div>'])
def checklist(hole, lid, label, count=4):
    return '\n'.join([
        '  <div style="display: flex; flex-direction: column; gap: 6px">',
        '    <span id="%s" style="font-size: 13.5px; font-weight: 600">%s</span>' % (lid, label),
        '    <div role="group" aria-labelledby="%s" style="display: flex; flex-direction: column; gap: 6px">' % lid,
        '      <sc-for list="{{%s}}" as="c" hint-placeholder-count="%d">' % (hole, count),
        '        <button type="button" aria-pressed="{{c.pressed}}" onClick="{{c.pick}}" style="text-align: left; font: inherit; font-size: 14px; line-height: 1.5; min-height: 48px; padding: 10px 12px; border-radius: 8px; border: 1px solid #C5CDD8; background: #FFFFFF; color: #1D2A24; display: flex; align-items: center; gap: 10px">',
        '          <span style="width: 20px; height: 20px; border-radius: 4px; border: 1.6px solid {{c.border}}; background: {{c.bg}}; flex-shrink: 0; box-sizing: border-box"></span>',
        '          <span>{{c.label}}</span>',
        '        </button>', '      </sc-for>', '    </div>', '  </div>'])
def selectfield(fid, label, hole, handler, opts):
    return '\n'.join([
        '  <div style="display: flex; flex-direction: column; gap: 6px">',
        '    <label for="%s" style="font-size: 13.5px; font-weight: 600">%s</label>' % (fid, label),
        '    <select id="%s" value="{{%s}}" onChange="{{%s}}" style="%s">' % (fid, hole, handler, SELECT_STYLE)] +
        ['      <option value="%s">%s</option>' % o for o in opts] + ['    </select>', '  </div>'])
def block(parts, gap=10):
    return '\n'.join(['  <div style="display: flex; flex-direction: column; gap: %dpx">' % gap] + parts + ['  </div>'])

JS_COMMON = r"""    var num = function (e) { return parseInt(String(e.target.value).replace(/[^0-9]/g, ''), 10) || 0; };
    var comma = function (v) { return Number(v).toLocaleString('ko-KR'); };
    var fmt = function (v) {
      v = Math.round(v);
      if (v <= 0) return '0원';
      var eok = Math.floor(v / 100000000), man = Math.floor((v % 100000000) / 10000), rest = v % 10000;
      var out = (eok ? eok + '억 ' : '') + (man ? comma(man) + '만 ' : '');
      return rest ? out + comma(rest) + '원' : out.trim() + ' 원';
    };
    var won = function (manwon) { return fmt(Math.round(manwon * 10000 / 100) * 100); };
    var pick = function (opts, cur, key) {
      return opts.map(function (o) {
        var on = o[0] === cur;
        return { label: o[1], pressed: on ? 'true' : 'false', bg: on ? '#E8EEF6' : '#FFFFFF', border: on ? tone : '#C5CDD8', weight: on ? '600' : '400',
          pick: function () { var x = {}; x[key] = o[0]; self.setState(x); } };
      });
    };
    var checks = function (items, key) {
      return items.map(function (label, i) {
        var on = !!s[key][i];
        return { label: label, pressed: on ? 'true' : 'false', bg: on ? tone : '#FFFFFF', border: on ? tone : '#8D97A6',
          pick: function () { var arr = s[key].slice(); arr[i] = !on; var x = {}; x[key] = arr; self.setState(x); } };
      });
    };
    var row = function (label, value, bold) { return { label: label, value: value, weight: bold ? '600' : '400', color: '#1D2A24' }; };"""
def script(state, body, ret, tone):
    return ("class Component extends DCLogic {\n  constructor(props) {\n    super(props);\n    var mode = String(props.mode ?? '');\n"
            "    this.state = " + state + ";\n  }\n  renderVals() {\n    var self = this;\n    var s = this.state;\n"
            "    var tone = this.props.tone ?? '" + tone + "';\n    var mode = String(this.props.mode ?? '');\n" + JS_COMMON + "\n" + body +
            "\n    return {\n" + ACC + "\n      tone: tone,\n" + ret + "\n    };\n  }\n}")
def h_pills(n, cols=2, label="1. 누구입니까?"):
    return 20.3 + 8 + math.ceil(n / cols) * 44 + 6 * (math.ceil(n / cols) - 1)
def h_checks(items, label=True):
    return (20.3 + 6 if label else 0) + h_stack([max(48, lines(t, 14, W - 56) * 21 + 22) for t in items], 6)
def h_why(intro, items, links):
    return h_toggle([h_intro(intro)] + [h_item(a, b, c, "출처") for a, b, c in items] + [44] * links)
def h_how(items, extra=None):
    return h_toggle((extra or []) + [h_item(a, b, c) for a, b, c in items])
def write(name, title, sid, h2, lead, body, js, props, height):
    open(D + name + ".dc.html", "w", encoding="utf-8").write(page(title, sid, h2, lead, body, js, props % height))

WHY_CASE = "법 조문이 아니라 실제 사례에서 가져온 내용입니다."
WHY_MIX = "법 조문이 아니라 실제 사례와 통계에서 가져온 내용입니다."

# =====================================================================
# A. 청년 전세보증료 지원 (카드 15)
# =====================================================================
g_how = [
    ("누가 받나", "유효한 전세보증금반환보증(HUG·HF·SGI)에 든 무주택 임차인으로, 보증금이 3억 원 이하이고 연소득이 청년 5천만 원, 신혼부부(혼인 7년 이내, 부부 합산) 7,500만 원, 그 밖의 임차인 6천만 원 이하여야 합니다.", "주거기본법 제15조, 2026년 보증료 지원사업(구리시 안내)"),
    ("얼마나", "청년과 신혼부부는 낸 보증료 전액을, 그 밖의 임차인은 90%를 돌려받고, 한도는 40만 원입니다(2025년 3월 31일 전에 든 보증은 30만 원).", "구리시·서울주거포털 보증료 지원 안내"),
    ("청년 나이·제외", "청년 나이는 지자체마다 다릅니다(예: 경기도 만 19~39세). 등록임대사업자의 임대주택에 사는 경우, 외국인, 법인 임차인은 받을 수 없습니다.", "2026년 전세보증금반환보증 보증료 지원사업"),
    ("신청", "HUG 안심전세포털이나 정부24, 주소지 주민센터에서 신청합니다. 예산이 떨어지면 일찍 마감됩니다.", "2026년 전세보증금반환보증 보증료 지원사업"),
    ("바뀔 수 있는 기준", "정부는 2026년 8월 13일 대책에서 소득 기준을 약 6,567만 원으로, 보증금 기준을 수도권 7억 원·그 밖 5억 원으로, 지원 한도를 50만 원으로 넓히기로 했습니다.", "8·13 주택공급대책 보도(세무회계TF미디어), 매일신문 2026.9.23"),
]
g_why = [
    ("처음 값", "서울시가 2022년 처음 시행한 청년 보증료 지원 사례 U03의 평균값입니다. 선정된 610가구의 평균 보증금은 1억 4,800만 원이었고, 낸 보증료를 1가구 평균 16만 3,578원씩 전액 돌려받았습니다.", "내 손안에 서울 2022.10.14"),
    ("보증이 실제로 지켜 준 경우", "같은 사례에서 선정 가구 중 37가구가 보증사고를 겪었고, 그중 5가구는 미리 들어 둔 보증으로 보증금을 돌려받았습니다.", "내 손안에 서울 2022.10.14"),
]
body = '\n'.join([
    pills("kinds", "cg-kind", "1. 누구입니까?", cols=3, count=3), '',
    block([numfield("cg-inc", "{{incLabel}}", "incText", "onInc"), numfield("cg-dep", "3. 임차보증금", "depText", "onDep"),
           numfield("cg-fee", "4. 낸 보증료(보증서에 적힌 금액)", "feeText", "onFee", unit="원")]), '',
    RESULT(28), '',
    toggle("how", "계산 방법", [item(*x) for x in g_how]),
    toggle("why", "판단 근거", [INTRO(WHY_MIX)] + [item(a, b, c, pre="출처") for a, b, c in g_why] + [LINK(URL("U03"), "사례 U03 기사 원문 보기")])])
js_body = r"""    var KIND = [['youth', '청년'], ['newly', '신혼부부'], ['other', '그 밖의 임차인']];
    var LIMIT = { youth: 5000, newly: 7500, other: 6000 };
    var RATE = { youth: 1, newly: 1, other: 0.9 };
    var bad = [];
    if (s.dep > 30000) bad.push('보증금이 3억 원을 넘습니다');
    if (s.inc > LIMIT[s.kind]) bad.push('연소득이 ' + won(LIMIT[s.kind]) + '을 넘습니다');
    var pay = Math.min(s.fee * RATE[s.kind], 400000);
    var text, line, color = tone;
    if (bad.length) { text = '대상이 아닙니다'; line = bad.join(', ') + '.'; color = '#9E2B25'; }
    else if (s.fee <= 0) { text = '보증료를 넣어 주십시오'; line = '보증서에 적힌 보증료를 넣으시면 돌려받을 금액을 계산합니다.'; color = '#8A5300'; }
    else {
      text = fmt(Math.floor(pay));
      var o = s.kind === 'other';
      line = (o ? '낸 보증료의 90%' : '낸 보증료 전액') + (s.fee * RATE[s.kind] > 400000 ? (o ? '가' : '이') + ' 40만 원을 넘어 40만 원까지 돌려받습니다.' : (o ? '를' : '을') + ' 돌려받습니다.') + ' 예산이 남아 있을 때 신청하셔야 합니다.';
    }"""
js_ret = r"""      kinds: pick(KIND, s.kind, 'kind'),
      incLabel: s.kind === 'newly' ? '2. 연소득(부부 합산)' : '2. 연소득',
      incText: comma(s.inc), depText: comma(s.dep), feeText: comma(s.fee),
      resultLabel: '돌려받을 수 있는 보증료(2026년 기준)', resultText: text, resultLine: line, resultColor: color,
      onInc: function (e) { self.setState({ inc: num(e) }); },
      onDep: function (e) { self.setState({ dep: num(e) }); },
      onFee: function (e) { self.setState({ fee: num(e) }); }"""
js = script("{ more: '', kind: 'youth', inc: 4500, dep: 14800, fee: 163578 }", js_body, js_ret, "#1F5A46")
h = rnd(h_total([h_head("돌려받는 보증료 계산", "반환보증에 가입하며 낸 보증료를 지자체가 돌려줍니다."), h_pills(3, 3),
                 h_stack([h_num("2. 연소득(부부 합산)"), h_num("3. 임차보증금"), h_num("4. 낸 보증료(보증서에 적힌 금액)")], 10),
                 h_result(28, "16만 3,578원", "낸 보증료 전액이 40만 원을 넘어 40만 원까지 돌려받습니다. 예산이 남아 있을 때 신청하셔야 합니다."),
                 max(h_how(g_how), h_why(WHY_MIX, g_why, 1)), 45]))
H3["CalcGuarantee"] = h
write("CalcGuarantee", "계산기. 전세보증료 지원", "cg", "돌려받는 보증료 계산", "반환보증에 가입하며 낸 보증료를 지자체가 돌려줍니다.", body, js,
      '{"tone":{"editor":"color","default":"#1F5A46"},"$preview":{"width":320,"height":%d}}', h)

# =====================================================================
# B. 월세 2기 연체 (카드 37)
# =====================================================================
a_how = [
    ("기준", "밀린 월세 합계가 두 달 치 월세(2기)에 이르면 집주인이 계약을 해지할 수 있습니다. 연속으로 밀렸는지는 따지지 않고 합계로 봅니다.", "민법 제640조"),
    ("갱신에도 영향", "두 달 치를 밀린 적이 있으면 집주인이 갱신 요구를 거절할 수 있고, 아무 말 없이 계약이 연장되는 묵시적 갱신도 되지 않습니다.", "주택임대차보호법 제6조 제3항, 제6조의3 제1항 제1호"),
]
a_why = [
    ("독촉이 없었어도", "상담사례 C18에서 세입자가 두 달 치를 밀려 갱신을 거절당하자 독촉이 없었다며 무효라고 했지만, 독촉 여부와 상관없고 연속이 아니어도 합계가 두 달 치면 거절 사유라고 답했습니다. 일부를 갚아 합계가 두 달 치 밑이면 거절 사유가 아니라고도 했습니다.", "한국부동산원 2025 임대차 상담사례집 55쪽"),
    ("집주인이 받지 않을 때", "상담사례 C23에서 집주인이 월세 계좌를 일부러 막자, 법원에 변제공탁하면 월세를 낸 것으로 인정돼 연체 부담에서 벗어난다고 답했습니다.", "한국부동산원 2025 임대차 상담사례집 70쪽"),
    ("처음 값", "월세 71만 원은 2026년 9월 서울 연립·다세대 원룸 평균이고, 밀린 금액은 C18처럼 두 달 치를 넣었습니다.", "아이뉴스24 2026.10.22 보도(다방)"),
]
body = '\n'.join([
    block([numfield("ca-rent", "1. 한 달 월세", "rentText", "onRent"), numfield("ca-owe", "2. 지금까지 밀린 금액 합계", "oweText", "onOwe")]), '',
    RESULT(24, cap=True), '',
    toggle("how", "계산 방법", [item(*x) for x in a_how]),
    toggle("why", "판단 근거", [INTRO(WHY_CASE)] + [item(a, b, c, pre="출처") for a, b, c in a_why] + [LINK(REB, "한국부동산원 상담사례집 원문 보기")])])
js_body = r"""    var two = s.rent * 2;
    var reached = s.rent > 0 && s.owe >= two;
    var text, line, cap, color = tone;
    if (s.rent <= 0) { text = '월세를 넣어 주십시오'; line = ''; cap = ''; color = '#8A5300'; }
    else if (reached) {
      text = '해지 사유에 해당합니다'; color = '#9E2B25';
      line = '밀린 금액 ' + won(s.owe) + '이 두 달 치 월세 ' + won(two) + '에 이르렀습니다.';
      cap = (s.owe > two ? won(s.owe - two) + '보다 많이' : '일부라도') + ' 갚아 합계를 두 달 치 밑으로 줄이시면 갱신 거절 사유가 아니라는 상담 답변이 있습니다(C18).';
    } else {
      text = '아직 해당하지 않습니다';
      line = '두 달 치 월세 ' + won(two) + '까지 ' + won(two - s.owe) + ' 남았습니다.';
      cap = s.owe > 0 ? '밀린 금액을 먼저 갚아 두시는 편이 안전합니다.' : '밀린 월세가 없습니다.';
    }"""
js_ret = r"""      rentText: comma(s.rent), oweText: comma(s.owe),
      resultLabel: '해지·갱신 거절 사유(두 달 치 연체)', resultText: text, resultLine: line, capLine: cap, resultColor: color,
      onRent: function (e) { self.setState({ rent: num(e) }); },
      onOwe: function (e) { self.setState({ owe: num(e) }); }"""
js = script("{ more: '', rent: 71, owe: 142 }", js_body, js_ret, "#6B5417")
h = rnd(h_total([h_head("밀린 월세 계산", "밀린 월세 합계가 두 달 치에 이르면 집주인이 계약을 해지할 수 있습니다."),
                 h_stack([h_num("1. 한 달 월세"), h_num("2. 지금까지 밀린 금액 합계")], 10),
                 h_result(24, "해지 사유에 해당합니다", "밀린 금액 142만 원이 두 달 치 월세 142만 원에 이르렀습니다.",
                          "일부라도 갚아 합계를 두 달 치 밑으로 줄이시면 갱신 거절 사유가 아니라는 상담 답변이 있습니다(C18)."),
                 max(h_how(a_how), h_why(WHY_CASE, a_why, 1)), 45]))
H3["CalcArrears"] = h
write("CalcArrears", "계산기. 월세 연체", "ca", "밀린 월세 계산", "밀린 월세 합계가 두 달 치에 이르면 집주인이 계약을 해지할 수 있습니다.", body, js,
      '{"tone":{"editor":"color","default":"#6B5417"},"$preview":{"width":320,"height":%d}}', h)

# =====================================================================
# C. 임차권등기 비용 (카드 46)
# =====================================================================
l_how = [
    ("근거", "임차권등기명령을 신청하고 등기하는 데 든 비용은 집주인에게 청구할 수 있습니다.", "주택임대차보호법 제3조의3 제8항"),
    ("송달료", "당사자 한 사람마다 3회분을 미리 냅니다. 1회분은 2026년 7월부터 5,640원입니다. 전자소송으로 내면 인지대가 2,000원에서 1,800원으로 줄어듭니다.", "매일신문 2026.10.11 보도"),
    ("넣지 않은 돈", "법무사·변호사에게 맡긴 보수는 넣지 않았습니다. 변호사 비용은 법이 정한 등기 비용이 아니어서 소송비용 확정 절차를 따로 거쳐야 한다고 보도됐습니다.", "매일신문 2026.10.11 보도"),
]
l_why = [
    ("확정 절차 없이 청구·상계", "판례 J04에서 대법원은 세입자가 쓴 임차권등기명령 신청·촉탁 등기 비용 15만 3,000원을 소송비용 확정 절차 없이 민사소송이나 상계로 청구할 수 있다고 보고, 이를 받아들이지 않은 1·2심을 깼습니다.", "대법원 2025. 4. 24. 선고 2024다221455 판결(법률신문 보도)"),
    ("집주인이 피해도 등기", "보도 사례 G07처럼 예전에는 집주인이 송달을 피하면 등기를 못 했지만, 2023년 7월 19일부터는 등기명령만 받으면 바로 등기할 수 있습니다.", "법무부 보도자료 2023.6.21"),
]
body = '\n'.join([
    pills("ways", "cl-way", "1. 어떻게 신청하십니까?", cols=2, count=2), '',
    block([numfield("cl-own", "2. 집주인 수", "ownText", "onOwn", unit="명"), numfield("cl-etc", "3. 서류 발급비 등 그 밖에 든 돈", "etcText", "onEtc", unit="원")]), '',
    RESULT(28), '',
    toggle("how", "계산 방법", [ROWS] + [item(*x) for x in l_how]),
    toggle("why", "판단 근거", [INTRO("법 조문이 아니라 실제 판례와 사례에서 가져온 내용입니다.")] + [item(a, b, c, pre="출처") for a, b, c in l_why] +
           [LINK(URL("J04"), "판례 J04 기사 원문 보기"), LINK(URL("G07"), "보도 사례 G07 원문 보기")])])
js_body = r"""    var WAYS = [['e', '전자소송'], ['paper', '법원 방문(서면)']];
    var owners = Math.max(1, s.own);
    var stamp = s.way === 'e' ? 1800 : 2000;
    var post = 5640 * 3 * (1 + owners);
    var tax = 7200, reg = 3000;
    var total = stamp + post + tax + reg + s.etc;
    var howRows = [row('인지대', fmt(stamp)), row('송달료(5,640원 × ' + (3 * (1 + owners)) + '회분)', fmt(post)), row('등록면허세·지방교육세', fmt(tax)),
                   row('등기신청수수료', fmt(reg)), row('그 밖에 든 돈', fmt(s.etc)), row('합계', fmt(total), true)];"""
js_ret = r"""      ways: pick(WAYS, s.way, 'way'),
      ownText: comma(s.own), etcText: comma(s.etc), howRows: howRows,
      resultLabel: '집주인에게 청구할 수 있는 비용(직접 신청)', resultText: fmt(total),
      resultLine: '인지대, 송달료, 등록면허세·지방교육세, 등기신청수수료를 더했습니다. 영수증을 모아 두셨다가 보증금과 함께 청구하거나 밀린 월세와 상계하실 수 있습니다.',
      resultColor: tone,
      onOwn: function (e) { self.setState({ own: num(e) }); },
      onEtc: function (e) { self.setState({ etc: num(e) }); }"""
js = script("{ more: '', way: 'e', own: 1, etc: 0 }", js_body, js_ret, "#1F3C68")
rows_l = [("인지대", "1,800원"), ("송달료(5,640원 × 6회분)", "3만 3,840원"), ("등록면허세·지방교육세", "7,200원"), ("등기신청수수료", "3,000원"), ("그 밖에 든 돈", "0원"), ("합계", "4만 5,840원")]
h = rnd(h_total([h_head("집주인에게 청구할 임차권등기 비용", "임차권등기명령을 신청하고 등기하는 데 든 돈은 집주인에게 청구할 수 있습니다."), h_pills(2, 2),
                 h_stack([h_num("2. 집주인 수"), h_num("3. 서류 발급비 등 그 밖에 든 돈")], 10),
                 h_result(28, "4만 5,840원", "인지대, 송달료, 등록면허세·지방교육세, 등기신청수수료를 더했습니다. 영수증을 모아 두셨다가 보증금과 함께 청구하거나 밀린 월세와 상계하실 수 있습니다."),
                 max(h_how(l_how, [h_rows(rows_l)]), h_toggle([h_intro("법 조문이 아니라 실제 판례와 사례에서 가져온 내용입니다.")] + [h_item(a, b, c, "출처") for a, b, c in l_why] + [44, 44])), 45]))
H3["CalcLeaseReg"] = h
write("CalcLeaseReg", "계산기. 임차권등기 비용", "cl", "집주인에게 청구할 임차권등기 비용", "임차권등기명령을 신청하고 등기하는 데 든 돈은 집주인에게 청구할 수 있습니다.", body, js,
      '{"tone":{"editor":"color","default":"#1F3C68"},"$preview":{"width":320,"height":%d}}', h)

# =====================================================================
# D. 청년월세 자격 (카드 61)
# =====================================================================
y_how = [
    ("2026년 기준", "만 19~34세(1991~2007년생)이고, 청년가구 소득이 기준 중위소득 60% 이하(1인 월 153만 8,543원), 재산이 1억 2,200만 원 이하여야 합니다. 근로·사업소득은 70%만 셉니다. 부모를 포함한 원가구는 소득이 중위소득 100% 이하, 재산이 4억 7천만 원 이하여야 합니다.", "2026년 청년월세 지원사업 모집공고(예: 전주시 공고 제2026-812호)"),
    ("부모 기준을 보지 않는 경우", "만 30세 이상이거나, 혼인(이혼 포함)했거나, 미혼부·모이거나, 30세 미만 미혼이라도 소득이 중위소득 50% 이상으로 생계가 분리됐다고 인정되면 원가구 소득·재산을 보지 않습니다.", "2026년 청년월세 지원사업 모집공고"),
    ("받지 못하는 경우", "부모와 함께 살거나, 집이나 분양권을 가졌거나, 자가·전세에 살거나, 2촌 이내 가족의 집을 빌렸거나, 공공임대에 살거나, 다른 현금성 월세 지원을 받는 중이면 받을 수 없습니다.", "2026년 청년월세 지원사업 모집공고"),
    ("지원 금액", "관리비를 뺀 실제 월세에서 월 최대 20만 원을, 생애 한 번 최장 24개월 받습니다. 2026년 모집은 3월 30일~5월 29일이었고 5월분부터 소급해 줬습니다.", "2026년 청년월세 지원사업 모집공고"),
    ("바뀔 수 있는 기준", "2027년 상반기 모집부터 청년 소득 기준이 중위소득 100%(1인 월 274만 원)로 넓어지고 근로·사업소득을 그대로 셉니다. 나이는 18~37세(35~37세는 군 복무 기간만큼)로, 차상위 이하 청년은 48개월까지로 늘릴 예정입니다. 정부 예산안이라 국회 심의에 따라 바뀔 수 있습니다.", "대한민국 정책브리핑 2026.9.16, 매일신문 2026.9.23"),
]
y_why = [
    ("처음 값", "정책브리핑은 월 220만 원을 버는 1인 청년이 2026년 기준으로는 154만 원으로 계산돼 지원받을 수 있다는 예를 들었습니다. 정확한 기준은 153만 8,543원이어서 처음 값은 219만 원으로 넣었습니다. 전주시 안내도 근로소득만 있는 1인 청년의 기준을 월 약 219만 원으로 설명합니다. 월세 71만 원은 2026년 9월 서울 원룸 평균입니다.", "대한민국 정책브리핑 2026.9.16, 전주시 청년월세 FAQ, 아이뉴스24 2026.10.22"),
    ("신청해 본 사례", "이용 예시 U09에서 독립 청년인 기자는 복지로 자가점검으로 대상 가능성을 먼저 확인한 뒤 온라인으로 신청했고, 가족관계·임대차계약·월세 이체 증빙을 미리 준비해 어렵지 않게 마쳤습니다.", "대한민국 정책브리핑 정책기자단 2026.4.13"),
]
body = '\n'.join([
    block([numfield("cy-born", "1. 태어난 해", "bornText", "onBorn", unit="년"), numfield("cy-inc", "2. 내 월 소득(세전 근로·사업소득)", "incText", "onInc"),
           numfield("cy-asset", "3. 내 재산(자동차 포함, 보증금 대출 등 뺀 금액)", "assetText", "onAsset"), numfield("cy-rent", "4. 실제 월세(관리비 빼고)", "rentText", "onRent")]), '',
    checklist("freeList", "cy-free", "5. 부모 기준", count=1),
    '  <sc-if value="{{needParent}}" hint-placeholder-val="{{ true }}">',
    block([pills("sizes", "cy-size", "원가구 사람 수(나와 부모 포함)", cols=4, count=4),
           numfield("cy-pinc", "원가구 월 소득 합계(근로·사업소득)", "pincText", "onPinc"), numfield("cy-passet", "원가구 재산 합계", "passetText", "onPasset")]),
    '  </sc-if>', '',
    RESULT(24, cap=True), '',
    toggle("how", "계산 방법", [ROWS] + [item(*x) for x in y_how]),
    toggle("why", "판단 근거", [INTRO(WHY_MIX)] + [item(a, b, c, pre="출처") for a, b, c in y_why] +
           [LINK("https://www.korea.kr/news/policyNewsView.do?newsId=148971987", "정책브리핑 2027년 확대 안내 보기"), LINK(URL("U09"), "이용 예시 U09 원문 보기")])])
js_body = r"""    var M26 = { 1: 2564238, 2: 4199292, 3: 5359036, 4: 6494738, 5: 7556719, 6: 8555952 };
    var age = 2026 - s.born;
    var inc60 = s.inc * 10000 * 0.7;
    var limit60 = Math.round(M26[1] * 0.6);
    var free = !!s.free[0] || age >= 30 || inc60 >= M26[1] * 0.5;
    var bad = [];
    if (s.born < 1991 || s.born > 2007) bad.push('2026년 대상은 1991~2007년생입니다');
    var near = inc60 > limit60 && inc60 - limit60 <= 15000;
    if (inc60 > limit60 && !near) bad.push('소득이 1인 청년가구 기준(70% 반영 후 ' + fmt(limit60) + ')을 넘습니다');
    if (s.asset > 12200) bad.push('재산이 1억 2,200만 원을 넘습니다');
    if (!free) {
      if (s.pinc * 10000 * 0.7 > M26[s.size]) bad.push('원가구 소득이 ' + s.size + '인 기준(' + fmt(M26[s.size]) + ')을 넘습니다');
      if (s.passet > 47000) bad.push('원가구 재산이 4억 7천만 원을 넘습니다');
    }
    var monthly = Math.min(s.rent, 20);
    var text, line, color = tone;
    if (bad.length) { text = '조건이 맞지 않습니다'; line = bad.join('. ') + '.'; color = '#9E2B25'; }
    else if (near) { text = '기준에 아주 가깝습니다'; color = '#8A5300'; line = '70%로 센 소득이 기준(' + fmt(limit60) + ')을 ' + fmt(inc60 - limit60) + ' 넘습니다. 실제 소득평가액은 공제 항목에 따라 달라지니 복지로 자가점검으로 확인하십시오.'; }
    else { text = '신청해 볼 만합니다'; line = '월 ' + won(monthly) + '씩 최장 24개월, 모두 ' + won(monthly * 24) + '까지 받을 수 있습니다. 2026년 모집은 5월 29일에 끝났습니다.'; }
    var ok27 = s.inc <= 274 && s.asset <= 12200;
    var cap = '2027년 상반기 모집 예정안(1인 월 274만 원, 소득 그대로)으로는 ' + (ok27 ? '청년 본인 소득·재산 조건에 듭니다.' : '청년 본인 조건에 들지 않습니다.');
    var howRows = [row('내 소득(70% 반영)', fmt(inc60)), row('2026년 1인 기준(중위 60%)', fmt(limit60)), row('부모 기준', free ? '보지 않음' : s.size + '인 ' + fmt(M26[s.size]) + ' 이하'), row('월 지원액', won(monthly), true)];"""
js_ret = r"""      bornText: String(s.born), incText: comma(s.inc), assetText: comma(s.asset), rentText: comma(s.rent),
      pincText: comma(s.pinc), passetText: comma(s.passet),
      freeList: checks(['만 30세 이상이거나, 결혼했거나, 미혼부·모입니다'], 'free'),
      needParent: !free, sizes: pick([[2, '2명'], [3, '3명'], [4, '4명'], [5, '5명']], s.size, 'size'),
      howRows: howRows,
      resultLabel: '2026년 기준 점검 결과', resultText: text, resultLine: line, capLine: cap, resultColor: color,
      onBorn: function (e) { self.setState({ born: num(e) }); },
      onInc: function (e) { self.setState({ inc: num(e) }); },
      onAsset: function (e) { self.setState({ asset: num(e) }); },
      onRent: function (e) { self.setState({ rent: num(e) }); },
      onPinc: function (e) { self.setState({ pinc: num(e) }); },
      onPasset: function (e) { self.setState({ passet: num(e) }); }"""
js = script("{ more: '', born: 1999, inc: 219, asset: 1000, rent: 71, free: [false], size: 3, pinc: 500, passet: 30000 }", js_body, js_ret, "#5B3F7A")
rows_y = [("내 소득(70% 반영)", "154만 원"), ("2026년 1인 기준(중위 60%)", "153만 8,543원"), ("부모 기준", "보지 않음"), ("월 지원액", "20만 원")]
h = rnd(h_total([h_head("청년월세 지원 자격 점검", "부모와 따로 사는 청년은 월세를 월 최대 20만 원, 최장 24개월 지원받을 수 있습니다."),
                 h_stack([h_num("1. 태어난 해"), h_num("2. 내 월 소득(세전 근로·사업소득)"), h_num("3. 내 재산(자동차 포함, 보증금 대출 등 뺀 금액)"), h_num("4. 실제 월세(관리비 빼고)")], 10),
                 h_checks(["만 30세 이상이거나, 결혼했거나, 미혼부·모입니다"]),
                 h_stack([h_pills(4, 4), h_num("원가구 월 소득 합계(근로·사업소득)"), h_num("원가구 재산 합계")], 10),
                 h_result(24, "조건이 맞지 않습니다", "소득이 1인 청년가구 기준(70% 반영 후 153만 8,543원)을 넘습니다. 원가구 소득이 3인 기준(535만 9,036원)을 넘습니다.",
                          "2027년 상반기 모집 예정안(1인 월 274만 원, 소득 그대로)으로는 청년 본인 소득·재산 조건에 듭니다."),
                 max(h_how(y_how, [h_rows(rows_y)]), h_why(WHY_MIX, y_why, 2)), 45]))
H3["CalcYouth"] = h
write("CalcYouth", "계산기. 청년월세 자격", "cy", "청년월세 지원 자격 점검", "부모와 따로 사는 청년은 월세를 월 최대 20만 원, 최장 24개월 지원받을 수 있습니다.", body, js,
      '{"tone":{"editor":"color","default":"#5B3F7A"},"$preview":{"width":320,"height":%d}}', h)

# =====================================================================
# E. 주거급여 (카드 62)
# =====================================================================
b_how = [
    ("선정기준", "소득과 재산을 합친 소득인정액이 기준 중위소득 48% 이하면 대상입니다. 부양의무자 기준은 없습니다.", "주거급여법 제5조, 국토교통부 고시 제2025-506호"),
    ("받는 금액", "지역·가구원 수별 기준임대료와 실제 임차료 가운데 적은 금액을 줍니다. 소득인정액이 생계급여 기준(중위소득 32%)을 넘으면 넘는 금액의 30%를 자기부담분으로 뺍니다. 계산한 금액이 1만 원보다 적거나 실제 임차료가 기준임대료의 5배를 넘으면 1만 원을 줍니다.", "주거급여법 제7조, 주거급여 실시에 관한 고시, 서울주거포털 주거급여 안내"),
    ("실제 임차료", "보증금은 연 4%로 월 임대료로 바꿔 월세에 더합니다.", "주거급여 실시에 관한 고시"),
    ("소득인정액", "실제 소득에서 근로소득공제 등을 뺀 소득평가액에 재산의 소득환산액을 더한 금액입니다. 정확한 값은 복지로 모의계산이나 주민센터에서 확인하십시오.", "국민기초생활 보장법 제6조의3"),
    ("바뀔 수 있는 기준", "2027년 1월부터는 선정기준이 1인 월 131만 3,300원으로, 서울 1인 기준임대료가 38만 1천 원으로 오를 예정입니다(고시안).", "국토교통부 고시 제2026-455호(2027년 주거급여 선정기준 및 최저보장수준 제정고시안)"),
]
b_why = [
    ("서울 원룸 1인 가구라면", "이용 예시 U01은 서울 원룸 평균 월세 71만 원에 사는 1인 가구를 가정해, 기준임대료 36만 9천 원까지만 나와 최대로 받아도 매달 34만 1천 원은 본인이 낸다고 계산했습니다. 소득이 생계급여 기준을 넘으면 자기부담분이 빠져 더 줄어든다고도 짚었습니다.", "더시사법률 2026.11.14 보도"),
    ("처음 값", "월세 71만 원·보증금 1천만 원은 2026년 9월 서울 원룸 평균의 기준입니다. 소득인정액 80만 원은 생계급여 기준 밑인 예시입니다.", "아이뉴스24 2026.10.22 보도(다방)"),
]
regions = [("1", "서울"), ("2", "경기·인천"), ("3", "광역시·세종·수도권 밖 특례시"), ("4", "그 밖의 지역")]
body = '\n'.join([
    block([selectfield("cb-reg", "1. 사는 곳", "reg", "onReg", regions)]), '',
    pills("sizes", "cb-size", "2. 가구원 수", cols=3, count=6), '',
    block([numfield("cb-rent", "3. 월세", "rentText", "onRent"), numfield("cb-dep", "4. 보증금", "depText", "onDep"),
           numfield("cb-inc", "5. 월 소득인정액", "incText", "onInc"), HELPTXT("근로소득공제를 뺀 소득에 재산 환산액을 더한 금액입니다. 모르시면 복지로 모의계산으로 확인하십시오.")]), '',
    RESULT(28, cap=True), '',
    toggle("how", "계산 방법", [ROWS] + [item(*x) for x in b_how]),
    toggle("why", "판단 근거", [INTRO(WHY_MIX)] + [item(a, b, c, pre="출처") for a, b, c in b_why] + [LINK(URL("U01"), "이용 예시 U01 기사 보기")])])
js_body = r"""    var M26 = { 1: 2564238, 2: 4199292, 3: 5359036, 4: 6494738, 5: 7556719, 6: 8555952 };
    var S48 = { 1: 1230834, 2: 2015660, 3: 2572337, 4: 3117474, 5: 3627225, 6: 4106857 };
    var RENT = { '1': [369000, 414000, 492000, 571000, 591000, 699000], '2': [300000, 335000, 401000, 463000, 479000, 568000],
                 '3': [247000, 275000, 327000, 381000, 394000, 463000], '4': [212000, 238000, 283000, 329000, 340000, 402000] };
    var n = s.size;
    var inc = s.inc * 10000;
    var s32 = Math.round(M26[n] * 0.32);
    var actual = s.rent * 10000 + s.dep * 10000 * 0.04 / 12;
    var base = RENT[s.reg][n - 1];
    var cap = Math.min(base, actual);
    var self30 = inc > s32 ? (inc - s32) * 0.3 : 0;
    var pay = Math.max(0, Math.floor(cap - self30));
    var ok = inc <= S48[n];
    var floor = ok && actual > 0 && (pay < 10000 || actual > base * 5);
    if (floor) pay = 10000;
    var text, line, capLine, color = tone;
    if (!ok) { text = '대상이 아닙니다'; line = n + '인 가구 선정기준 ' + fmt(S48[n]) + '을 넘습니다.'; capLine = ''; color = '#9E2B25'; }
    else if (actual <= 0) { text = '월세를 넣어 주십시오'; line = '임대차계약서가 없거나 실제 임차료가 0원이면 지급하지 않습니다.'; capLine = ''; color = '#8A5300'; }
    else {
      text = '월 약 ' + fmt(pay);
      line = floor ? (actual > base * 5 ? '실제 임차료가 기준임대료의 5배를 넘어 최저 금액 1만 원을 받습니다.' : '계산한 금액이 1만 원보다 적어 최저 금액 1만 원을 받습니다.') :
             '기준임대료 ' + fmt(base) + '과 실제 임차료 ' + fmt(actual) + ' 가운데 적은 금액' + (self30 > 0 ? '에서 자기부담분 ' + fmt(self30) + '을 뺐습니다.' : '을 그대로 받습니다.');
      var cash = s.rent * 10000 - pay;
      capLine = cash > 0 ? '매달 월세 중 ' + fmt(cash) + '은 직접 내셔야 합니다.' : '';
    }
    var howRows = [row(n + '인 선정기준(중위 48%)', fmt(S48[n])), row('생계급여 기준(중위 32%)', fmt(s32)), row('실제 임차료', fmt(actual)),
                   row('기준임대료', fmt(base)), row('자기부담분', fmt(self30)), row('예상 지원액', fmt(ok ? pay : 0), true)];"""
js_ret = r"""      reg: s.reg, sizes: pick([[1, '1인'], [2, '2인'], [3, '3인'], [4, '4인'], [5, '5인'], [6, '6인']], s.size, 'size'),
      rentText: comma(s.rent), depText: comma(s.dep), incText: comma(s.inc), howRows: howRows,
      resultLabel: '주거급여(임차급여) 예상액, 2026년 기준', resultText: text, resultLine: line, capLine: capLine, resultColor: color,
      onReg: function (e) { self.setState({ reg: e.target.value }); },
      onRent: function (e) { self.setState({ rent: num(e) }); },
      onDep: function (e) { self.setState({ dep: num(e) }); },
      onInc: function (e) { self.setState({ inc: num(e) }); }"""
js = script("{ more: '', reg: '1', size: 1, rent: 71, dep: 1000, inc: 80 }", js_body, js_ret, "#5B3F7A")
rows_b = [("1인 선정기준(중위 48%)", "123만 834원"), ("생계급여 기준(중위 32%)", "82만 556원"), ("실제 임차료", "74만 3,333원"), ("기준임대료", "36만 9,000원"), ("자기부담분", "0원"), ("예상 지원액", "36만 9,000원")]
h = rnd(h_total([h_head("주거급여 예상액", "소득인정액이 기준 중위소득 48% 이하면 월세를 지원받습니다."), 74, h_pills(6, 3),
                 h_stack([h_num("3. 월세"), h_num("4. 보증금"), h_num("5. 월 소득인정액"), h_help("근로소득공제를 뺀 소득에 재산 환산액을 더한 금액입니다. 모르시면 복지로 모의계산으로 확인하십시오.")], 10),
                 h_result(28, "월 약 36만 9,000원", "기준임대료 36만 9,000원과 실제 임차료 74만 3,333원 가운데 적은 금액에서 자기부담분 9만 8,000원을 뺐습니다.", "매달 월세 중 34만 1,000원은 직접 내셔야 합니다."),
                 max(h_how(b_how, [h_rows(rows_b)]), h_why(WHY_MIX, b_why, 1)), 45]))
H3["CalcBenefit"] = h
write("CalcBenefit", "계산기. 주거급여", "cb", "주거급여 예상액", "소득인정액이 기준 중위소득 48% 이하면 월세를 지원받습니다.", body, js,
      '{"tone":{"editor":"color","default":"#5B3F7A"},"$preview":{"width":320,"height":%d}}', h)

# =====================================================================
# F. 버팀목 전세대출 (카드 64)
# =====================================================================
o_how = [
    ("공통 조건", "무주택 세대주(예비 세대주 포함)이고, 부부 합산 순자산이 3억 4,500만 원 이하(2026년 기준)이며, 전용 85㎡ 이하 주택이어야 합니다.", "주택도시기금 버팀목 상품 안내(경기주거복지포털), 마이홈포털"),
    ("일반 버팀목", "부부 합산 연소득 5천만 원 이하(신혼 7,500만 원, 미성년 2자녀 이상 6천만 원). 보증금은 수도권 3억·그 밖 2억 원 이하(신혼·2자녀 이상 4억·3억). 일반가구 한도는 수도권 1억 2천만·그 밖 8천만 원, 보증금의 70% 안입니다.", "주택도시기금 버팀목전세자금 안내"),
    ("청년전용 버팀목", "만 19~34세, 연소득 5천만 원 이하(신혼 7,500만, 2자녀 이상 6천만 원), 보증금 3억 원 이하. 한도는 1억 5천만 원(만 25세 미만 단독세대주 1억 2천만 원, 전용 60㎡ 이하 주택만), 보증금의 80% 안입니다. 2025년 6월 27일 전에 맺은 계약은 2억 원(1억 5천만 원)까지였습니다.", "주택도시기금 청년전용 버팀목전세자금 안내(경기주거복지포털)"),
    ("금리", "일반은 소득·보증금 구간에 따라 연 2.5~3.5%, 청년전용은 소득에 따라 연 2.2~3.3%이고, 지방 주택은 0.2%p 낮습니다. 우대금리는 따로 붙습니다.", "국토교통부 고시 금리(변동)"),
    ("신혼·2자녀 이상 한도", "신혼·2자녀 이상 가구의 한도는 2025년 6월 27일 대출 규제 뒤 바뀐 기준이 있어, 기금 누리집에서 확인하시는 것이 정확합니다.", "주택도시기금 상품 안내"),
]
o_why = [
    ("심사에 걸리는 시간", "이용 예시 U08에서 서울로 직장을 옮긴 청년은 청년전용 버팀목을 쓰기 전에 기금e든든에서 HUG 보증 적격 여부부터 확인받아야 했고, 심사에만 한 달 가까이 걸렸습니다. 잔금일보다 넉넉히 앞서 준비하셔야 합니다.", "대한민국 정책브리핑 정책기자단 2024.11.8"),
    ("처음 값", "보증금 1억 4,800만 원은 서울시 청년 보증료 지원 신청자의 평균 보증금(U03), 연소득 4,500만 원은 2024년 귀속 직장인 평균 급여입니다. 나이와 순자산은 예시입니다.", "내 손안에 서울 2022.10.14, 세계일보 2026.2.19"),
]
body = '\n'.join([
    pills("kinds", "co-kind", "1. 어떤 가구입니까?", cols=3, count=3), '',
    block([numfield("co-age", "2. 만 나이", "ageText", "onAge", unit="세"), numfield("co-inc", "3. 부부 합산 연소득", "incText", "onInc"),
           numfield("co-asset", "4. 부부 합산 순자산", "assetText", "onAsset"), numfield("co-dep", "5. 임차보증금", "depText", "onDep")]), '',
    pills("areas", "co-area", "6. 집이 있는 곳", cols=2, count=2), '',
    RESULT(22, cap=True), '',
    toggle("how", "계산 방법", [ROWS] + [item(*x) for x in o_how]),
    toggle("why", "판단 근거", [INTRO(WHY_MIX)] + [item(a, b, c, pre="출처") for a, b, c in o_why] + [LINK(URL("U08"), "이용 예시 U08 원문 보기")])])
js_body = r"""    var KIND = [['general', '일반'], ['newly', '신혼(7년 이내)'], ['kids', '미성년 2자녀 이상']];
    var AREA = [['metro', '수도권'], ['local', '수도권 밖']];
    var INC = { general: 5000, newly: 7500, kids: 6000 };
    var metro = s.area === 'metro';
    var cut = metro ? 0 : 0.2;
    var depMaxG = s.kind === 'general' ? (metro ? 30000 : 20000) : (metro ? 40000 : 30000);
    var rateG = function () {
      var r = s.inc <= 2000 ? 0 : s.inc <= 4000 ? 1 : s.inc <= 6000 ? 2 : 3;
      var c = s.dep <= 5000 ? 0 : s.dep <= 10000 ? 1 : 2;
      return [[2.5, 2.6, 2.7], [2.7, 2.8, 2.9], [3.0, 3.1, 3.2], [3.3, 3.4, 3.5]][r][c] - cut;
    };
    var rateY = function () { return (s.inc <= 2000 ? 2.2 : s.inc <= 4000 ? 2.5 : s.inc <= 6000 ? 2.9 : 3.3) - cut; };
    var common = s.asset <= 34500 && s.inc <= INC[s.kind];
    var okG = common && s.dep <= depMaxG;
    var okY = common && s.age >= 19 && s.age <= 34 && s.dep <= 30000;
    var limY = Math.min(s.age < 25 ? 12000 : 15000, Math.floor(s.dep * 0.8));
    var limG = s.kind === 'general' ? Math.min(metro ? 12000 : 8000, Math.floor(s.dep * 0.7)) : 0;
    var pct = function (v) { return '연 ' + v.toFixed(1) + '%'; };
    var why = [];
    if (s.asset > 34500) why.push('순자산이 3억 4,500만 원을 넘습니다');
    if (s.inc > INC[s.kind]) why.push('연소득이 ' + won(INC[s.kind]) + '을 넘습니다');
    if (common && !okG && !okY) why.push('보증금이 상품 기준을 넘습니다');
    var text, line, cap, color = tone;
    if (okY) {
      text = '청년전용 버팀목 대상입니다';
      line = '한도는 약 ' + won(limY) + (s.age < 25 ? '(만 25세 미만 단독세대주 기준, 전용 60㎡ 이하 주택)' : '') + ', 기본금리는 ' + pct(rateY()) + '입니다(우대 전).';
      cap = okG ? '일반 버팀목도 됩니다. ' + (limG ? '한도 약 ' + won(limG) + ', ' : '') + '기본금리 ' + pct(rateG()) + '입니다.' : '';
    } else if (okG) {
      text = '일반 버팀목 대상입니다';
      line = (limG ? '한도는 약 ' + won(limG) + ', ' : '신혼·2자녀 이상 한도는 기금 누리집에서 확인하시고, ') + '기본금리는 ' + pct(rateG()) + '입니다(우대 전).';
      cap = s.age >= 19 && s.age <= 34 ? '' : '청년전용은 만 19~34세만 됩니다.';
    } else {
      text = '버팀목 기준을 넘습니다'; color = '#9E2B25';
      line = why.join(', ') + '.'; cap = '';
    }
    var howRows = [row('일반 버팀목 보증금 한도', won(depMaxG)), row('일반 버팀목', okG ? '대상' : '해당 없음', true), row('청년전용 버팀목', okY ? '대상' : '해당 없음', true)];"""
js_ret = r"""      kinds: pick(KIND, s.kind, 'kind'), areas: pick(AREA, s.area, 'area'),
      ageText: comma(s.age), incText: comma(s.inc), assetText: comma(s.asset), depText: comma(s.dep), howRows: howRows,
      resultLabel: '버팀목 전세자금대출(2026년 기준)', resultText: text, resultLine: line, capLine: cap, resultColor: color,
      onAge: function (e) { self.setState({ age: num(e) }); },
      onInc: function (e) { self.setState({ inc: num(e) }); },
      onAsset: function (e) { self.setState({ asset: num(e) }); },
      onDep: function (e) { self.setState({ dep: num(e) }); }"""
js = script("{ more: '', kind: 'general', age: 28, inc: 4500, asset: 5000, dep: 14800, area: 'metro' }", js_body, js_ret, "#5B3F7A")
rows_o = [("일반 버팀목 보증금 한도", "3억 원"), ("일반 버팀목", "대상"), ("청년전용 버팀목", "대상")]
h = rnd(h_total([h_head("버팀목 전세대출 자격 점검", "주택도시기금 버팀목은 시중 전세대출보다 금리가 낮습니다."), h_pills(3, 3),
                 h_stack([h_num("2. 만 나이"), h_num("3. 부부 합산 연소득"), h_num("4. 부부 합산 순자산"), h_num("5. 임차보증금")], 10), h_pills(2, 2),
                 h_result(22, "청년전용 버팀목 대상입니다", "한도는 약 1억 1,840만 원(만 25세 미만 단독세대주 기준, 전용 60㎡ 이하 주택), 기본금리는 연 2.9%입니다(우대 전).", "일반 버팀목도 됩니다. 한도 약 1억 360만 원, 기본금리 연 3.2%입니다."),
                 max(h_how(o_how, [h_rows(rows_o)]), h_why(WHY_MIX, o_why, 1)), 45]))
H3["CalcLoan"] = h
write("CalcLoan", "계산기. 버팀목 전세대출", "co", "버팀목 전세대출 자격 점검", "주택도시기금 버팀목은 시중 전세대출보다 금리가 낮습니다.", body, js,
      '{"tone":{"editor":"color","default":"#5B3F7A"},"$preview":{"width":320,"height":%d}}', h)

# =====================================================================
# G. 전세사기 피해자 (카드 59·60·65)
# =====================================================================
F_ITEMS = ["전입신고와 입주를 하고 확정일자를 받았습니다(임차권등기·전세권도 됩니다)",
           "경매·공매가 시작됐거나 집주인 파산·회생, 세금 압류 등으로 2명 이상의 세입자가 보증금을 못 받거나 못 받을 것 같습니다",
           "집주인이 수사를 받거나, 속였거나, 갚을 능력 없는 사람에게 집을 넘기는 등 돌려줄 생각이 없었다고 의심할 이유가 있습니다",
           "처음 임대차계약을 2025년 5월 31일까지 맺었습니다",
           "보증보험에 들지 않았고, 최우선변제나 경매 배당으로 보증금 전액을 돌려받을 수 없습니다"]
f_how = [
    ("네 가지 요건", "① 대항력과 확정일자, ② 보증금 5억 원 이하(시·도 여건에 따라 2억 원 범위에서 올려 최대 7억 원), ③ 2명 이상 세입자의 피해(또는 예상), ④ 집주인이 돌려줄 생각이 없었다고 의심할 상당한 이유. 경매가 끝난 세입자는 ①과 ③을 보지 않습니다.", "전세사기피해자 지원 및 주거안정에 관한 특별법 제3조(서울주거포털 안내)"),
    ("요건 일부만 갖춘 경우", "대항력은 없지만 ②·④를 갖춘 경우(이중계약, 신탁사기 등 권한 없는 사람과 맺은 계약)는 일반 금융지원과 긴급복지를 받을 수 있고, 경·공매 특례는 없습니다.", "서울주거포털 전세사기피해자 결정 안내"),
    ("받지 못하는 경우", "보증보험에 들었거나, 보증금이 최우선변제 소액보증금 이하이거나, 대항력·우선변제권으로 보증금 전액을 돌려받을 수 있으면 해당하지 않습니다.", "서울주거포털 전세사기피해자 결정 안내"),
    ("신청", "전세사기피해자 지원관리시스템(온라인)이나 주소지 시·군·구(이사했다면 피해주택이 있는 시·군·구)에 신청합니다. 시·도 조사 30일, 위원회 결정 30일(15일 연장 가능)이 걸리고, 결과를 받은 날부터 30일 안에 이의신청할 수 있습니다. 특별법은 2027년 5월 31일까지 효력이 있습니다.", "서울주거포털 안내, 특별법 부칙"),
]
m_how = [
    ("계산", "보증금의 3분의 1에서 피해회복금(경매 배당액, 집주인 등에게서 돌려받은 돈, 경매차익 지원액, 임대료 재정지원액)을 뺀 금액을 줍니다.", "국토교통부 보도(대한민국 정책브리핑 2026.11.9)"),
    ("대상", "피해자로 결정된 세입자 가운데 보증금이 5억 원 이하이고 피해회복금이 보증금의 3분의 1에 못 미치는 사람입니다. 이미 경·공매가 끝난 피해자도 받을 수 있습니다.", "국토교통부 보도(대한민국 정책브리핑 2026.11.9), 특별법 제25조의9(2026.11.13 시행)"),
    ("신청과 결정", "LH 청약플러스(온라인)나 LH 지역본부에 신청합니다. 경·공매가 끝난 뒤(LH가 집을 사들이는 경우는 경매차익 산정 뒤)에 신청하고, LH는 90일 안에 결정합니다(30일 연장 가능). 결정에 이의가 있으면 30일 안에 신청합니다. 피해자로 결정된 날부터 3년 안에 신청해야 하고, 제도 시행 전에 결정된 피해자는 2026년 11월 13일부터 3년을 셉니다.", "대한민국 정책브리핑 2026.11.9, 특별법 제25조의9"),
    ("신탁사기 등", "권한 없는 사람과 계약한 피해자는 집 처분이 끝나기 전에도 3분의 1에서 이미 받은 돈을 뺀 금액을 먼저 받고 나중에 정산합니다(선지급-후정산).", "대한민국 정책브리핑 2026.11.9"),
    ("받지 못하는 경우", "대한민국 국적이 없거나, 피해주택을 직접 샀거나, 2026년 11월 13일 뒤 시작된 경·공매에서 배당요구를 하지 않았거나, 선지급금을 이미 받은 경우는 신청할 수 없다고 안내됐습니다. 최소지원금을 받으면 공공임대주택 지원은 받을 수 없습니다.", "특별법 제25조의9 제2항·제3항(언론 정리)"),
]
f_why = [
    ("우선매수권이 실제로 쓰인 규모", "보도 사례 G03에 따르면 2026년 7월 말까지 피해자 결정이 4만 278건이었고, 피해자가 넘긴 우선매수권으로 LH가 사들인 피해주택이 1만 256호였습니다. 피해자는 경매 차익을 보증금 삼아 최대 10년을 그 집에 삽니다.", "뉴시스 2026.8.7 보도(국토교통부 집계)"),
    ("직접 행사한 사례", "보도 사례 G04에서는 LH 지원을 받을 수 없던 외국인 피해자가 1순위 입찰가로 우선매수권을 직접 행사해 집을 낙찰받았습니다.", "주간경향 2025.8.25 보도"),
    ("처음 값", "보도 사례 G06의 서울 은평구 피해자는 보증금 2억 5천만 원을 돌려받지 못했습니다. 이 보증금을 처음 값으로 넣었습니다.", "YTN 2023.5.2 보도"),
]
m_why = [
    ("처음 값", "보도 사례 G06의 서울 은평구 피해자는 보증금 2억 5천만 원을 한 푼도 돌려받지 못했습니다. 이 금액을 넣으면 최소보장으로 받을 금액이 나옵니다(피해자 결정을 받았다고 가정).", "YTN 2023.5.2 보도"),
    ("아직 지급 사례는", "보도 사례 G05처럼 제도가 2026년 11월 13일 시작돼, 실제 지급 사례는 아직 공개되지 않았습니다. 사례가 나오면 바꾸겠습니다.", "뉴스토마토 2026.11.11 보도"),
]
links_f = [LINK(URL("G03"), "보도 사례 G03 원문 보기"), LINK(URL("G04"), "보도 사례 G04 원문 보기"), LINK(URL("G06"), "보도 사례 G06 원문 보기")]
links_m = [LINK(URL("G06"), "보도 사례 G06 원문 보기"), LINK(URL("G05"), "보도 사례 G05 원문 보기"),
           LINK("https://www.korea.kr/news/policyNewsView.do?newsId=148975298", "정책브리핑 최소보장제 안내 보기")]
body = '\n'.join([
    block([numfield("cf-dep", "1. 보증금", "depText", "onDep")]), '',
    '  <sc-if value="{{isCheck}}" hint-placeholder-val="{{ true }}">', checklist("items", "cf-items", "2. 해당하는 것을 고르십시오", count=5), '  </sc-if>',
    '  <sc-if value="{{isMin}}" hint-placeholder-val="{{ false }}">',
    block([pills("kinds", "cf-kind", "2. 어떤 피해입니까?", cols=2, count=2),
           numfield("cf-back", "3. 경매 배당·집주인 등에게서 돌려받은 돈", "backText", "onBack"), numfield("cf-aid", "4. 경매차익·임대료로 지원받은 돈", "aidText", "onAid")]),
    '  </sc-if>', '',
    RESULT(22, cap=True), '',
    toggle("how", "계산 방법", [only("isCheck", [item(*x) for x in f_how]), only("isMin", [ROWS] + [item(*x) for x in m_how], ph=False)]),
    toggle("why", "판단 근거", [INTRO(WHY_CASE), only("isCheck", [item(a, b, c, pre="출처") for a, b, c in f_why] + links_f),
                              only("isMin", [item(a, b, c, pre="출처") for a, b, c in m_why] + links_m, ph=False)])])
js_body = r"""    var min = mode === 'min';
    var ITEMS = """ + json.dumps(F_ITEMS, ensure_ascii=False) + r""";
    var c = s.items;
    var depOk = s.dep > 0 && s.dep <= 50000;
    var depMaybe = s.dep > 50000 && s.dep <= 70000;
    var text, line, cap, color = tone;
    var howRows = [];
    if (!min) {
      var all = c[0] && c[1] && c[2] && c[3] && c[4] && (depOk || depMaybe);
      var part = !c[0] && c[2] && c[3] && c[4] && (depOk || depMaybe);
      if (all) {
        text = '피해자 결정을 신청해 볼 만합니다';
        line = mode === 'support' ? '결정을 받으면 저리 대출·대환, 공공임대, 긴급복지, 경·공매 유예와 대행 지원 등을 받을 수 있습니다.' :
               '결정을 받으면 경매에서 같은 값으로 먼저 사들일 수 있는 우선매수권이 생기고, LH에 넘기면 LH가 사들여 그 집에 최대 10년 살 수 있습니다.';
        cap = depMaybe ? '보증금이 5억 원을 넘어, 위원회가 시·도 기준을 올린 경우에만 대상이 됩니다.' : '';
      } else if (part) {
        text = '일부 지원만 받을 수 있습니다'; color = '#8A5300';
        line = '대항력이 없어도 보증금과 집주인 의도 요건을 갖추면 일반 금융지원과 긴급복지를 받을 수 있고, 경·공매 특례는 없습니다.';
        cap = '';
      } else {
        text = '요건이 부족합니다'; color = '#9E2B25';
        var miss = [];
        if (!c[0]) miss.push('대항력·확정일자');
        if (!(depOk || depMaybe)) miss.push('보증금 7억 원 이하');
        if (!c[1]) miss.push('2명 이상의 피해');
        if (!c[2]) miss.push('집주인 의도 의심');
        if (!c[3]) miss.push('2025년 5월 31일까지 맺은 계약');
        if (!c[4]) miss.push('보증보험·자력 회수가 없을 것');
        line = '부족한 요건: ' + miss.join(', ') + '.';
        cap = '경매가 이미 끝났다면 대항력과 다수 피해 요건은 보지 않으니 지자체에 문의해 보십시오.';
      }
    } else {
      var third = s.dep / 3;
      var got = s.back + s.aid;
      var pay = Math.max(0, third - got);
      howRows = [row('보증금의 3분의 1', won(third)), row('피해회복금 합계', won(got)), row('최소지원금', won(pay), true)];
      if (s.dep <= 0) { text = '보증금을 넣어 주십시오'; line = ''; cap = ''; color = '#8A5300'; }
      else if (s.dep > 50000) { text = '대상이 아닙니다'; line = '최소지원금은 보증금 5억 원 이하인 피해자가 받습니다.'; cap = ''; color = '#9E2B25'; }
      else if (pay <= 0) { text = '받을 금액이 없습니다'; line = '이미 돌려받은 돈이 보증금의 3분의 1(' + won(third) + ') 이상입니다.'; cap = ''; color = '#8A5300'; }
      else {
        text = '약 ' + won(pay);
        line = '보증금의 3분의 1(' + won(third) + ')에서 돌려받은 ' + won(got) + '을 뺀 금액입니다.';
        cap = s.kind === 'trust' ? '신탁사기 등은 경·공매가 끝나기 전에 먼저 받고 나중에 정산합니다.' : '경·공매가 끝난 뒤 LH에 신청하고, 받으면 공공임대주택 지원은 받을 수 없습니다.';
      }
    }"""
js_ret = r"""      isCheck: !min, isMin: min,
      items: checks(ITEMS, 'items'), kinds: pick([['normal', '일반 피해'], ['trust', '신탁사기 등 무권계약']], s.kind, 'kind'),
      depText: comma(s.dep), backText: comma(s.back), aidText: comma(s.aid), howRows: howRows,
      resultLabel: min ? '최소보장으로 받을 금액(2026년 11월 13일부터)' : '피해자 결정 요건 점검', resultText: text, resultLine: line, capLine: cap, resultColor: color,
      onDep: function (e) { self.setState({ dep: num(e) }); },
      onBack: function (e) { self.setState({ back: num(e) }); },
      onAid: function (e) { self.setState({ aid: num(e) }); }"""
js = script("{ more: '', dep: 25000, items: [true, true, true, true, true], kind: 'normal', back: 0, aid: 0 }", js_body, js_ret, "#8A2F2A")
js = js.replace("    var mode = String(props.mode ?? '');\n    this.state", "    this.state", 1)
title_hole, lead_hole = "{{title}}", "{{lead}}"
js = js.replace("      isCheck: !min, isMin: min,",
    "      isCheck: !min, isMin: min,\n      title: min ? '보증금 3분의 1 최소보장 계산' : '전세사기 피해자 요건 점검',\n      lead: min ? '피해자로 결정됐는데 돌려받은 돈이 보증금의 3분의 1에 못 미치면 그 차액을 받습니다.' : '네 가지 요건을 갖추면 피해자로 결정돼 우선매수권과 주거·금융 지원을 받을 수 있습니다.',")
hf = rnd(h_total([h_head("전세사기 피해자 요건 점검", "네 가지 요건을 갖추면 피해자로 결정돼 우선매수권과 주거·금융 지원을 받을 수 있습니다."), h_num("1. 보증금"), h_checks(F_ITEMS),
                  h_result(22, "피해자 결정을 신청해 볼 만합니다", "결정을 받으면 경매에서 같은 값으로 먼저 사들일 수 있는 우선매수권이 생기고, LH에 넘기면 LH가 사들여 그 집에 최대 10년 살 수 있습니다.",
                           "보증금이 5억 원을 넘어, 위원회가 시·도 기준을 올린 경우에만 대상이 됩니다."),
                  max(h_how(f_how), h_why(WHY_CASE, f_why, 3)), 45]))
hm = rnd(h_total([h_head("보증금 3분의 1 최소보장 계산", "피해자로 결정됐는데 돌려받은 돈이 보증금의 3분의 1에 못 미치면 그 차액을 받습니다."),
                  h_stack([h_num("1. 보증금"), h_pills(2, 2), h_num("3. 경매 배당·집주인 등에게서 돌려받은 돈"), h_num("4. 경매차익·임대료로 지원받은 돈")], 10),
                  h_result(22, "약 8,333만 3,300원", "보증금의 3분의 1(8,333만 3,300원)에서 돌려받은 0원을 뺀 금액입니다.", "경·공매가 끝난 뒤 LH에 신청하고, 받으면 공공임대주택 지원은 받을 수 없습니다."),
                  max(h_how(m_how, [h_rows([("보증금의 3분의 1", "8,333만 3,300원"), ("피해회복금 합계", "0원"), ("최소지원금", "8,333만 3,300원")])]), h_why(WHY_CASE, m_why, 3)), 45]))
H3["CalcFraud-check"] = hf
H3["CalcFraud-min"] = hm
write("CalcFraud", "계산기. 전세사기 피해자", "cf", title_hole, lead_hole, body, js,
      '{"tone":{"editor":"color","default":"#8A2F2A"},"mode":{"editor":"enum","options":["priority","support","min"],"default":"priority"},"$preview":{"width":320,"height":%d}}', hf)

# =====================================================================
# H. 서류 점검표 (카드 6·7·8·14)
# =====================================================================
DOCS = {
  "trust": {
    "title": "신탁 등기 점검", "lead": "등기부에 '신탁'이 있으면 임대 권한이 신탁회사에 있을 수 있습니다.",
    "flag": "등기부 갑구(소유권)에 '신탁' 등기가 있습니다",
    "items": ["신탁원부를 떼어 임대 권한이 누구에게 있는지 확인했습니다",
              "신탁회사(수탁자)와 대출 은행(우선수익자)의 임대 동의서를 받았습니다",
              "보증금을 동의서에 적힌 계좌(보통 신탁회사)로 보냅니다"],
    "none": "신탁 등기가 없다면 이 점검은 해당하지 않습니다.",
    "how": [("어디를 보나", "등기부등본 갑구 마지막 소유권 줄의 등기 목적에 '신탁'이 있고 권리자가 신탁회사이면 신탁된 집입니다. 신탁원부는 등기소나 인터넷등기소에서 발급받습니다.", "부동산등기법, 신탁법"),
            ("왜 동의가 필요한가", "담보신탁된 집은 따로 정하지 않으면 임대 권한이 신탁회사에 있어, 원래 집주인과만 맺은 계약은 보호받기 어렵습니다.", "신탁법, 대법원 2018다44879·44886")],
    "why": [("동의 없이 맺은 계약", "판례 P02에서 담보신탁된 주택을 원래 집주인이 신탁회사 동의 없이 세놓았는데, 대법원은 임대 권한이 신탁회사에 있어 원칙적으로 보호받기 어렵다고 봤습니다. 다만 원래 집주인이 소유권을 되찾으면 그때부터 대항력이 생긴다고 했습니다.", "대법원 2018다44879·44886 판결")],
    "links": [("P02", "판례 P02 판결문 보기")]},
  "neighborhood": {
    "title": "근린생활시설 점검", "lead": "건축물대장 용도가 주택이 아니면 전세대출과 보증보험이 막힐 수 있습니다.",
    "flag": "건축물대장 주용도에 '근린생활시설'이 적혀 있습니다",
    "items": ["계약할 호실의 용도(집합건물은 전유부)를 따로 확인했습니다",
              "은행과 보증기관에 전세대출·반환보증이 되는지 미리 물어봤습니다",
              "주거용으로 고친 부분이 위반건축물로 올라 있지 않은지 확인했습니다"],
    "none": "용도가 주택이라면 이 점검은 해당하지 않습니다.",
    "how": [("어디를 보나", "정부24에서 건축물대장을 열람해 표제부의 주용도를 봅니다. 집합건물은 호실마다 전유부의 용도를 따로 확인합니다.", "건축물대장의 기재 및 관리 등에 관한 규칙"),
            ("보증·대출", "HUG 반환보증의 대상은 단독·다가구·다중·연립·다세대·노인복지주택·주거용 오피스텔·아파트라, 근린생활시설은 원칙적으로 들어가지 않습니다.", "HUG 전세보증금반환보증 안내, 건축법 시행령 별표 1")],
    "why": [("근린생활시설에 살다 생긴 피해", "보도 사례 G06의 서울 은평구 전세사기 피해자가 살던 집은 근린생활시설(상업용 빌라)이었고, 보증금 2억 5천만 원을 돌려받지 못했습니다. 주택이 아니어서 여러 제도의 보호를 받기 어려웠고, 할 수 있었던 건 전입신고와 확정일자뿐이었다고 했습니다.", "YTN 2023.5.2 보도")],
    "links": [("G06", "보도 사례 G06 원문 보기")]},
  "violation": {
    "title": "위반건축물 점검", "lead": "건축물대장에 위반건축물로 올라 있으면 보증보험 가입이 거절될 수 있습니다.",
    "flag": "건축물대장 첫 장 오른쪽 위에 '위반건축물' 표시가 있습니다",
    "items": ["대장 뒤쪽 변동사항에서 무엇을, 어느 층·호실에서 위반했는지 확인했습니다",
              "중개대상물 확인·설명서의 위반건축물 여부가 대장과 같은지 확인했습니다",
              "보증기관에 반환보증 가입이 되는지 미리 확인했습니다"],
    "none": "위반건축물 표시가 없다면 이 점검은 해당하지 않습니다.",
    "how": [("어디를 보나", "건축물대장 첫 장 오른쪽 위의 표시와, 뒤쪽 변동사항란의 위반 일자·내용을 봅니다.", "건축물대장의 기재 및 관리 등에 관한 규칙"),
            ("어떤 일이 생기나", "보증기관은 위반건축물의 반환보증 가입을 원칙적으로 받지 않습니다. 시정될 때까지 이행강제금이 집주인에게 나오고, 원상복구 명령이 내려지면 살던 방이 없어질 수도 있습니다.", "건축법 제79조·제80조, HUG 안내")],
    "why": [("확인·설명서에 '적법'으로 적은 중개사", "판례 P05에서 중개법인은 위반건축물인데도 확인·설명서에 '적법'으로 적었고, 선순위 보증금도 집주인 말만 듣고 적었습니다. 세입자는 경매에서 한 푼도 받지 못했고, 법원은 중개법인·대표·공인중개사협회의 배상 책임을 인정했습니다.", "서울중앙지법 2024나121(법률신문 2025.1.4 보도)")],
    "links": [("P05", "판례 P05 기사 원문 보기")]},
  "agent": {
    "title": "대리인 계약 점검", "lead": "집주인 본인이 아니면 대리권부터 확인하셔야 합니다.",
    "flag": "집주인이 아닌 대리인과 계약합니다",
    "items": ["위임장에 집주인의 인감도장이 찍혀 있고, 주소·보증금 등 계약 내용이 적혀 있습니다",
              "집주인의 인감증명서(최근 발급)를 받아 위임장 도장과 맞춰 봤습니다",
              "집주인과 직접 통화(영상통화)해 대리를 맡겼는지 확인했습니다",
              "보증금을 집주인 명의 계좌로 보냅니다"],
    "none": "집주인 본인과 계약한다면 신분증과 등기부의 소유자가 같은지만 확인하십시오.",
    "how": [("왜 확인하나", "대리권이 없는 사람과 맺은 계약은 원칙적으로 집주인에게 효력이 없습니다. 세입자가 믿을 만한 이유가 있었는지는 법원이 따로 따집니다.", "민법 제114조·제125조·제126조·제130조"),
            ("송금 계좌", "대리인 계좌로 보증금을 보내면 돌려받기 어려워질 수 있어, 집주인 명의 계좌로 보내는 것이 원칙입니다.", "공인중개사법 제25조(확인·설명)")],
    "why": [("위조 위임장으로 가로챈 보증금", "판례 P06에서 집주인이 임대 업무를 맡긴 중개보조원이 위임장을 위조해 보증금 6,800만 원을 가로챘습니다. 세입자가 도장·위임장·연락처를 꼼꼼히 확인하지 않아 대리권은 인정되지 않았고, 집주인의 감독 책임만 인정돼 보증금의 60%인 4,080만 원만 배상받았습니다.", "의정부지법 2024나219187(로톡 판결 정리)")],
    "links": [("P06", "판례 P06 판결 정리 보기")]},
}
modes = list(DOCS)
js_docs = json.dumps({k: {"title": v["title"], "lead": v["lead"], "flag": v["flag"], "items": v["items"], "none": v["none"]} for k, v in DOCS.items()}, ensure_ascii=False)
how_parts = [only("m_" + k, [item(*x) for x in v["how"]], ph=(k == "trust")) for k, v in DOCS.items()]
why_parts = [INTRO(WHY_CASE)] + [only("m_" + k, [item(a, b, c, pre="출처") for a, b, c in v["why"]] + [LINK(URL(cid), t) for cid, t in v["links"]], ph=(k == "trust")) for k, v in DOCS.items()]
body = '\n'.join([
    checklist("flagList", "cd-flag", "1. 해당합니까?", count=1),
    '  <sc-if value="{{flagged}}" hint-placeholder-val="{{ true }}">', checklist("items", "cd-items", "2. 확인한 것을 고르십시오", count=4), '  </sc-if>', '',
    RESULT(22), '',
    toggle("how", "확인 방법", how_parts),
    toggle("why", "판단 근거", why_parts)])
js_body = r"""    var DOCS = """ + js_docs + r""";
    var m = DOCS[mode] ? mode : 'trust';
    var d = DOCS[m];
    var flagged = !!s.flag[0];
    var done = d.items.filter(function (x, i) { return !!s.items[i]; }).length;
    var left = d.items.filter(function (x, i) { return !s.items[i]; });
    var text, line, color = tone;
    if (!flagged) { text = '해당하지 않습니다'; line = d.none; }
    else if (done === d.items.length) { text = d.items.length + '개 모두 확인했습니다'; line = '서류로 확인할 것은 마쳤습니다. 확인한 서류는 사본으로 보관해 두십시오.'; }
    else { text = d.items.length + '개 중 ' + done + '개 확인'; color = '#9E2B25'; line = '아직 남은 것: ' + left.join(' / ') + '. 확인하기 전에는 계약금을 보내지 마십시오.'; }"""
js_ret = r"""      title: d.title, lead: d.lead, flagged: flagged,
      flagList: checks([d.flag], 'flag'), items: checks(d.items, 'items'),
      m_trust: m === 'trust', m_neighborhood: m === 'neighborhood', m_violation: m === 'violation', m_agent: m === 'agent',
      resultLabel: '점검 결과', resultText: text, resultLine: line, resultColor: color"""
js = script("{ more: '', flag: [true], items: [false, false, false, false] }", js_body, js_ret, "#1F5A46")
js = js.replace("    var mode = String(props.mode ?? '');\n    this.state", "    this.state", 1)
hd = {}
for k, v in DOCS.items():
    hd[k] = rnd(h_total([h_head(v["title"], v["lead"]), h_checks([v["flag"]]), h_checks(v["items"]),
                         h_result(22, "%d개 중 0개 확인" % len(v["items"]), "아직 남은 것: " + " / ".join(v["items"]) + ". 확인하기 전에는 계약금을 보내지 마십시오."),
                         max(h_how(v["how"]), h_why(WHY_CASE, v["why"], len(v["links"]))), 45]))
    H3["CheckDocs-" + k] = hd[k]
write("CheckDocs", "점검표. 서류 확인", "cd", "{{title}}", "{{lead}}", body, js,
      '{"tone":{"editor":"color","default":"#1F5A46"},"mode":{"editor":"enum","options":["trust","neighborhood","violation","agent"],"default":"trust"},"$preview":{"width":320,"height":%d}}', hd["trust"])

json.dump(H3, open(os.path.join(G, "heights3.json"), "w"), ensure_ascii=False, indent=1)
print(H3)
