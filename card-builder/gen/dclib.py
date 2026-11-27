import math, json, sys
import os
G = os.path.dirname(os.path.abspath(__file__))  # 이 프로그램이 있는 gen 폴더
D = os.path.join(os.path.dirname(G), "design", "project") + "/"  # 시안 파일 폴더(gen 옆의 design/project)
sys.path.insert(0, G)
import data

CASE = {c[0]: c for c in data.CASES}
URL = lambda cid: CASE[cid][9].replace("&", "&amp;")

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

