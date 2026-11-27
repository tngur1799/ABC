import json, sys
import os
G = os.path.dirname(os.path.abspath(__file__))  # 이 프로그램이 있는 gen 폴더
D = os.path.join(os.path.dirname(G), "design", "project") + "/"  # 시안 파일 폴더(gen 옆의 design/project)
sys.path.insert(0, G)
from data import CARDS, BESPOKE
P = D + "canvas.json"
c = json.load(open(P, encoding="utf-8"))
B = c["boards"]
H3 = json.load(open(os.path.join(G, "heights3.json")))
NEW = [("CalcGuarantee", "계산기 부품. 전세보증료 지원", H3["CalcGuarantee"]), ("CalcArrears", "계산기 부품. 월세 연체", H3["CalcArrears"]),
       ("CalcLeaseReg", "계산기 부품. 임차권등기 비용", H3["CalcLeaseReg"]), ("CalcYouth", "계산기 부품. 청년월세 자격", H3["CalcYouth"]),
       ("CalcBenefit", "계산기 부품. 주거급여", H3["CalcBenefit"]), ("CalcLoan", "계산기 부품. 버팀목 전세대출", H3["CalcLoan"]),
       ("CalcFraud", "계산기 부품. 전세사기 피해자", H3["CalcFraud-check"]), ("CheckDocs", "점검표 부품. 서류 확인", H3["CheckDocs-trust"])]
for i, (name, title, h) in enumerate(NEW):
    key = name + ".dc.html"
    B[key] = {"h": h, "is_interactive": True, "radius": 12, "title": title, "w": 320, "x": 5470 + 400 * i, "y": 3450}
    if key not in c["order"]: c["order"].append(key)
right = max(b["x"] + b["w"] for k, b in B.items() if b["y"] == 3450 and k.startswith(("Calc", "Check")) and k != "Calc.dc.html")
c["notes"]["calcParts"]["text"] = "계산기·점검표 부품 %d종" % sum(1 for k, b in B.items() if b["y"] == 3450 and k.startswith(("Calc", "Check")) and k != "Calc.dc.html")
c["notes"]["calcParts"]["maxW"] = right - 2270
# 카드 줄 다시 놓기
HJ = json.load(open(os.path.join(G, "heights.json"), encoding="utf-8"))
NOTE = {"계약 전": "cardsPre", "계약할 때": "cardsSign", "살면서": "cardsLive", "이사·계약 끝": "cardsEnd", "문제가 생겼을 때": "cardsTrouble", "지원·혜택": "cardsSupport"}
y = 7650
for g in ["계약 전", "계약할 때", "살면서", "이사·계약 끝", "문제가 생겼을 때", "지원·혜택"]:
    cards = [cd for cd in CARDS if cd[1] == g and cd[0] not in BESPOKE]
    note = c["notes"][NOTE[g]]
    note["y"] = y; note["text"] = "%s 권리 카드 %d장" % (g, len(cards)); note["maxW"] = (min(9, len(cards)) - 1) * 470 + 390
    ry = y + 250
    for r in range(0, len(cards), 9):
        row = cards[r:r + 9]
        hs = []
        for col, cd in enumerate(row):
            key = "Card%02d.dc.html" % cd[0]
            h = HJ[key][0]
            b = B[key]; b["x"] = col * 470; b["y"] = ry; b["h"] = h; hs.append(h)
        last = ry; mh = max(hs)
        ry += mh + 120
    y = last + mh + 250
# 겹침 검사
boxes = [(k, b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"], b.get("page")) for k, b in B.items()]
bad = [(a[0], d[0]) for i, a in enumerate(boxes) for d in boxes[i + 1:] if a[5] == d[5] and a[1] < d[3] and d[1] < a[3] and a[2] < d[4] and d[2] < a[4]]
print("overlaps:", bad)
json.dump(c, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k in sorted(c["notes"], key=lambda k: c["notes"][k]["y"]): print(k, c["notes"][k])
