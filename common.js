// 부동산 계약 계산기 공통 도구
{
  // 만 원 단위 숫자를 "2억 5,000만 원"으로
  window.won = function (manwon) {
    const v = Math.round(manwon);
    if (v === 0) return "0원";
    const sign = v < 0 ? "-" : "";
    const a = Math.abs(v);
    const eok = Math.floor(a / 10000);
    const man = a % 10000;
    let s = "";
    if (eok) s += eok.toLocaleString("ko-KR") + "억";
    if (man) s += (s ? " " : "") + man.toLocaleString("ko-KR") + "만";
    return sign + s + " 원";
  };
  // 원 단위 숫자를 "1,234,000원"으로
  window.wonExact = function (w) { return Math.round(w).toLocaleString("ko-KR") + "원"; };
  window.pct = function (x) {
    return (Math.round(x * 10000) / 100).toLocaleString("ko-KR", { maximumFractionDigits: 2 }) + "%";
  };
  window.digits = function (el) {
    const v = (el && el.value || "").replace(/[^0-9]/g, "");
    return v ? Number(v) : 0;
  };
  // 금액 칸: 입력하는 동안 쉼표를 넣고, 아래에 "2억 5,000만 원"을 보여 줘요
  window.bindMoneyInputs = function (root) {
    root.addEventListener("input", (e) => {
      const t = e.target;
      if (!t.matches || !t.matches("input[data-money]")) return;
      const d = t.value.replace(/[^0-9]/g, "");
      t.value = d ? Number(d).toLocaleString("ko-KR") : "";
      const out = root.querySelector(`.readout[data-for="${t.name}"]`);
      if (out) out.textContent = d ? won(Number(d)) : "";
    });
  };
  window.setMoney = function (input, manwon) {
    input.value = manwon ? Number(manwon).toLocaleString("ko-KR") : "";
    input.dispatchEvent(new Event("input", { bubbles: true }));
  };
  // 날짜 도우미 (현지 날짜 기준)
  window.parseDate = function (s) { if (!s) return null; const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d); };
  window.addDays = function (dt, n) { const r = new Date(dt); r.setDate(r.getDate() + n); return r; };
  window.addMonths = function (dt, n) {
    const r = new Date(dt.getFullYear(), dt.getMonth() + n, 1);
    const last = new Date(r.getFullYear(), r.getMonth() + 1, 0).getDate();
    r.setDate(Math.min(dt.getDate(), last));
    return r;
  };
  window.fmtDate = function (dt) {
    const w = "일월화수목금토"[dt.getDay()];
    return `${dt.getFullYear()}년 ${dt.getMonth() + 1}월 ${dt.getDate()}일 (${w})`;
  };
}
