"""Apply CRYPTO PRO blue branding and a live performance overview to the generated dashboard."""
import json
from pathlib import Path

page_path = Path("latest_report.html")
history_path = Path("trade_history.json")
if not page_path.exists():
    raise SystemExit("ERROR: latest_report.html was not generated.")

page = page_path.read_text(encoding="utf-8")
try:
    history = json.loads(history_path.read_text(encoding="utf-8")) if history_path.exists() else {}
except (OSError, json.JSONDecodeError):
    history = {}

history_json = json.dumps(history, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
styles = r"""
:root{color-scheme:dark}
body{background:radial-gradient(ellipse at 50% -20%,#17365f 0,#0b1426 42%,#07101e 100%)!important}
.pro-brand{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:18px 20px;margin:0 0 14px;border:1px solid #315783;border-radius:18px;background:linear-gradient(120deg,#102847,#173d68 55%,#10243e);box-shadow:0 18px 42px rgba(0,0,0,.3),inset 0 1px rgba(191,219,254,.16)}
.pro-brand-main{display:flex;align-items:center;gap:13px}
.pro-logo{width:46px;height:46px;display:grid;place-items:center;border-radius:14px;background:linear-gradient(145deg,#38bdf8,#2563eb);color:white;font-size:24px;font-weight:900;box-shadow:0 8px 22px rgba(37,99,235,.35)}
.pro-brand h1{margin:0;color:#f8fbff;font-size:22px;letter-spacing:.8px}
.pro-brand small{display:block;margin-top:5px;color:#9fc5ee;font-size:11px;letter-spacing:1.4px}
.pro-live{padding:7px 11px;border:1px solid #1d8b78;border-radius:99px;color:#6ee7c2;background:rgba(5,150,105,.13);font-size:11px;font-weight:800;white-space:nowrap}
.pro-overview{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin:14px 0}
.pro-stat{min-width:0;padding:14px;border:1px solid #29486c;border-radius:14px;background:linear-gradient(145deg,rgba(24,52,85,.96),rgba(15,31,53,.96));box-shadow:0 10px 24px rgba(0,0,0,.2),inset 0 1px rgba(191,219,254,.06)}
.pro-stat small{display:block;color:#9bb8d8;font-size:11px;margin-bottom:9px}
.pro-stat strong{display:block;color:#f1f7ff;font-size:23px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.pro-stat em{display:block;color:#7fb8ee;font-size:10px;font-style:normal;margin-top:5px}
.pro-performance{padding:16px;margin:14px 0;border:1px solid #29486c;border-radius:15px;background:linear-gradient(145deg,#112743,#0d1d32);box-shadow:0 12px 28px rgba(0,0,0,.2)}
.pro-performance h3{margin:0 0 14px;color:#dbeafe;font-size:14px}
.pro-bar-row{display:grid;grid-template-columns:76px 1fr 54px;gap:10px;align-items:center;margin:10px 0;color:#b8cce3;font-size:12px}
.pro-bar{height:9px;border-radius:99px;overflow:hidden;background:#243b59}
.pro-bar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#2563eb,#38bdf8)}
.pro-bar-row b{color:#e5f2ff;text-align:left;font-variant-numeric:tabular-nums}
.panel{border-color:#29486c!important;background:linear-gradient(145deg,rgba(18,38,64,.98),rgba(12,25,44,.98))!important}
select{border-color:#3b6594!important;background:#102b4a!important}
.table-wrap{border-color:#3285c8!important;box-shadow:0 0 0 1px rgba(59,130,246,.25),0 16px 38px rgba(0,0,0,.28)!important}
thead th{background:linear-gradient(120deg,#173b66,#1e5684,#173b66)!important;border-bottom-color:#38bdf8!important}
#chart{min-height:340px}
@media(max-width:900px){.pro-overview{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:520px){.pro-overview{grid-template-columns:repeat(2,minmax(0,1fr))}.pro-brand{padding:14px}.pro-brand h1{font-size:18px}.pro-logo{width:40px;height:40px}}

/* CRYPTO PRO Blue Edition — high contrast, readable typography */
body{color:#f1f7ff!important}
.muted,.table-note,.pro-stat small{color:#c5d9ef!important}
.pro-stat strong{color:#ffffff!important;text-shadow:0 1px 8px rgba(56,189,248,.12)}
.pro-stat em{color:#a9d5ff!important}
.panel,.panel p,.panel label,.panel b{color:#eaf4ff}
.pro-performance h3{color:#fbbf24!important;font-weight:800}
.pro-bar-row{color:#d7e8fa!important}
.pro-bar-row b{color:#ffffff!important}
thead th{color:#ffffff!important;text-shadow:0 1px 5px rgba(0,0,0,.45)}
tbody td{color:#f1f7ff!important}
.coin{color:#ffffff!important}
.long,.buy,.strong{color:#6ee7b7!important}
.short,.sell{color:#fda4af!important}
.warning{color:#fcd34d!important}
select{color:#f8fbff!important}
"""
brand = """
<div class="pro-brand">
  <div class="pro-brand-main"><div class="pro-logo">⌁</div><div><h1>CRYPTO PRO</h1><small>XT FUTURES • INTELLIGENT MARKET TERMINAL</small></div></div>
  <div class="pro-live">● SYSTEM ONLINE</div>
</div>
<section class="pro-overview" id="pro-overview" aria-label="نمای کلی عملکرد"></section>
<section class="pro-performance" id="pro-performance">
  <h3>عملکرد اهداف در تاریخچه معاملات</h3>
  <div id="pro-bars"></div>
</section>
"""
if ".pro-brand{" not in page:
    page = page.replace("</style>", styles + "\n</style>", 1)
if 'id="pro-overview"' not in page:
    page = page.replace("<main>", "<main>\n" + brand, 1)
page = page.replace("<title>داشبورد فیوچرز XT</title>", "<title>CRYPTO PRO | Futures Terminal</title>")
page = page.replace("<h1>داشبورد تحلیل فیوچرز XT</h1>", "<h1>تحلیل بازار و سیگنال‌ها</h1>")
page = page.replace("بازار: قرارداد دائمی خطی USDT-M | تایم‌فریم: '+(data[0]?.timeframe||'15m')+' | فقط کندل‌های بسته‌شده",
                    "بازار: قرارداد دائمی خطی USDT-M | تایم‌فریم: ۱۵ دقیقه | فقط کندل‌های بسته‌شده")
inject = r"""
const history=__HISTORY__;
const historyRows=Object.values(history||{});
const resolvedRows=historyRows.filter(x=>['STOP','COMPLETED'].includes(String(x.status||'').toUpperCase()));
const countHits=n=>historyRows.filter(x=>Boolean(x['tp'+n+'_hit'])).length;
const pct=(n,d)=>d?Math.round(n/d*100):0;
const proStats=[
 ['کل سیگنال‌های ثبت‌شده',historyRows.length,'تاریخچه معاملات'],
 ['در حال پیگیری',historyRows.filter(x=>x.status==='OPEN').length,'معاملات باز'],
 ['تکمیل سه هدف',historyRows.filter(x=>x.status==='COMPLETED').length,'هر سه هدف لمس شده'],
 ['برخورد به استاپ',historyRows.filter(x=>x.status==='STOP').length,'معاملات متوقف‌شده'],
 ['هدف اول',pct(countHits(1),resolvedRows.length)+'%','از معاملات تعیین‌تکلیف‌شده'],
 ['فرصت‌های اسکن فعلی',data.length,'در آخرین اسکن']
];
const overview=document.getElementById('pro-overview');
if(overview) overview.innerHTML=proStats.map((x,i)=>'<div class="pro-stat"><small>'+x[0]+'</small><strong>'+x[1]+'</strong><em>'+x[2]+'</em></div>').join('');
const bars=document.getElementById('pro-bars');
if(bars) bars.innerHTML=[1,2,3].map(n=>{const value=pct(countHits(n),resolvedRows.length);return '<div class="pro-bar-row"><span>هدف '+n+'</span><div class="pro-bar"><i style="width:'+value+'%"></i></div><b>'+value+'%</b></div>';}).join('')+
'<div class="pro-bar-row"><span>استاپ</span><div class="pro-bar"><i style="width:'+pct(historyRows.filter(x=>x.status==="STOP").length,historyRows.length)+'%;background:linear-gradient(90deg,#b91c1c,#fb7185)"></i></div><b>'+pct(historyRows.filter(x=>x.status==="STOP").length,historyRows.length)+'%</b></div>';
"""
if "const history=__HISTORY__;" not in page:
    page = page.replace("const data=__DATA__;", "const data=__DATA__;\n" + inject.replace("__HISTORY__", history_json), 1)
page_path.write_text(page, encoding="utf-8")
print("CRYPTO PRO branding applied; performance overview and target-hit chart added.")
