import math, json, sys
import os
G = os.path.dirname(os.path.abspath(__file__))  # 이 프로그램이 있는 gen 폴더
D = os.path.join(os.path.dirname(G), "design", "project") + "/"  # 시안 파일 폴더(gen 옆의 design/project)
sys.path.insert(0, G)
import data

CASE = {c[0]: c for c in data.CASES}
URL = lambda cid: CASE[cid][9].replace("&", "&amp;")
REB = URL("C25")
KHAN = "https://www.khan.co.kr/article/202510130600041/"

# ---------- 공용 조각 ----------
CHEV = lambda k: '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true" style="flex-shrink: 0; transform: rotate({{%sDeg}}deg)"><path d="M4 6l4 4 4-4" stroke="#55605A" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>' % k
def toggle(key, label, inner, ind=2, bg="#FFFFFF"):
    P = " " * ind; K = key[0].upper() + key[1:]
    out = [P + '<div style="border-top: 1px solid #D9DEE6; display: flex; flex-direction: column">',
           P + '  <button type="button" aria-expanded="{{%sExpanded}}" onClick="{{toggle%s}}" style="font: inherit; font-size: 14px; font-weight: 600; min-height: 44px; padding: 10px 0 0; border: 0; background: transparent; color: #1D2A24; display: flex; align-items: center; justify-content: space-between; gap: 8px; text-align: left">' % (key, K),
           P + '    <sc-if value="{{%sClosed}}" hint-placeholder-val="{{ true }}"><span>%s 보기</span></sc-if>' % (key, label),
           P + '    <sc-if value="{{%s}}" hint-placeholder-val="{{ false }}"><span>%s 접기</span></sc-if>' % (key, label),
           P + '    ' + CHEV(key),
           P + '  </button>',
           P + '  <sc-if value="{{%s}}" hint-placeholder-val="{{ false }}">' % key,
           P + '    <div style="margin-top: 8px; background: %s; border-radius: 8px; padding: 12px; display: flex; flex-direction: column; gap: 12px">' % bg]
    for ln in "\n".join(inner).split("\n"):
        out.append(P + "      " + ln.strip() if ln.strip() else "")
    out += [P + '    </div>', P + '  </sc-if>', P + '</div>']
    return "\n".join(out)
def item(label, text, src=None, pre="근거"):
    o = ['<div style="display: flex; flex-direction: column; gap: 4px">',
         '<span style="font-size: 12.5px; font-weight: 600; color: {{tone}}">%s</span>' % label,
         '<span style="font-size: 13.5px; line-height: 1.6">%s</span>' % text]
    if src: o.append('<span style="font-size: 12px; line-height: 1.5; color: #55605A">%s: %s</span>' % (pre, src))
    o.append('</div>')
    return "\n".join(o)
def only(hole, parts, ph=True):
    return "\n".join(['<sc-if value="{{%s}}" hint-placeholder-val="{{ %s }}">' % (hole, "true" if ph else "false"),
                      '<div style="display: flex; flex-direction: column; gap: 12px">'] + parts + ['</div>', '</sc-if>'])
LINK = lambda url, t: '<a href="%s" target="_blank" rel="noopener" style="font-size: 13.5px; min-height: 44px; display: flex; align-items: center">%s</a>' % (url, t)
INTRO = lambda t: '<p style="margin: 0; font-size: 12.5px; line-height: 1.6; color: #55605A">%s</p>' % t
ROWS = "\n".join(['<div style="display: flex; flex-direction: column; gap: 6px; font-size: 13.5px">',
                  '<sc-for list="{{howRows}}" as="h" hint-placeholder-count="6">',
                  '<div style="display: flex; justify-content: space-between; gap: 10px"><span style="color: #3C4842">{{h.label}}</span><span style="text-align: right; font-weight: {{h.weight}}; color: {{h.color}}">{{h.value}}</span></div>',
                  '</sc-for>', '</div>'])
def numfield(fid, label, hole, handler, unit="만 원"):
    return '''    <div style="display: flex; flex-direction: column; gap: 6px">
      <label for="%s" style="font-size: 13.5px; font-weight: 600">%s</label>
      <div style="display: flex; align-items: center; background: #FFFFFF; border: 1px solid #C5CDD8; border-radius: 8px; padding: 0 12px; height: 48px">
        <input id="%s" inputmode="numeric" value="{{%s}}" onChange="{{%s}}" style="flex: 1; min-width: 0; border: 0; outline: none; font: inherit; font-size: 16px; text-align: right; background: transparent; color: #1D2A24">
        <span style="font-size: 13px; color: #55605A; margin-left: 6px">%s</span>
      </div>
    </div>''' % (fid, label, fid, hole, handler, unit)
HELPTXT = lambda t: '    <span style="font-size: 12.5px; line-height: 1.5; color: #55605A">%s</span>' % t
def RESULT(fs=28, cap=False):
    return '''  <div aria-live="polite" style="background: #FFFFFF; border-radius: 10px; padding: 14px; display: flex; flex-direction: column; gap: 6px; border: 1px solid #D9DEE6">
    <span style="font-size: 13px; color: #55605A">{{resultLabel}}</span>
    <span style="font-size: %dpx; font-weight: 600; line-height: 1.3; color: {{resultColor}}">{{resultText}}</span>
    <span style="font-size: 13.5px; line-height: 1.6">{{resultLine}}</span>%s
  </div>''' % (fs, '\n    <span style="font-size: 13.5px; line-height: 1.6">{{capLine}}</span>' if cap else '')
SELECT_STYLE = "font: inherit; font-size: 16px; height: 48px; box-sizing: border-box; padding: 0 12px; border: 1px solid #C5CDD8; border-radius: 8px; background: #FFFFFF; color: #1D2A24"
def checkbtn(key, handler, text):
    return '''      <button type="button" aria-pressed="{{%sPressed}}" onClick="{{%s}}" style="text-align: left; font: inherit; font-size: 14px; min-height: 48px; padding: 10px 12px; border-radius: 8px; border: 1px solid #C5CDD8; background: #FFFFFF; color: #1D2A24; display: flex; align-items: center; gap: 10px">
        <span style="width: 20px; height: 20px; border-radius: 4px; border: 1.6px solid {{%sBorder}}; background: {{%sBg}}; flex-shrink: 0; box-sizing: border-box"></span>
        <span>%s</span>
      </button>''' % (key, handler, key, key, text)
ACC = """      how: s.more === 'how', howClosed: s.more !== 'how', howExpanded: s.more === 'how' ? 'true' : 'false', howDeg: s.more === 'how' ? 180 : 0,
      toggleHow: function () { self.setState({ more: s.more === 'how' ? '' : 'how' }); },
      why: s.more === 'why', whyClosed: s.more !== 'why', whyExpanded: s.more === 'why' ? 'true' : 'false', whyDeg: s.more === 'why' ? 180 : 0,
      toggleWhy: function () { self.setState({ more: s.more === 'why' ? '' : 'why' }); },"""
HELP = """    var num = function (e) { return parseInt(String(e.target.value).replace(/[^0-9]/g, ''), 10) || 0; };
    var comma = function (v) { return Number(v).toLocaleString('ko-KR'); };
    var won = function (manwon) {
      var v = Math.round(manwon * 10000 / 100) * 100;
      if (v <= 0) return '0원';
      var eok = Math.floor(v / 100000000), man = Math.floor((v % 100000000) / 10000), rest = v % 10000;
      var out = (eok ? eok + '억 ' : '') + (man ? comma(man) + '만 ' : '');
      if (rest) return out + comma(rest) + '원';
      return out.trim() + ' 원';
    };"""

def page(title, sid, h2, lead, body, script, props):
    return '''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>''' + title + '''</title>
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
<section aria-labelledby="''' + sid + '''-h" style="width: 100%; box-sizing: border-box; background: #F2F5F9; border-radius: 12px; padding: 16px; display: flex; flex-direction: column; gap: 14px; font-family: 'IBM Plex Sans KR', sans-serif; color: #1D2A24">
  <div style="display: flex; flex-direction: column; gap: 4px">
    <h2 id="''' + sid + '''-h" style="margin: 0; font-size: 15px; font-weight: 600">''' + h2 + '''</h2>
    <span style="font-size: 13px; color: #3C4842; line-height: 1.55">''' + lead + '''</span>
  </div>

''' + body + '''
</section>
</x-dc>
<script type="text/x-dc" data-dc-script data-props=\'''' + props + '''\'>
''' + script + '''
</script>
</body>
</html>
'''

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
    return max(1, math.ceil(sum(cw(c, fs) for c in t) * 1.06 / w))
W, PW = 280, 256
def h_stack(hs, gap): return sum(hs) + gap * (len(hs) - 1)
def h_head(t, lead): return lines(t, 15, W) * 22.5 + 4 + lines(lead, 13, W) * 20.2
def h_num(label): return lines(label, 13.5, W) * 20.3 + 6 + 48
def h_help(t): return lines(t, 12.5, W) * 18.8
def h_check(t): return max(48, lines(t, 14, W - 56) * 21 + 22)
def h_result(fs, text, line, cap=None):
    h = 30 + 19.5 + 6 + lines(text, fs, W - 30) * fs * 1.3 + 6 + lines(line, 13.5, W - 30) * 21.6
    if cap: h += 6 + lines(cap, 13.5, W - 30) * 21.6
    return h
def h_item(label, text, src=None, pre="근거"):
    h = 18.8 + 4 + lines(text, 13.5, PW) * 21.6
    if src: h += 4 + lines(pre + ": " + src, 12, PW) * 18
    return h
def h_intro(t): return lines(t, 12.5, PW) * 20
def h_rows(rows): return h_stack([max(lines(a, 13.5, PW * 0.58), lines(b, 13.5, PW * 0.4)) * 21.6 for a, b in rows], 6)
def h_toggle(content): return 45 + (8 + 24 + h_stack(content, 12) if content else 0)
def h_total(children): return 32 + h_stack(children, 14)
def rnd(h): return int(math.ceil((h + 40) / 10.0) * 10)

HEIGHTS = {}

# =====================================================================
# 1. 최우선변제 (카드 9)
# =====================================================================
regions = [("seoul", "서울"), ("gwamil", "과밀억제권역(인천·의정부·수원·성남·고양 등)"), ("sejong", "세종"), ("yongin", "용인"),
           ("hwaseong", "화성"), ("gimpo", "김포"), ("metro", "부산·대구·대전·울산·광주광역시"), ("ansan", "안산"),
           ("gjgwangju", "경기 광주"), ("paju", "파주"), ("icheon", "이천·평택"), ("other", "그 밖의 지역")]
P_TITLE, P_LEAD = "먼저 돌려받는 보증금(최우선변제)", "집이 경매로 넘어가도 소액임차인은 보증금 일부를 다른 빚보다 먼저 받습니다."
P_CHECK = "등기부에 근저당이 하나도 없습니다"
P_DATE = "가장 먼저 설정된 근저당의 접수일(등기부 을구)"
p_how = [
    ('적용한 기준표', '{{periodLabel}}'),
    ("어느 기준표를 쓰나", "계약일이나 전입일이 아니라, 등기부에서 가장 먼저 설정된 근저당의 날짜에 시행되던 기준표를 씁니다. 근저당이 없으면 지금 기준표를 씁니다.", "주택임대차보호법 시행령 부칙(개정 때마다의 경과조치)"),
    ("받으려면", "경매신청 등기 전에 전입신고와 입주를 마쳐야 하고, 배당요구 마감일까지 배당요구를 하셔야 합니다. 받는 돈은 집값(낙찰대금)의 2분의 1을 넘지 못하고, 소액임차인이 여럿이면 그 안에서 나눕니다.", "주택임대차보호법 제8조, 같은 법 시행령 제10조·제11조, 민사집행법 제88조"),
    ("지역 구분", "과밀억제권역은 수도권정비계획법이 정한 구역이라 같은 시 안에서도 다를 수 있습니다. 시흥 반월특수지역, 남양주 일부, 인천 강화군·옹진군 등은 과밀억제권역이 아닙니다. 광역시의 군 지역(부산 기장군, 대구 달성군·군위군, 울산 울주군)은 그 밖의 지역으로 봅니다.", "수도권정비계획법 시행령 별표 1, 주택임대차보호법 시행령 제10조·제11조"),
    ("바뀔 수 있는 기준", "기준 시점을 근저당 설정일이 아니라 임대차 계약일로 바꾸는 법안이 국회에 올라 있습니다(2025년 10월 보도 기준).", "경향신문 2025.10.13 보도"),
]
p_why = [
    ("처음 값", "한국부동산원 상담사례 C25의 서울 오피스텔, 보증금 5천만 원입니다. 서울은 보증금 1억 6,500만 원 이하이면 5,500만 원까지 먼저 받으므로, 앞선 근저당이 없으면 5천만 원 전액이 대상입니다.", "한국부동산원 2025 임대차 상담사례집 72쪽"),
    ("같은 시라도, 근저당 날짜에 따라", "보도 사례 G08의 시흥 원룸(전세 8천만 원)은 반월특수지역이라 과밀억제권역이 아닌 그 밖의 지역으로 분류됐고, 근저당이 2018년 8월에 설정돼 한 달 뒤 오른 기준이 아니라 2016년 기준표(5천만 원 이하)가 적용됐습니다. 세입자는 최우선변제를 받지 못했습니다.", "경향신문 2025.10.13 보도"),
    ("소액임차인이 아니라면", "상담사례 C10의 성남 아파트 전세 2억 3천만 원은 소액임차인 기준(1억 4,500만 원 이하)을 넘어, 전세보증금반환보증 가입을 권했습니다.", "한국부동산원 2025 임대차 상담사례집 34쪽"),
]
how_html = ['<span style="font-size: 12.5px; font-weight: 600; color: {{tone}}">적용한 기준표: {{periodLabel}}</span>',
            '<sc-for list="{{tableRows}}" as="t" hint-placeholder-count="4">',
            '<div style="display: flex; flex-direction: column; gap: 2px; border-top: 1px solid #ECEFE9; padding-top: 8px">',
            '<span style="font-size: 13px; font-weight: {{t.weight}}">{{t.label}}</span>',
            '<span style="font-size: 13.5px; line-height: 1.6">{{t.text}}</span>',
            '</div>', '</sc-for>'] + [item(*x) for x in p_how[1:]]
why_html = [INTRO("법 조문이 아니라 실제 사례에서 가져온 내용입니다.")] + [item(a, b, c, pre="출처") for a, b, c in p_why] + \
           [LINK(REB, "한국부동산원 상담사례집 원문 보기"), LINK(KHAN, "보도 사례 G08 기사 원문 보기")]
body = '\n'.join([
    '  <div style="display: flex; flex-direction: column; gap: 10px">',
    '    <div style="display: flex; flex-direction: column; gap: 6px">',
    '      <label for="cp-region" style="font-size: 13.5px; font-weight: 600">1. 집이 있는 곳</label>',
    '      <select id="cp-region" value="{{region}}" onChange="{{onRegion}}" style="' + SELECT_STYLE + '">',
    "\n".join('        <option value="%s">%s</option>' % r for r in regions),
    '      </select>',
    '    </div>',
    numfield("cp-dep", "2. 내 보증금", "depText", "onDep"),
    '    <div style="display: flex; flex-direction: column; gap: 6px">',
    '      <span style="font-size: 13.5px; font-weight: 600">3. 앞선 근저당</span>',
    checkbtn("none", "toggleNone", P_CHECK),
    '      <sc-if value="{{hasMortgage}}" hint-placeholder-val="{{ false }}">',
    '        <div style="display: flex; flex-direction: column; gap: 6px">',
    '          <label for="cp-date" style="font-size: 13px; color: #3C4842">' + P_DATE + '</label>',
    '          <input id="cp-date" type="date" value="{{date}}" onChange="{{onDate}}" style="' + SELECT_STYLE + '">',
    '        </div>',
    '      </sc-if>',
    '    </div>',
    '  </div>', '',
    RESULT(28), '',
    toggle("how", "계산 방법", how_html),
    toggle("why", "판단 근거", why_html)])
script = r'''class Component extends DCLogic {
  constructor(props) {
    super(props);
    this.state = { more: '', region: 'seoul', dep: 5000, none: true, date: '' };
  }
  renderVals() {
    var self = this;
    var s = this.state;
    var tone = this.props.tone ?? '#1F5A46';
    var num = function (e) { return parseInt(String(e.target.value).replace(/[^0-9]/g, ''), 10) || 0; };
    var comma = function (v) { return Number(v).toLocaleString('ko-KR'); };
    var man = function (v) {
      v = Math.round(v);
      if (v <= 0) return '0원';
      var eok = Math.floor(v / 10000), rest = v % 10000;
      if (eok) return eok + '억' + (rest ? ' ' + comma(rest) + '만' : '') + ' 원';
      return comma(v) + '만 원';
    };
    // 지역 -> 구간(1 서울, 2 과밀 등, 3 광역시 등, 4 그 밖)
    var G23 = { seoul: 1, gwamil: 2, sejong: 2, yongin: 2, hwaseong: 2, gimpo: 2, metro: 3, ansan: 3, gjgwangju: 3, paju: 3, icheon: 3, other: 4 };
    var G18 = { seoul: 1, gwamil: 2, sejong: 2, yongin: 2, hwaseong: 2, gimpo: 3, metro: 3, ansan: 3, gjgwangju: 3, paju: 3, icheon: 4, other: 4 };
    var G16 = { seoul: 1, gwamil: 2, sejong: 3, yongin: 3, hwaseong: 4, gimpo: 3, metro: 3, ansan: 3, gjgwangju: 3, paju: 4, icheon: 4, other: 4 };
    var G10 = { seoul: 1, gwamil: 2, sejong: 4, yongin: 3, hwaseong: 4, gimpo: 3, metro: 3, ansan: 3, gjgwangju: 3, paju: 4, icheon: 4, other: 4 };
    var N23 = { 1: '서울', 2: '과밀억제권역·세종·용인·화성·김포', 3: '광역시·안산·경기 광주·파주·이천·평택', 4: '그 밖의 지역' };
    var N18 = { 1: '서울', 2: '과밀억제권역·세종·용인·화성', 3: '광역시·안산·김포·경기 광주·파주', 4: '그 밖의 지역' };
    var N16 = { 1: '서울', 2: '과밀억제권역', 3: '광역시·세종·안산·용인·김포·경기 광주', 4: '그 밖의 지역' };
    var N10 = { 1: '서울', 2: '과밀억제권역', 3: '광역시·안산·용인·김포·경기 광주', 4: '그 밖의 지역' };
    var P = [
      { from: '2023-02-21', label: '2023년 2월 21일부터(지금 기준)', t: { 1: [16500, 5500], 2: [14500, 4800], 3: [8500, 2800], 4: [7500, 2500] }, n: N23, g: G23 },
      { from: '2021-05-11', label: '2021년 5월 11일 ~ 2023년 2월 20일', t: { 1: [15000, 5000], 2: [13000, 4300], 3: [7000, 2300], 4: [6000, 2000] }, n: N23, g: G23 },
      { from: '2018-09-18', label: '2018년 9월 18일 ~ 2021년 5월 10일', t: { 1: [11000, 3700], 2: [10000, 3400], 3: [6000, 2000], 4: [5000, 1700] }, n: N18, g: G18 },
      { from: '2016-03-31', label: '2016년 3월 31일 ~ 2018년 9월 17일', t: { 1: [10000, 3400], 2: [8000, 2700], 3: [6000, 2000], 4: [5000, 1700] }, n: N16, g: G16 },
      { from: '2014-01-01', label: '2014년 1월 1일 ~ 2016년 3월 30일', t: { 1: [9500, 3200], 2: [8000, 2700], 3: [6000, 2000], 4: [4500, 1500] }, n: N10, g: G10 },
      { from: '2010-07-26', label: '2010년 7월 26일 ~ 2013년 12월 31일', t: { 1: [7500, 2500], 2: [6500, 2200], 3: [5500, 1900], 4: [4000, 1400] }, n: N10, g: G10 }
    ];
    var key = s.none ? '9999-12-31' : String(s.date || '');
    var per = null;
    for (var i = 0; i < P.length; i++) { if (key && key >= P[i].from) { per = P[i]; break; } }
    var g = per ? per.g[s.region] : 0;
    var row = per ? per.t[g] : null;
    var text, line, color = tone;
    if (!per) {
      color = '#8A5300';
      if (!key) {
        text = '날짜를 넣어 주십시오';
        line = '등기부 을구에서 가장 먼저 설정된 근저당의 접수일을 넣으시면 그날의 기준표로 계산합니다.';
      } else {
        text = '기준표 확인 필요';
        line = '2010년 7월 26일 전에 설정된 근저당이라, 그때 기준표를 국가법령정보센터에서 따로 확인하셔야 합니다.';
      }
    } else if (s.dep > 0 && s.dep <= row[0]) {
      text = man(Math.min(s.dep, row[1]));
      line = per.n[g] + ' 구간은 보증금 ' + man(row[0]) + ' 이하일 때 ' + man(row[1]) + '까지 먼저 받습니다.';
    } else {
      color = '#9E2B25';
      text = '해당하지 않습니다';
      line = per.n[g] + ' 구간은 보증금이 ' + man(row[0]) + ' 이하여야 합니다. 지금 보증금은 ' + man(s.dep) + '입니다.';
    }
    var tableRows = per ? [1, 2, 3, 4].map(function (k) {
      return { label: per.n[k] + (k === g ? ' (내 지역)' : ''), weight: k === g ? '600' : '400', text: '보증금 ' + man(per.t[k][0]) + ' 이하이면 ' + man(per.t[k][1]) + '까지' };
    }) : [];
    return {
''' + ACC + r'''
      tone: tone,
      region: s.region, depText: comma(s.dep), date: s.date,
      hasMortgage: !s.none,
      nonePressed: s.none ? 'true' : 'false', noneBg: s.none ? tone : '#FFFFFF', noneBorder: s.none ? tone : '#8D97A6',
      toggleNone: function () { self.setState({ none: !s.none }); },
      resultLabel: '경매 때 먼저 받을 수 있는 금액(최대)', resultText: text, resultLine: line, resultColor: color,
      periodLabel: per ? per.label : '확인 필요', tableRows: tableRows,
      onRegion: function (e) { self.setState({ region: e.target.value }); },
      onDep: function (e) { self.setState({ dep: num(e) }); },
      onDate: function (e) { self.setState({ date: e.target.value }); }
    };
  }
}'''
hp = h_total([
    h_head(P_TITLE, P_LEAD),
    h_stack([74, h_num("2. 내 보증금"), h_stack([20.3, h_check(P_CHECK), lines(P_DATE, 13, W) * 19.5 + 6 + 48], 6)], 10),
    h_result(28, "해당하지 않습니다", "광역시·안산·경기 광주·파주·이천·평택 구간은 보증금이 8,500만 원 이하여야 합니다. 지금 보증금은 1억 2,000만 원입니다."),
    max(h_toggle([19] + [1 + 8 + 19.5 * 2 + 2 + 21.6 * 2] * 4 + [h_item(a, b, c) for a, b, c in p_how[1:]]),
        h_toggle([h_intro("법 조문이 아니라 실제 사례에서 가져온 내용입니다.")] + [h_item(a, b, c, "출처") for a, b, c in p_why] + [44, 44])),
    45])
HEIGHTS["CalcPriority"] = rnd(hp)
open(D + "CalcPriority.dc.html", "w", encoding="utf-8").write(page("계산기. 최우선변제", "cp", P_TITLE, P_LEAD, body, script,
    '{"tone":{"editor":"color","default":"#1F5A46"},"$preview":{"width":320,"height":%d}}' % HEIGHTS["CalcPriority"]))

# =====================================================================
# 2. 선순위 보증금·보증보험 기준 (카드 2·10·11)
# =====================================================================
S_TITLE, S_LEAD = "내 앞에 있는 빚 계산", "앞선 근저당과 먼저 들어온 세입자 보증금을 더해, 내 보증금까지 보증보험 기준 안에 드는지 봅니다."
s_how = [
    ("보증기관 기준", "시세가 없으면 공시가격의 140%를 주택가격으로 봅니다. 앞선 빚과 내 보증금을 더한 금액이 주택가격의 90% 안이어야 하고, 앞선 근저당은 주택가격의 60% 안이어야 합니다. 이 계산기는 80%를 넘으면 기준 안이어도 여유가 적다고 따로 표시합니다.", "HUG 전세보증금반환보증 안내"),
    ("다가구·원룸 건물", "단독·다중·다가구주택은 나보다 먼저 들어온 세입자들의 보증금 합계도 앞선 빚으로 더합니다. 경매에서는 나보다 늦게 들어온 소액임차인도 최우선변제금만큼은 먼저 받기 때문에, HF 전세지킴보증은 나중에 들어온 세입자와 빈방의 최우선변제금 일부까지 앞선 보증금에 넣고, 근저당과 앞선 보증금의 합이 주택가액(주택가격의 90%)의 80% 이하인지도 봅니다.", "HUG 안내, 한국주택금융공사 전세지킴보증 안내, 주택임대차보호법 제8조"),
    ("어디서 확인하나", "근저당은 등기부 을구의 채권최고액을 더합니다. 먼저 들어온 세입자 보증금은 계약 전에 집주인 동의를 받아 주민센터에서 확정일자 부여현황을 열람하거나, 중개사의 확인·설명서로 확인합니다.", "주택임대차보호법 제3조의6, 공인중개사법 제25조"),
]
s_multi = [
    ("다가구 처음 값", "판례 P05의 다가구 사례입니다. 내 보증금 1억 원, 근저당 채권최고액 6억 3천만 원, 중개법인이 집주인 말만 듣고 적은 선순위 보증금 4억 2천만 원을 넣었습니다. 기사에 공시가격이 없어, 주택가격이 감정가 9억 7천만 원에 가깝도록 개별주택가격을 7억 원으로 넣었습니다.", "법률신문 2025.1.4 보도(서울중앙지법 2024나121)"),
    ("그 뒤 어떻게 됐나", "이 집은 8억 3천만 원에 낙찰됐고 세입자는 한 푼도 배당받지 못했습니다. 법원은 중개법인과 대표, 공인중개사협회가 배상해야 한다고 봤습니다.", "법률신문 2025.1.4 보도"),
    ("중개사가 확인할 일", "판례 J01은 다가구 일부를 중개하는 중개사가 다른 세입자의 보증금과 기간을 확인해 설명해야 하고, 집주인 말만 옮겨 적었다면 배상해야 한다고 봤습니다.", "대법원 2023. 11. 30. 선고 2023다259743 판결"),
]
s_apt = [
    ("계약 전에 계산하는 이유", "조정사례 W18에서는 보증 가입을 조건으로 전세보증금 1억 4,700만 원 계약 전에 200만 원을 냈다가 가입이 되지 않았습니다. 조건이었다는 합의가 확인되지 않아, 서로 합의해 계약을 풀고 100만 원만 돌려받았습니다.", "한국부동산원 조정위원회 누리집 조정사례(2022 게시)"),
    ("소액임차인이 아니라면", "상담사례 C10의 성남 아파트 전세 2억 3천만 원은 등기가 깨끗해도 최우선변제 대상이 아니어서, 전세권 설정이 어렵다면 반환보증 가입을 권했습니다.", "한국부동산원 2025 임대차 상담사례집 34쪽"),
]
S_APT_NOTE = "아파트·빌라·오피스텔의 처음 값은 첫 화면 계산기와 같은 예시입니다."
how_html = [ROWS] + [item(*x) for x in s_how]
why_html = [
    only("isMulti", [INTRO("법 조문이 아니라 실제 판례에서 가져온 내용입니다.")] + [item(a, b, c, pre="출처") for a, b, c in s_multi] +
         [LINK(URL("P05"), "판례 P05 기사 원문 보기"), LINK(URL("J01"), "판례 J01 게시글 원문 보기")]),
    only("isApt", ph=False, parts=[INTRO("법 조문이 아니라 실제 사례에서 가져온 내용입니다.")] + [item(a, b, c, pre="출처") for a, b, c in s_apt] +
         [INTRO(S_APT_NOTE), LINK(URL("W18"), "조정사례 W18 원문 보기"), LINK(REB, "한국부동산원 상담사례집 원문 보기")])]
body = '\n'.join([
    '  <div style="display: flex; flex-direction: column; gap: 8px">',
    '    <span id="cs-kind" style="font-size: 13.5px; font-weight: 600">1. 어떤 집입니까?</span>',
    '    <div role="group" aria-labelledby="cs-kind" style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px">',
    '      <sc-for list="{{kinds}}" as="k" hint-placeholder-count="2">',
    '        <button type="button" aria-pressed="{{k.pressed}}" onClick="{{k.pick}}" style="font: inherit; font-size: 14px; min-height: 44px; padding: 8px; border-radius: 8px; border: 1px solid {{k.border}}; background: {{k.bg}}; color: #1D2A24; font-weight: {{k.weight}}">{{k.label}}</button>',
    '      </sc-for>',
    '    </div>',
    '  </div>', '',
    '  <div style="display: flex; flex-direction: column; gap: 10px">',
    numfield("cs-price", "{{priceLabel}}", "priceText", "onPrice"),
    HELPTXT("{{priceHelp}}"),
    numfield("cs-loan", "3. 앞선 근저당 채권최고액 합계", "loanText", "onLoan"),
    '  <sc-if value="{{isMulti}}" hint-placeholder-val="{{ true }}">',
    numfield("cs-prior", "4. 나보다 먼저 들어온 세입자 보증금 합계", "priorText", "onPrior"),
    '  </sc-if>',
    numfield("cs-dep", "{{depLabel}}", "depText", "onDep"),
    '  </div>', '',
    RESULT(20, cap=True), '',
    toggle("how", "계산 방법", how_html),
    toggle("why", "판단 근거", why_html)])
script = r'''class Component extends DCLogic {
  constructor(props) {
    super(props);
    var multi = String(props.kind ?? 'multi') === 'multi';
    this.state = multi ? { more: '', kind: 'multi', price: 70000, loan: 63000, prior: 42000, dep: 10000 }
                       : { more: '', kind: 'apt', price: 30000, loan: 6000, prior: 0, dep: 26000 };
  }
  renderVals() {
    var self = this;
    var s = this.state;
    var tone = this.props.tone ?? '#1F5A46';
''' + HELP + r'''
    var pct = function (r) { return (Math.round(r * 1000) / 10).toFixed(1) + '%'; };
    var multi = s.kind === 'multi';
    var house = Math.round(s.price * 1.4);
    var prior = multi ? s.prior : 0;
    var ahead = s.loan + prior;
    var ratio = house > 0 ? (ahead + s.dep) / house : 0;
    var sRatio = house > 0 ? s.loan / house : 0;
    var hfRatio = house > 0 ? ahead / (house * 0.9) : 0;
    var cap = Math.floor((house * 0.9 - ahead) / 100) * 100;
    var over = house === 0 || ratio > 0.9 || sRatio > 0.6;
    var caution = !over && ratio > 0.8;
    var lv = over ? 'over' : (caution ? 'caution' : 'ok');
    var FG = { ok: '#1F5A46', caution: '#8A5300', over: '#9E2B25' };
    var LABEL = { ok: 'HUG 보증 기준 안에 있습니다', caution: '기준 안이지만 여유가 적습니다', over: 'HUG 보증 가입 기준을 넘습니다' };
    var text = house === 0 ? '공시가격을 넣어 주십시오' : LABEL[lv];
    var line = house === 0 ? '' : '앞선 근저당' + (multi ? '과 먼저 들어온 세입자 보증금' : '') + '에 내 보증금을 더하면 주택가격의 ' + pct(ratio) + '입니다. 기준은 90%입니다.';
    var capLine;
    if (house === 0) capLine = '공시가격을 넣으시면 결과가 바로 계산됩니다.';
    else if (sRatio > 0.6) capLine = '앞선 근저당이 주택가격의 60%를 넘어, 보증금과 관계없이 HUG 보증 기준을 넘습니다.';
    else if (cap <= 0) capLine = (multi ? '앞선 빚' : '지금 등기된 대출') + '만으로 90% 기준에 닿아 있습니다.';
    else if (cap >= s.dep) capLine = '보증금을 ' + won(cap) + '까지 하셔도 90% 기준 안에 듭니다. 지금보다 ' + won(cap - s.dep) + ' 여유가 있습니다.';
    else capLine = '보증금을 ' + won(s.dep - cap) + ' 낮춰 ' + won(cap) + ' 이하로 하시면 90% 기준 안에 듭니다.';
    var kinds = [{ id: 'apt', label: '아파트·빌라·오피스텔' }, { id: 'multi', label: '다가구·원룸 건물' }].map(function (k) {
      var on = k.id === s.kind;
      return { label: k.label, pressed: on ? 'true' : 'false', bg: on ? '#E8EEF6' : '#FFFFFF', border: on ? tone : '#C5CDD8', weight: on ? '600' : '400',
        pick: function () { self.setState({ kind: k.id }); } };
    });
    var mark = function (ok) { return ok ? { color: '#1F5A46', weight: '600' } : { color: '#9E2B25', weight: '600' }; };
    var plain = { color: '#1D2A24', weight: '400' };
    var r = function (label, value, st) { st = st || plain; return { label: label, value: value, color: st.color, weight: st.weight }; };
    var howRows = [r('주택가격(공시가격 × 140%)', won(house)), r('90% 기준선', won(house * 0.9)), r('앞선 근저당', won(s.loan))];
    if (multi) howRows.push(r('먼저 들어온 세입자 보증금', won(prior)));
    howRows.push(r('내 보증금', won(s.dep)));
    howRows.push(r('모두 더한 금액 ÷ 주택가격(90% 이하)', house > 0 ? pct(ratio) : '-', house > 0 ? mark(ratio <= 0.9) : plain));
    howRows.push(r('앞선 근저당 ÷ 주택가격(60% 이하)', house > 0 ? pct(sRatio) : '-', house > 0 ? mark(sRatio <= 0.6) : plain));
    if (multi) howRows.push(r('HF 기준: 앞선 빚 ÷ 주택가액(80% 이하)', house > 0 ? pct(hfRatio) : '-', house > 0 ? mark(hfRatio <= 0.8) : plain));
    return {
''' + ACC + r'''
      tone: tone, kinds: kinds, isMulti: multi, isApt: !multi,
      priceLabel: multi ? '2. 개별주택가격(건물 전체)' : '2. 공시가격(오피스텔은 기준시가)',
      priceHelp: multi ? '부동산공시가격 알리미에서 확인하실 수 있습니다.' : '부동산공시가격 알리미에서, 오피스텔 기준시가는 국세청 홈택스에서 확인하실 수 있습니다.',
      depLabel: multi ? '5. 내 보증금' : '4. 내 보증금',
      priceText: comma(s.price), loanText: comma(s.loan), priorText: comma(s.prior), depText: comma(s.dep),
      resultLabel: '보증보험(전세보증금반환보증) 가입 기준', resultText: text, resultLine: line, capLine: capLine, resultColor: house === 0 ? '#8A5300' : FG[lv],
      howRows: howRows,
      onPrice: function (e) { self.setState({ price: num(e) }); },
      onLoan: function (e) { self.setState({ loan: num(e) }); },
      onPrior: function (e) { self.setState({ prior: num(e) }); },
      onDep: function (e) { self.setState({ dep: num(e) }); }
    };
  }
}'''
rows_max = [("주택가격(공시가격 × 140%)", "9억 8,000만 원"), ("90% 기준선", "8억 8,200만 원"), ("앞선 근저당", "6억 3,000만 원"),
            ("먼저 들어온 세입자 보증금", "4억 2,000만 원"), ("내 보증금", "1억 원"), ("모두 더한 금액 ÷ 주택가격(90% 이하)", "117.3%"),
            ("앞선 근저당 ÷ 주택가격(60% 이하)", "64.3%"), ("HF 기준: 앞선 빚 ÷ 주택가액(80% 이하)", "119.0%")]
hs = h_total([
    h_head(S_TITLE, S_LEAD),
    20.3 + 8 + 44,
    h_stack([h_num("2. 개별주택가격(건물 전체)"), h_help("부동산공시가격 알리미에서, 오피스텔 기준시가는 국세청 홈택스에서 확인하실 수 있습니다."),
             h_num("3. 앞선 근저당 채권최고액 합계"), h_num("4. 나보다 먼저 들어온 세입자 보증금 합계"), h_num("5. 내 보증금")], 10),
    h_result(20, "HUG 보증 가입 기준을 넘습니다", "앞선 근저당과 먼저 들어온 세입자 보증금에 내 보증금을 더하면 주택가격의 117.3%입니다. 기준은 90%입니다.",
             "보증금을 1억 2,000만 원 낮춰 1억 8,200만 원 이하로 하시면 90% 기준 안에 듭니다."),
    max(h_toggle([h_rows(rows_max)] + [h_item(*x) for x in s_how]),
        h_toggle([h_intro("법 조문이 아니라 실제 판례에서 가져온 내용입니다.")] + [h_item(a, b, c, "출처") for a, b, c in s_multi] + [44, 44]),
        h_toggle([h_intro("법 조문이 아니라 실제 사례에서 가져온 내용입니다.")] + [h_item(a, b, c, "출처") for a, b, c in s_apt] + [h_intro(S_APT_NOTE), 44, 44])),
    45])
HEIGHTS["CalcSenior"] = rnd(hs)
open(D + "CalcSenior.dc.html", "w", encoding="utf-8").write(page("계산기. 선순위 보증금", "cs", S_TITLE, S_LEAD, body, script,
    '{"tone":{"editor":"color","default":"#1F5A46"},"kind":{"editor":"enum","options":["multi","apt"],"default":"multi"},"$preview":{"width":320,"height":%d}}' % HEIGHTS["CalcSenior"]))

# =====================================================================
# 3. 월세 세액공제 (카드 38·39)
# =====================================================================
t_how = [
    ("계산", "그해 낸 월세와 한도 가운데 적은 금액에 공제율을 곱합니다. 2026년분은 한도 1,000만 원이고, 총급여 5,500만 원 이하는 17%, 8천만 원 이하는 15%입니다.", "조세특례제한법 제95조의2"),
    ("연도별 기준", "2021년분: 한도 750만 원, 총급여 7천만 원 이하, 공제율 10%(5,500만 원 이하 12%). 2022~2023년분: 한도 750만 원, 총급여 7천만 원 이하, 15%(5,500만 원 이하 17%). 2024년분부터: 한도 1,000만 원, 총급여 8천만 원 이하, 15%(5,500만 원 이하 17%).", "조세특례제한법 제95조의2(연도별 개정)"),
    ("받을 수 있는 사람", "그해 12월 31일에 집이 없는 세대의 세대주(요건을 갖춘 세대원 포함)이고, 국민주택규모(85㎡) 이하이거나 기준시가 4억 원(2022년분까지는 3억 원) 이하인 집에 계약서 주소로 전입해 살아야 합니다. 다른 소득이 있으면 종합소득금액 기준(2024년분부터 7천만 원 이하, 17%는 4,500만 원 이하)도 함께 봅니다.", "조세특례제한법 제95조의2, 같은 법 시행령 제95조"),
    ("돌려받는 한도", "세액공제는 그해 결정세액 안에서만 돌려받습니다. 결과는 소득세 기준이고, 지방소득세는 그 10%만큼 함께 줄어듭니다.", "소득세법, 지방세법"),
    ("놓친 해", "연말정산만 한 근로자는 연말정산 세액 납부기한(다음 해 3월 10일)부터 5년 안에 경정청구할 수 있습니다. 5월에 종합소득세 신고를 했다면 신고기한(5월 31일)부터 5년입니다. 2026년 11월 현재 2021~2025년분을 청구할 수 있고, 2021년분은 2027년 3월 10일까지입니다.", "국세기본법 제45조의2 제1항·제5항"),
    ("바뀔 수 있는 기준", "재정경제부가 2026년 8월 3일 발표한 세제개편안이 국회를 통과하면, 2027년 1월 1일 이후 내는 월세부터 한도가 1,200만 원으로 늘고, 34세 이하 청년은 총급여 8천만 원 이하라면 한시적으로 17%를 적용받습니다.", "재정경제부 2026년 세제개편안"),
]
t_base = ("처음 값", "총급여 4,500만 원은 2024년 귀속 직장인 1인당 평균 급여(국세청 자료)이고, 월세 71만 원은 2026년 9월 서울 연립·다세대 원룸의 평균 월세(보증금 1천만 원 기준)입니다.", "세계일보 2026.2.19 보도, 아이뉴스24 2026.10.22 보도(다방 9월 다방여지도)")
t_c27 = ("가족 계좌로 낸 월세", "상담사례 C27에서 계약은 남편 명의, 월세는 아내 계좌에서 보낸 경우에도 실제로 근로자가 낸 돈임을 보여 주면 공제받을 수 있고, 집주인 동의는 필요 없다고 답했습니다.", "비즈니스워치 2022.12.29 보도(국세청 문답)")
t_c28 = ("연말정산 때 빠뜨렸다면", "상담사례 C28에서 5월 종합소득세 신고 때 직접 넣거나, 그 뒤에는 경정청구로 받을 수 있다고 답했습니다. 임대차계약서 사본, 주민등록등본, 이체 내역을 함께 냅니다.", "비즈니스워치 2022.12.29 보도(국세청 문답)")
T_PAYHELP = "총급여는 연봉에서 식대 같은 비과세 소득을 뺀 금액입니다."
how_html = [item(*x) for x in t_how]
why_html = [INTRO("법 조문이 아니라 실제 사례와 통계에서 가져온 내용입니다."), item(*t_base, pre="출처"),
            only("isYear", [item(*t_c27, pre="출처")]), only("missed", [item(*t_c28, pre="출처")], ph=False),
            LINK(URL("C27"), "국세청 문답 기사 원문 보기")]
yearlist = '''    <div style="display: flex; flex-direction: column; gap: 6px">
      <span id="ct-years" style="font-size: 13.5px; font-weight: 600">3. 빠뜨린 연도</span>
      <div role="group" aria-labelledby="ct-years" style="display: flex; flex-direction: column; gap: 6px">
        <sc-for list="{{yearRows}}" as="y" hint-placeholder-count="5">
          <button type="button" aria-pressed="{{y.pressed}}" onClick="{{y.pick}}" style="text-align: left; font: inherit; font-size: 14px; min-height: 48px; padding: 10px 12px; border-radius: 8px; border: 1px solid #C5CDD8; background: #FFFFFF; color: #1D2A24; display: flex; align-items: center; gap: 10px">
            <span style="width: 20px; height: 20px; border-radius: 4px; border: 1.6px solid {{y.border}}; background: {{y.bg}}; flex-shrink: 0; box-sizing: border-box"></span>
            <span style="flex: 1; display: flex; flex-direction: column; gap: 2px"><span>{{y.label}}</span><span style="font-size: 12px; color: #55605A">{{y.until}}</span></span>
            <span style="font-size: 13.5px; color: #3C4842; text-align: right">{{y.amt}}</span>
          </button>
        </sc-for>
      </div>
    </div>'''
body = '\n'.join([
    '  <div style="display: flex; flex-direction: column; gap: 10px">',
    numfield("ct-pay", "1. 총급여(1년, 세전)", "payText", "onPay"),
    HELPTXT(T_PAYHELP),
    numfield("ct-rent", "2. 한 달 월세", "rentText", "onRent"),
    '  <sc-if value="{{isYear}}" hint-placeholder-val="{{ true }}">',
    numfield("ct-months", "3. 2026년에 낸 달 수", "monthsText", "onMonths", unit="개월"),
    '  </sc-if>',
    '  <sc-if value="{{missed}}" hint-placeholder-val="{{ false }}">',
    yearlist,
    '  </sc-if>',
    '  </div>', '',
    RESULT(28), '',
    toggle("how", "계산 방법", how_html),
    toggle("why", "판단 근거", why_html)])
script = r'''class Component extends DCLogic {
  constructor(props) {
    super(props);
    this.state = { more: '', pay: 4500, rent: 71, months: 12, y2021: false, y2022: false, y2023: false, y2024: true, y2025: true };
  }
  renderVals() {
    var self = this;
    var s = this.state;
    var tone = this.props.tone ?? '#6B5417';
    var missed = String(this.props.mode ?? 'year') === 'missed';
''' + HELP + r'''
    // 연도: [한도, 총급여 상한, 5,500만 원 이하 공제율, 그 위 공제율]
    var R = { 2021: [750, 7000, 0.12, 0.10], 2022: [750, 7000, 0.17, 0.15], 2023: [750, 7000, 0.17, 0.15], 2024: [1000, 8000, 0.17, 0.15], 2025: [1000, 8000, 0.17, 0.15], 2026: [1000, 8000, 0.17, 0.15] };
    var UNTIL = { 2021: '2027년 3월 10일까지', 2022: '2028년 3월 10일까지', 2023: '2029년 3월 10일까지', 2024: '2030년 3월 10일까지', 2025: '2031년 3월 10일까지' };
    var credit = function (y, months) {
      var r = R[y];
      if (s.pay <= 0 || s.pay > r[1]) return { ok: false, base: 0, rate: 0, v: 0 };
      var base = Math.min(s.rent * months, r[0]);
      var rate = s.pay <= 5500 ? r[2] : r[3];
      return { ok: true, base: base, rate: rate, v: base * rate };
    };
    var text, line, color = tone;
    var yearRows = [];
    var months = Math.min(12, Math.max(0, s.months));
    if (!missed) {
      var c = credit(2026, months);
      if (c.ok) {
        text = '약 ' + won(c.v);
        line = '낸 월세 ' + won(s.rent * months) + ' 가운데 ' + won(c.base) + '에 ' + Math.round(c.rate * 100) + '%를 적용했습니다. 지방소득세까지 합치면 약 ' + won(c.v * 1.1) + '입니다.';
      } else {
        color = '#9E2B25';
        text = s.pay > 0 ? '대상이 아닙니다' : '총급여를 넣어 주십시오';
        line = s.pay > 0 ? '2026년분은 총급여 8천만 원을 넘으면 받을 수 없습니다.' : '총급여를 넣으시면 결과가 바로 계산됩니다.';
      }
    } else {
      var sum = 0, n = 0;
      [2021, 2022, 2023, 2024, 2025].forEach(function (y) {
        var on = !!s['y' + y];
        var c = credit(y, 12);
        if (on && c.ok) { sum += c.v; n += 1; }
        yearRows.push({
          label: y + '년분', until: UNTIL[y], amt: c.ok ? won(c.v) : '대상 아님', pressed: on ? 'true' : 'false',
          bg: on ? tone : '#FFFFFF', border: on ? tone : '#8D97A6',
          pick: function () { var o = {}; o['y' + y] = !on; self.setState(o); }
        });
      });
      text = '약 ' + won(sum);
      line = n > 0 ? '고른 연도 가운데 받을 수 있는 ' + n + '개 연도를 더했습니다. 해마다 급여와 월세가 같다고 보고 셌고, 지방소득세까지 합치면 약 ' + won(sum * 1.1) + '입니다.' : '돌려받을 연도를 골라 주십시오.';
      if (n === 0) color = '#8A5300';
    }
    return {
''' + ACC + r'''
      tone: tone, missed: missed, isYear: !missed,
      payText: comma(s.pay), rentText: comma(s.rent), monthsText: comma(s.months), yearRows: yearRows,
      resultLabel: missed ? '돌려받을 수 있는 금액(소득세)' : '공제받을 금액(소득세)', resultText: text, resultLine: line, resultColor: color,
      onPay: function (e) { self.setState({ pay: num(e) }); },
      onRent: function (e) { self.setState({ rent: num(e) }); },
      onMonths: function (e) { self.setState({ months: num(e) }); }
    };
  }
}'''
def h_rent(missed):
    why = [h_intro("법 조문이 아니라 실제 사례와 통계에서 가져온 내용입니다."), h_item(*t_base, pre="출처"),
           h_item(*(t_c28 if missed else t_c27), pre="출처"), 44]
    inputs = [h_num("1. 총급여(1년, 세전)"), h_help(T_PAYHELP), h_num("2. 한 달 월세"),
              (20.3 + 6 + h_stack([62] * 5, 6)) if missed else h_num("3. 2026년에 낸 달 수")]
    line = ("고른 연도 가운데 받을 수 있는 2개 연도를 더했습니다. 해마다 급여와 월세가 같다고 보고 셌고, 지방소득세까지 합치면 약 318만 6,500원입니다."
            if missed else "낸 월세 852만 원 가운데 852만 원에 17%를 적용했습니다. 지방소득세까지 합치면 약 159만 3,200원입니다.")
    return rnd(h_total([h_head("올해 월세 세액공제", "연말정산 때 빠뜨린 해의 월세 공제는 경정청구로 돌려받을 수 있습니다."), h_stack(inputs, 10),
                        h_result(28, "약 289만 6,800원", line),
                        max(h_toggle([h_item(*x) for x in t_how]), h_toggle(why)), 45]))
HEIGHTS["CalcRentTax-year"] = h_rent(False)
HEIGHTS["CalcRentTax-missed"] = h_rent(True)
head_hole = "{{title}}"
lead_hole = "{{lead}}"
script = script.replace("      tone: tone, missed: missed, isYear: !missed,",
    "      tone: tone, missed: missed, isYear: !missed,\n      title: missed ? '놓친 월세 세액공제 돌려받기' : '올해 월세 세액공제',\n      lead: missed ? '연말정산 때 빠뜨린 해의 월세 공제는 경정청구로 돌려받을 수 있습니다.' : '2026년에 낸 월세로 내년 초 연말정산에서 돌려받을 금액입니다.',")
open(D + "CalcRentTax.dc.html", "w", encoding="utf-8").write(page("계산기. 월세 세액공제", "ct", head_hole, lead_hole, body, script,
    '{"tone":{"editor":"color","default":"#6B5417"},"mode":{"editor":"enum","options":["year","missed"],"default":"year"},"$preview":{"width":320,"height":%d}}' % HEIGHTS["CalcRentTax-year"]))

json.dump(HEIGHTS, open(os.path.join(G, "heights2.json"), "w"), ensure_ascii=False, indent=1)
print(HEIGHTS)
