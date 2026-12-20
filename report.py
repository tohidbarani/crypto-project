"""Build a self-contained HTML dashboard from scanner output."""
import html
import json
from pathlib import Path

data=json.loads(Path("signals.json").read_text(encoding="utf-8"))
signals=data.get("signals",[])
payload=json.dumps(signals,ensure_ascii=False,separators=(",",":")).replace("</","<\\/")
page=r'''<!doctype html>
<html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>داشبورد فیوچرز XT</title>
<script src="https://unpkg.com/lightweight-charts@4.2.0/dist/lightweight-charts.standalone.production.js"></script>
<style>
*{box-sizing:border-box}body{margin:0;background:#0b1220;color:#e5e7eb;font-family:Tahoma,Arial,sans-serif}
main{max-width:1180px;margin:auto;padding:18px}.top{display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap}
h1{font-size:22px;margin:8px 0}.muted{color:#94a3b8;font-size:12px}.panel{background:#121c2d;border:1px solid #263449;border-radius:13px;padding:14px;margin-top:14px}
select{background:#1e293b;color:#fff;border:1px solid #475569;border-radius:8px;padding:10px;min-width:220px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-top:12px}
.metric{background:#1a2639;border-radius:9px;padding:12px}.metric small{display:block;color:#9ca3af;margin-bottom:8px}.metric b{font-size:16px;word-break:break-all}
#chart{height:430px;width:100%;margin-top:8px}.levels{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:8px}
.table-wrap{overflow-x:auto;margin-top:12px;border:1px solid #2b3b53;border-radius:12px}
table{width:100%;min-width:920px;border-collapse:separate;border-spacing:0;text-align:center;font-size:13px}
thead th{background:linear-gradient(180deg,#263b59 0%,#19283e 100%);color:#e2e8f0;padding:15px 11px;white-space:nowrap;position:sticky;top:0;border-bottom:2px solid #38bdf8}
thead th+th{border-right:1px solid rgba(148,163,184,.16)}
tbody td{padding:14px 11px;border-top:1px solid rgba(100,130,165,.22);border-bottom:1px solid rgba(100,130,165,.08);border-right:1px solid rgba(100,130,165,.13);white-space:nowrap;font-variant-numeric:tabular-nums;transition:background .2s,border-color .2s}
tbody td:last-child{border-left:1px solid rgba(100,130,165,.13)}
tbody tr{background:linear-gradient(110deg,rgba(18,28,45,.98),rgba(22,37,58,.98),rgba(25,48,72,.98));background-size:200% 100%;cursor:pointer;transform-style:preserve-3d;transition:background-position .45s ease,transform .35s cubic-bezier(.2,.8,.2,1),box-shadow .35s ease,filter .35s ease}
tbody tr:hover{transform:perspective(900px) translateY(-5px) rotateX(1.2deg) scale(1.003);background-position:100% 0;filter:brightness(1.18);box-shadow:0 14px 28px rgba(0,0,0,.38),0 0 18px rgba(56,189,248,.16),inset 0 1px rgba(186,230,253,.5),inset 0 -1px rgba(56,189,248,.35)}
tbody tr:hover td{border-color:rgba(56,189,248,.55);text-shadow:0 0 10px rgba(125,211,252,.16)}
tbody tr.active{transform:perspective(900px) translateY(-2px);background:linear-gradient(110deg,#18334d,#245174,#18334d);background-size:200% 100%;box-shadow:0 8px 22px rgba(0,0,0,.28),0 0 0 1px rgba(56,189,248,.35),0 0 20px rgba(56,189,248,.12),inset -4px 0 #38bdf8}
tbody tr.active td{border-top-color:rgba(56,189,248,.6);border-bottom-color:rgba(56,189,248,.45)}
thead th{background:linear-gradient(115deg,#1d304b,#294b70,#1d304b);background-size:220% 100%;animation:headerFlow 9s ease-in-out infinite;border-bottom:2px solid #38bdf8;box-shadow:inset 0 -1px rgba(125,211,252,.22)}
@keyframes headerFlow{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
.table-wrap{background:linear-gradient(145deg,rgba(56,189,248,.06),transparent 35%,rgba(99,102,241,.05));box-shadow:0 16px 38px rgba(0,0,0,.22),inset 0 1px rgba(255,255,255,.035)}
.panel{box-shadow:0 10px 28px rgba(0,0,0,.16),inset 0 1px rgba(255,255,255,.025);transition:transform .28s ease,box-shadow .28s ease}
.panel:hover{transform:translateY(-2px);box-shadow:0 15px 34px rgba(0,0,0,.24),0 0 18px rgba(56,189,248,.055),inset 0 1px rgba(255,255,255,.04)}
@media(prefers-reduced-motion:reduce){thead th,tbody tr,.panel{animation:none!important;transition:none!important}tbody tr:hover,tbody tr.active,.panel:hover{transform:none!important}}
tbody tr:nth-child(even){background:linear-gradient(90deg,#172337,#1a2b43)}
tbody tr:hover{background:linear-gradient(90deg,#263a55,#304b6b);box-shadow:inset 0 1px rgba(125,211,252,.35),inset 0 -1px rgba(125,211,252,.25)}
tbody tr:hover td{border-color:rgba(56,189,248,.32)}
tbody tr.active{background:linear-gradient(90deg,#1d3853,#294968);box-shadow:inset -4px 0 #38bdf8,inset 0 1px rgba(56,189,248,.35),inset 0 -1px rgba(56,189,248,.25)}
tbody tr.active td{border-top-color:rgba(56,189,248,.42);border-bottom-color:rgba(56,189,248,.28)}
tbody tr td:first-child{border-right:3px solid rgba(251,191,36,.55)}
tbody tr:hover td:first-child,tbody tr.active td:first-child{border-right-color:#38bdf8}

/* Bold, colorful table grid */
.table-wrap{border:2px solid #38bdf8;box-shadow:0 0 0 1px rgba(139,92,246,.35),0 0 22px rgba(56,189,248,.14),0 18px 40px rgba(0,0,0,.32)}
table{border-collapse:separate;border-spacing:0}
thead th{border-top:2px solid rgba(125,211,252,.85)!important;border-bottom:3px solid #22d3ee!important;border-right:2px solid rgba(129,140,248,.62)!important;font-weight:900;text-shadow:0 0 9px rgba(125,211,252,.25)}
thead th:first-child{border-right:2px solid #fbbf24!important}
thead th:last-child{border-left:2px solid rgba(129,140,248,.62)!important}
tbody td{border-top:2px solid rgba(56,189,248,.38)!important;border-bottom:2px solid rgba(99,102,241,.38)!important;border-right:2px solid rgba(129,140,248,.34)!important;font-weight:700}
tbody td:last-child{border-left:2px solid rgba(129,140,248,.42)!important}
tbody tr:nth-child(odd) td{border-top-color:rgba(34,211,238,.5)!important;border-bottom-color:rgba(34,211,238,.32)!important}
tbody tr:nth-child(even) td{border-top-color:rgba(167,139,250,.48)!important;border-bottom-color:rgba(167,139,250,.32)!important}
tbody tr:hover td,tbody tr.active td{border-top:2px solid #67e8f9!important;border-bottom:2px solid #67e8f9!important;border-right-color:#818cf8!important}
tbody tr td:first-child{border-right:3px solid #fbbf24!important}
tbody tr:hover td:first-child,tbody tr.active td:first-child{border-right:3px solid #22d3ee!important}

/* High-contrast colorful grid: deliberately thick, clearly separated cells */
.table-wrap{border:3px solid #22d3ee!important;box-shadow:0 0 0 2px #7c3aed,0 0 26px rgba(34,211,238,.28),0 18px 42px rgba(0,0,0,.4)!important}
table{border-collapse:separate!important;border-spacing:0!important}
thead th{border:0!important;border-top:3px solid #a78bfa!important;border-bottom:4px solid #22d3ee!important;border-right:3px solid #6366f1!important;background:linear-gradient(135deg,#253b62,#174c66,#38275e)!important;color:#fff!important;font-weight:900!important}
thead th:first-child{border-right:4px solid #fbbf24!important}
thead th:last-child{border-left:3px solid #a78bfa!important}
tbody td{border:0!important;border-top:3px solid #0891b2!important;border-bottom:3px solid #0891b2!important;border-right:3px solid #4f46e5!important;font-weight:800!important;color:#f8fafc}
tbody tr:nth-child(even) td{border-top-color:#a855f7!important;border-bottom-color:#a855f7!important;border-right-color:#7c3aed!important}
tbody tr:nth-child(odd) td{border-top-color:#06b6d4!important;border-bottom-color:#06b6d4!important;border-right-color:#0e7490!important}
tbody td:last-child{border-left:3px solid #7c3aed!important}
tbody tr td:first-child{border-right:4px solid #f59e0b!important}
tbody tr:hover td,tbody tr.active td{border-top:4px solid #67e8f9!important;border-bottom:4px solid #67e8f9!important;border-right:3px solid #818cf8!important;background:rgba(8,145,178,.16)!important}
tbody tr:hover td:first-child,tbody tr.active td:first-child{border-right:4px solid #facc15!important}

.coin{font-weight:bold;color:#f8fafc;direction:ltr;display:inline-block}
.pill{display:inline-block;padding:5px 10px;border-radius:20px;font-weight:bold;font-size:11px}
.buy{color:#34d399;background:#064e3b}.sell{color:#fb7185;background:#4c1727}
.strong{color:#34d399;background:#064e3b}.medium{color:#fbbf24;background:#49380b}.watch{color:#cbd5e1;background:#334155}
.rank{font-weight:bold;color:#fbbf24}.table-note{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-top:10px}
.empty{padding:20px;text-align:center;color:#94a3b8}
.level{padding:10px;background:#1a2639;border-radius:8px}.level small{display:block;color:#9ca3af;margin-bottom:6px}
ul{padding-right:20px;line-height:2}.long{color:#34d399}.short{color:#fb7185}.warning{color:#fbbf24;line-height:1.9}.quality{font-size:20px;color:#fbbf24}
@media(max-width:600px){main{padding:10px}#chart{height:340px}}
</style></head><body><main>
<div class="top"><div><h1>داشبورد تحلیل فیوچرز XT</h1><div class="muted" id="stamp"></div></div><select id="pick" aria-label="انتخاب نماد"></select></div>
<div class="panel"><div class="muted">بازار: قرارداد دائمی خطی USDT-M | تایم‌فریم: '+(data[0]?.timeframe||'15m')+' | فقط کندل‌های بسته‌شده</div>
<div class="grid" id="metrics"></div></div>
<div class="panel"><div class="top"><b>جدول فرصت‌های شناسایی‌شده</b><span class="muted" id="count"></span></div>
<div class="table-wrap"><table><thead><tr><th>رتبه</th><th>نماد</th><th>جهت</th><th>کیفیت</th><th>امتیاز</th><th>ورود مرجع</th><th>حد ضرر</th><th>هدف اول</th><th>هدف دوم</th><th>هدف سوم</th><th>وضعیت پیگیری</th></tr></thead><tbody id="signal-rows"></tbody></table><div id="empty" class="empty" hidden>در این اسکن سیگنالی پیدا نشد.</div></div>
<div class="table-note muted"><span>برای دیدن نمودار و تحلیل، روی نام جفت‌ارز یا ردیف آن بزن.</span><span>مرتب‌شده بر اساس امتیاز کیفیت</span></div></div>
<div class="panel"><b>نمودار کندلی و میانگین‌های متحرک</b><div id="chart"></div><div class="muted">خطوط افقی: ورود، حد ضرر و سه هدف قیمتی</div></div>
<div class="panel"><b>سطوح محاسباتی</b><div class="levels" id="levels"></div></div>
<div class="panel"><b>دلایل فیلتر تکنیکال</b><ul id="checks"></ul></div>
<div class="panel"><b>تحلیل تکنیکال نماد انتخابی</b><ul id="analysis"></ul></div>
<div class="panel warning">هشدار: سطوح ورود/حدضرر/اهداف صرفاً محاسبات آزمایشی بر پایه ATR هستند و سفارش واقعی یا توصیه قطعی نیستند. قیمت ممکن است قبل از ورود به سطح، تغییر کند. فیوچرز و اهرم می‌توانند باعث از دست رفتن سریع کل وجه تضمین شوند. XT حساب آزمایشی/تست‌نت در CCXT ارائه نمی‌کند؛ ابتدا فقط روی کاغذ (Paper Trading) بررسی کن.</div>
</main>
<script>
const data=__DATA__;
const fmt=n=>Number(n).toLocaleString('en-US',{maximumFractionDigits:10});
const $=id=>document.getElementById(id);
$('stamp').textContent='زمان تولید (UTC): '+(__GENERATED__);
const pick=$('pick');
if(!data.length){pick.innerHTML='<option>فعلاً سیگنالی با امتیاز لازم وجود ندارد</option>';$('metrics').textContent='هیچ نمادی از فیلترها عبور نکرده است.';}
else{
renderTable();
data.forEach((s,i)=>{const o=document.createElement('option');o.value=i;o.textContent=s.quality_label+' '+s.quality_score+'/100 — '+s.symbol+' — '+s.bias+' — '+s.score+'/5';pick.appendChild(o);});
let chart=null,series={};
function qualityClass(s){return s.quality_score>=80?'strong':(s.quality_score>=65?'medium':'watch');}
function targetCell(s,n){const t=(s.target_tracking||[])[n-1]||{};return (t.hit?'✅':'⬜')+' '+fmt(s['take_profit_'+n])+' ('+Number(t.profit_pct||0).toFixed(2)+'%)';}
function statusText(s){return ({OPEN:'در حال پیگیری',STOP:'استاپ فعال شد',COMPLETED:'هر سه هدف فتح شد'})[s.tracking_status||'OPEN']||'در حال پیگیری';}
function renderTable(){
$('count').textContent=data.length+' فرصت';
if(!data.length){$('empty').hidden=false;return;}
$('signal-rows').innerHTML=data.map((s,i)=>'<tr data-index="'+i+'" class="'+(i===0?'active':'')+'">'+
'<td class="rank">'+(i+1)+'</td><td><span class="coin">'+s.symbol.replace(':USDT','')+'</span></td>'+
'<td><span class="pill '+(s.bias==='LONG'?'buy':'sell')+'">'+(s.bias==='LONG'?'خرید (LONG)':'فروش (SHORT)')+'</span></td>'+
'<td><span class="pill '+qualityClass(s)+'">'+s.quality_label+' '+s.quality_score+'/100</span></td>'+
'<td>'+s.score+'/5</td><td>'+fmt(s.entry)+'</td><td class="short">'+fmt(s.stop_loss)+'</td>'+
'<td class="long">'+targetCell(s,1)+'</td><td class="long">'+targetCell(s,2)+'</td><td class="long">'+targetCell(s,3)+'</td><td>'+statusText(s)+'</td></tr>').join('');
$('signal-rows').addEventListener('click',e=>{const tr=e.target.closest('tr[data-index]');if(!tr)return;pick.value=tr.dataset.index;render(Number(tr.dataset.index));});
}
function render(i){
document.querySelectorAll('#signal-rows tr').forEach(tr=>tr.classList.toggle('active',Number(tr.dataset.index)===i));
const s=data[i];$('metrics').innerHTML=[
['رتبه کیفیت',s.quality_label+' ('+s.quality_score+'/100)'],['جهت',s.bias],['امتیاز فیلتر',s.score+'/5'],['قیمت آخرین کندل بسته',fmt(s.price)],['RSI',s.rsi],['حجم نسبت به میانگین',s.volume_ratio+'x']
].map(([a,b])=>'<div class="metric"><small>'+a+'</small><b class="'+(a==='رتبه کیفیت'?'quality':(s.bias==='LONG'?'long':'short'))+'">'+b+'</b></div>').join('');
$('levels').innerHTML=[['ورود مرجع',s.entry],['حد ضرر',s.stop_loss],['هدف اول',targetCell(s,1)],['هدف دوم',targetCell(s,2)],['هدف سوم',targetCell(s,3)],['وضعیت پیگیری',statusText(s)],['ریسک تا هدف اول','1:1'],['ریسک تا هدف دوم','1:2'],['ریسک تا هدف سوم','1:3']].map(([a,b])=>'<div class="level"><small>'+a+'</small><b>'+((typeof b==='number')?fmt(b):b)+'</b></div>').join('');
$('checks').innerHTML=s.checks.map(x=>'<li>'+x+'</li>').join('')||'<li>موردی ثبت نشده است</li>';
$('analysis').innerHTML=(s.analysis||[]).map(x=>'<li>'+x+'</li>').join('')+
'<li>خط روند حمایت: '+(s.support_trendline&&s.support_trendline.length?'بر اساس دو کف نوسانی اخیر رسم شده':'داده کافی برای رسم خط معتبر وجود ندارد')+'</li>'+
'<li>خط روند مقاومت: '+(s.resistance_trendline&&s.resistance_trendline.length?'بر اساس دو سقف نوسانی اخیر رسم شده':'داده کافی برای رسم خط معتبر وجود ندارد')+'</li>';
if(chart){chart.remove();chart=null;}
const el=$('chart');el.innerHTML='';
chart=LightweightCharts.createChart(el,{width:el.clientWidth,height:el.clientHeight,layout:{background:{color:'#121c2d'},textColor:'#cbd5e1'},grid:{vertLines:{color:'#263449'},horzLines:{color:'#263449'}},rightPriceScale:{borderColor:'#475569'},timeScale:{borderColor:'#475569',timeVisible:true,secondsVisible:false}});
const candles=chart.addCandlestickSeries();
candles.setData(s.chart.map(c=>({time:c.time,open:c.open,high:c.high,low:c.low,close:c.close})));
for(const [key,color,title] of [['ema9','#fbbf24','EMA 9'],['ema21','#38bdf8','EMA 21'],['ema50','#c084fc','EMA 50']]){
const line=chart.addLineSeries({color,lineWidth:1,title});line.setData(s.chart.map(c=>({time:c.time,value:c[key]})));
}
for(const [points,color,title] of [[s.support_trendline,'#2dd4bf','Support trend'],[s.resistance_trendline,'#f97316','Resistance trend']]){
if(points&&points.length){const trend=chart.addLineSeries({color,lineWidth:2,lineStyle:LightweightCharts.LineStyle.Solid,title});trend.setData(points);}
}
for(const [price,title,color] of [[s.entry,'ENTRY','#e5e7eb'],[s.stop_loss,'STOP','#fb7185'],[s.take_profit_1,'TP1','#34d399'],[s.take_profit_2,'TP2','#22c55e'],[s.take_profit_3,'TP3','#16a34a']]){
candles.createPriceLine({price,color,lineWidth:1,lineStyle:LightweightCharts.LineStyle.Dashed,axisLabelVisible:true,title});
}
chart.timeScale().fitContent();
}
pick.addEventListener('change',()=>render(Number(pick.value)));
render(0);
window.addEventListener('resize',()=>{if(chart)chart.applyOptions({width:$('chart').clientWidth});});
}
</script></body></html>'''.replace("__DATA__",payload).replace("__GENERATED__",json.dumps(data.get("generated_utc","نامشخص"),ensure_ascii=False))
Path("latest_report.html").write_text(page,encoding="utf-8")
print(f"Built latest_report.html with {len(signals)} futures setups")
