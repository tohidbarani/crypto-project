"""Apply CRYPTO PRO Blue Edition branding and accurate paper-trade statistics."""
import json
from pathlib import Path

page_path = Path("latest_report.html")
history_path = Path("trade_history.json")
if not page_path.exists():
    raise SystemExit("ERROR: latest_report.html was not generated.")

page = page_path.read_text(encoding="utf-8")
try:
    history = json.loads(history_path.read_text(encoding="utf-8")) if history_path.exists() else {}
    if not isinstance(history, dict):
        history = {}
except (OSError, json.JSONDecodeError):
    history = {}

history_json = json.dumps(history, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
styles = r"""
:root{color-scheme:dark}
body{background:radial-gradient(ellipse at 50% -20%,#17365f 0,#0b1426 42%,#07101e 100%)!important;color:#f1f7ff!important}
.pro-brand{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:18px 20px;margin:0 0 14px;border:1px solid #315783;border-radius:18px;background:linear-gradient(120deg,#102847,#173d68 55%,#10243e);box-shadow:0 18px 42px rgba(0,0,0,.3),inset 0 1px rgba(191,219,254,.16)}
.pro-brand-main{display:flex;align-items:center;gap:13px}
.pro-logo{width:46px;height:46px;display:grid;place-items:center;border-radius:14px;background:linear-gradient(145deg,#38bdf8,#2563eb);color:white;font-size:24px;font-weight:900;box-shadow:0 8px 22px rgba(37,99,235,.35)}
.pro-brand h1{margin:0;color:#f8fbff;font-size:22px;letter-spacing:.8px}
.pro-brand small{display:block;margin-top:5px;color:#b8d8f8;font-size:11px;letter-spacing:1.2px}
.pro-live{padding:7px 11px;border:1px solid #1d8b78;border-radius:99px;color:#6ee7c2;background:rgba(5,150,105,.13);font-size:11px;font-weight:800;white-space:nowrap}
.pro-section-title{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:18px 2px 10px;color:#dbeafe;font-weight:900}
.pro-overview{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin:12px 0}
.pro-stat{min-width:0;padding:14px;border:1px solid #29486c;border-radius:14px;background:linear-gradient(145deg,rgba(24,52,85,.96),rgba(15,31,53,.96));box-shadow:0 10px 24px rgba(0,0,0,.2),inset 0 1px rgba(191,219,254,.06)}
.pro-stat small{display:block;color:#c5d9ef;font-size:11px;margin-bottom:9px}
.pro-stat strong{display:block;color:#fff;font-size:23px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.pro-stat em{display:block;color:#a9d5ff;font-size:10px;font-style:normal;margin-top:5px}
.pro-stat.good strong{color:#6ee7b7}.pro-stat.bad strong{color:#fda4af}.pro-stat.info strong{color:#7dd3fc}
.pro-performance{padding:16px;margin:14px 0;border:1px solid #29486c;border-radius:15px;background:linear-gradient(145deg,#112743,#0d1d32);box-shadow:0 12px 28px rgba(0,0,0,.2)}
.pro-performance h3{margin:0 0 8px;color:#fbbf24;font-size:14px}
.pro-note{color:#b8cce3;font-size:11px;line-height:1.8;margin-bottom:12px}
.pro-bar-row{display:grid;grid-template-columns:88px 1fr 54px;gap:10px;align-items:center;margin:11px 0;color:#d7e8fa;font-size:12px}
.pro-bar{height:10px;border-radius:99px;overflow:hidden;background:#243b59}
.pro-bar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#2563eb,#38bdf8)}
.pro-bar i.stop{background:linear-gradient(90deg,#b91c1c,#fb7185)}
.pro-bar-row b{color:#fff;text-align:left;font-variant-numeric:tabular-nums}
.panel{border-color:#29486c!important;background:linear-gradient(145deg,rgba(18,38,64,.98),rgba(12,25,44,.98))!important;color:#eaf4ff}
select{border-color:#3b6594!important;background:#102b4a!important;color:#f8fbff!important}
.table-wrap{border-color:#3285c8!important;box-shadow:0 0 0 1px rgba(59,130,246,.25),0 16px 38px rgba(0,0,0,.28)!important}
thead th{background:linear-gradient(120deg,#173b66,#1e5684,#173b66)!important;border-bottom-color:#38bdf8!important;color:#fff!important}
tbody td{color:#f1f7ff!important}
.pro-performance h3{color:#fbbf24!important;font-weight:800}
.muted,.table-note{color:#c5d9ef!important}
#chart{min-height:340px}
@media(max-width:900px){.pro-overview{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:520px){.pro-overview{grid-template-columns:repeat(2,minmax(0,1fr))}.pro-brand{padding:14px}.pro-brand h1{font-size:18px}.pro-logo{width:40px;height:40px}.pro-stat{padding:11px}.pro-stat strong{font-size:20px}.pro-bar-row{grid-template-columns:70px 1fr 48px}}
/* Telegram Mini App layout */
body.telegram-miniapp{padding-bottom:var(--tg-safe-area-inset-bottom,0px)!important}
body.telegram-miniapp main{max-width:1180px;padding:calc(10px + var(--tg-content-safe-area-inset-top,0px)) 10px 24px}
body.telegram-miniapp .pro-brand{margin-top:4px}
body.telegram-miniapp #chart{height:min(58vh,430px);min-height:300px}
@media(max-width:520px){body.telegram-miniapp #chart{height:330px;min-height:280px}body.telegram-miniapp .panel{padding:11px}}

"""
brand = """
<div class="pro-brand">
  <div class="pro-brand-main"><div class="pro-logo">⌁</div><div><h1>CRYPTO PRO</h1><small>XT FUTURES • INTELLIGENT MARKET TERMINAL</small></div></div>
  <div class="pro-live">● SYSTEM ONLINE</div>
</div>
<div class="pro-section-title"><span>نمای کلی عملکرد ربات</span><span class="muted">Paper Trading</span></div>
<section class="pro-overview" id="pro-overview" aria-label="نمای کلی عملکرد"></section>
<section class="pro-performance" id="pro-performance">
  <h3>نرخ برخورد به اهداف و استاپ</h3>
  <div class="pro-note">درصد اهداف فقط از معاملات تعیین‌تکلیف‌شده محاسبه می‌شود؛ معاملات باز در مخرج این نرخ نیستند.</div>
  <div id="pro-bars"></div>
</section>
"""
if "</style>" not in page:
    raise SystemExit("ERROR: report stylesheet marker not found.")
if ".pro-brand{" not in page:
    page = page.replace("</style>", styles + "\n</style>", 1)
if 'id="pro-overview"' not in page:
    if "<main>" not in page:
        raise SystemExit("ERROR: report main container marker not found.")
    page = page.replace("<main>", "<main>\n" + brand, 1)
if "telegram.org/js/telegram-web-app.js" not in page:
    page = page.replace("</head>", '<script src="https://telegram.org/js/telegram-web-app.js"></script>\n</head>', 1)
page = page.replace("<title>داشبورد فیوچرز XT</title>", "<title>CRYPTO PRO | Futures Terminal</title>")
page = page.replace("<h1>داشبورد تحلیل فیوچرز XT</h1>", "<h1>تحلیل بازار و سیگنال‌ها</h1>")
inject = r"""
const historyRows=Object.values(__HISTORY__||{});
const settledRows=historyRows.filter(x=>['STOP','COMPLETED'].includes(String(x.status||'').toUpperCase()));
const openRows=historyRows.filter(x=>String(x.status||'').toUpperCase()==='OPEN');
const stoppedRows=historyRows.filter(x=>String(x.status||'').toUpperCase()==='STOP');
const completedRows=historyRows.filter(x=>String(x.status||'').toUpperCase()==='COMPLETED');
const hitCount=n=>settledRows.filter(x=>Boolean(x['tp'+n+'_hit'])).length;
const pct=(n,d)=>d?Math.round(n/d*100):0;
const stopBeforeTp1=stoppedRows.filter(x=>!x.tp1_hit).length;
const stats=[
 ['کل سیگنال‌های ثبت‌شده',historyRows.length,'تمام سوابق پیگیری‌شده','info'],
 ['در حال پیگیری',openRows.length,'معاملات باز','info'],
 ['تکمیل هر سه هدف',completedRows.length,'معاملات موفق تا هدف سوم','good'],
 ['برخورد به استاپ',stoppedRows.length,'معاملات متوقف‌شده','bad'],
 ['نرخ لمس هدف اول',pct(hitCount(1),settledRows.length)+'%',settledRows.length+' معامله تعیین‌تکلیف‌شده','good'],
 ['استاپ قبل از هدف اول',stopBeforeTp1,'بدون لمس TP1','bad']
];
const overview=document.getElementById('pro-overview');
if(overview) overview.innerHTML=stats.map(x=>'<div class="pro-stat '+x[3]+'"><small>'+x[0]+'</small><strong>'+x[1]+'</strong><em>'+x[2]+'</em></div>').join('');
const bars=document.getElementById('pro-bars');
if(bars){
 const rows=[1,2,3].map(n=>({label:'هدف '+n,value:pct(hitCount(n),settledRows.length),stop:false}));
 rows.push({label:'استاپ',value:pct(stoppedRows.length,historyRows.length),stop:true});
 bars.innerHTML=rows.map(x=>'<div class="pro-bar-row"><span>'+x.label+'</span><div class="pro-bar"><i class="'+(x.stop?'stop':'')+'" style="width:'+x.value+'%"></i></div><b>'+x.value+'%</b></div>').join('');
}
"""
if "const historyRows=Object.values(__HISTORY__||{});" not in page:
    # report.py embeds the signal JSON before this stable JavaScript marker.
    # The original __DATA__ placeholder is already replaced when this script runs.
    marker = "const fmt=n=>"
    if marker not in page:
        raise SystemExit("ERROR: report JavaScript insertion marker not found.")
    page = page.replace(marker, inject.replace("__HISTORY__", history_json) + "\n" + marker, 1)
if "app.expand()" not in page:
    page = page.replace("</body>", "<script>\n(function(){\n  var app = window.Telegram && window.Telegram.WebApp;\n  if (!app) return;\n  app.ready();\n  app.expand();\n  try { app.setHeaderColor(\"#0b1426\"); app.setBackgroundColor(\"#07101e\"); } catch (_) {}\n  document.body.classList.add(\"telegram-miniapp\");\n})();\n</script>" + "\n</body>", 1)
page_path.write_text(page, encoding="utf-8")
print("CRYPTO PRO dashboard branding and accurate performance cards generated.")
