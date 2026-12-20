"""XT USDT-M perpetual futures scanner. Signal-only; never places orders."""
from __future__ import annotations
import json, logging, time
from datetime import datetime, timezone
from typing import Any
import ccxt
import numpy as np
import pandas as pd

EXCHANGE_ID="xt"
TIMEFRAME="15m"
TRACKING_TIMEFRAME="5m"
TOP_MARKETS=25
MIN_QUOTE_VOLUME=100_000.0
CANDLE_LIMIT=180
CHART_CANDLES=100
MIN_SCORE=4
PAUSE_SECONDS=0.30

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log=logging.getLogger("xt-futures-scanner")

def make_exchange():
    return getattr(ccxt, EXCHANGE_ID)({"enableRateLimit":True,"timeout":25000,"options":{"defaultType":"swap"}})

def ema(s:pd.Series,n:int)->pd.Series:
    return s.ewm(span=n,adjust=False).mean()

def rsi(s:pd.Series,n:int=14)->pd.Series:
    d=s.diff()
    gain=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean()
    loss=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean()
    rs=gain/loss.replace(0,np.nan)
    return 100-100/(1+rs)

def indicators(candles:list[list[float]])->pd.DataFrame:
    df=pd.DataFrame(candles,columns=["timestamp","open","high","low","close","volume"])
    for c in ["open","high","low","close","volume"]:
        df[c]=pd.to_numeric(df[c],errors="coerce")
    df["ema9"],df["ema21"],df["ema50"]=ema(df.close,9),ema(df.close,21),ema(df.close,50)
    df["rsi"]=rsi(df.close)
    macd=ema(df.close,12)-ema(df.close,26)
    df["macd_hist"]=macd-ema(macd,9)
    prev=df.close.shift(1)
    tr=pd.concat([df.high-df.low,(df.high-prev).abs(),(df.low-prev).abs()],axis=1).max(axis=1)
    df["atr"]=tr.rolling(14).mean()
    df["volume_avg"]=df.volume.rolling(20).mean()
    return df.dropna().reset_index(drop=True)

def score_setup(symbol:str,df:pd.DataFrame)->dict[str,Any]|None:
    # Ignore the still-forming candle; calculate from the last fully closed candle.
    if len(df)<60: return None
    x,p=df.iloc[-2],df.iloc[-3]
    price,atr=float(x.close),float(x.atr)
    if price<=0 or atr<=0 or not np.isfinite(atr): return None
    bullish={
      "EMA 9 > EMA 21 > EMA 50":x.ema9>x.ema21>x.ema50,
      "RSI 50–70":50<=x.rsi<=70,
      "MACD histogram rising":x.macd_hist>p.macd_hist,
      "Price above EMA 21":price>x.ema21,
      "Volume above 20-candle average":x.volume>x.volume_avg}
    bearish={
      "EMA 9 < EMA 21 < EMA 50":x.ema9<x.ema21<x.ema50,
      "RSI 30–50":30<=x.rsi<=50,
      "MACD histogram falling":x.macd_hist<p.macd_hist,
      "Price below EMA 21":price<x.ema21,
      "Volume above 20-candle average":x.volume>x.volume_avg}
    up,down=sum(map(bool,bullish.values())),sum(map(bool,bearish.values()))
    if max(up,down)<MIN_SCORE or up==down: return None
    bias,points,checks=("LONG",up,bullish) if up>down else ("SHORT",down,bearish)
    # Secondary technical-confluence ranking; not a win probability.
    rsi_value=float(x.rsi)
    rsi_quality=max(0.0,1.0-abs(rsi_value-(60 if bias=="LONG" else 40))/20.0)
    volume_ratio=float(x.volume/x.volume_avg) if x.volume_avg else 0.0
    volume_quality=min(1.0,max(0.0,(volume_ratio-1.0)/2.0))
    trend_gap=(abs(float(x.ema9-x.ema21))+abs(float(x.ema21-x.ema50)))/atr
    trend_quality=min(1.0,trend_gap/1.5)
    momentum=abs(float(x.macd_hist-p.macd_hist))/atr
    momentum_quality=min(1.0,momentum/0.08)
    quality=round(points*12 + volume_quality*15 + rsi_quality*10 + trend_quality*10 + momentum_quality*5)
    quality_label="قوی" if quality>=80 else ("متوسط" if quality>=65 else "مراقب")
    risk=1.5*atr
    if bias=="LONG": entry,stop,tp1,tp2,tp3=price,price-risk,price+risk,price+2*risk,price+3*risk
    else: entry,stop,tp1,tp2,tp3=price,price+risk,price-risk,price-2*risk,price-3*risk
    chart=[]
    for _,row in df.iloc[-(CHART_CANDLES+1):-1].iterrows():
        chart.append({"time":int(float(row.timestamp)//1000),
          "open":round(float(row.open),12),"high":round(float(row.high),12),
          "low":round(float(row.low),12),"close":round(float(row.close),12),
          "volume":round(float(row.volume),8),"ema9":round(float(row.ema9),12),
          "ema21":round(float(row.ema21),12),"ema50":round(float(row.ema50),12)})
    # Draw simple, objective swing trendlines from the latest two local pivots.
    lows=[(i,c["low"]) for i,c in enumerate(chart) if 2<=i<len(chart)-2 and c["low"]<=min(chart[j]["low"] for j in range(i-2,i+3))]
    highs=[(i,c["high"]) for i,c in enumerate(chart) if 2<=i<len(chart)-2 and c["high"]>=max(chart[j]["high"] for j in range(i-2,i+3))]
    def projected_line(pivots):
        if len(pivots)<2: return []
        (i1,v1),(i2,v2)=pivots[-2:]
        if i2==i1: return []
        slope=(v2-v1)/(i2-i1)
        return [{"time":c["time"],"value":round(v1+slope*(i-i1),12)} for i,c in enumerate(chart)]
    support_trendline=projected_line(lows)
    resistance_trendline=projected_line(highs)
    trend_state=("صعودی" if x.ema9>x.ema21>x.ema50 else ("نزولی" if x.ema9<x.ema21<x.ema50 else "خنثی/ترکیبی"))
    momentum_state=("رو به تقویت" if x.macd_hist>p.macd_hist else ("رو به تضعیف" if x.macd_hist<p.macd_hist else "بدون تغییر"))
    rsi_state=("اشباع خرید" if x.rsi>=70 else ("اشباع فروش" if x.rsi<=30 else ("متمایل به صعود" if x.rsi>50 else "متمایل به نزول")))
    volume_state=("بالاتر از میانگین" if volume_ratio>1 else "پایین‌تر از میانگین")
    analysis=[
      "روند میانگین‌ها: "+trend_state,
      "شتاب MACD: "+momentum_state,
      "وضعیت RSI: "+rsi_state+" ("+str(round(rsi_value,2))+")",
      "حجم معاملات: "+volume_state+" ("+str(round(volume_ratio,2))+" برابر میانگین ۲۰ کندل)",
      "نوسان ATR: "+str(round(float(atr/price*100),3))+" درصد قیمت",
      "جهت سیگنال: "+("خرید (LONG)" if bias=="LONG" else "فروش (SHORT)")+"؛ امتیاز فیلتر "+str(points)+"/5"
    ]
    return {"symbol":symbol,"market_type":"XT USDT-M Perpetual","timeframe":TIMEFRAME,
      "bias":bias,"score":points,"max_score":5,"quality_score":quality,"quality_label":quality_label,"price":price,"entry":round(entry,12),
      "stop_loss":round(stop,12),"take_profit_1":round(tp1,12),"take_profit_2":round(tp2,12),"take_profit_3":round(tp3,12),
      "risk_atr":round(risk,12),"rr_tp1":"1:1","rr_tp2":"1:2","rr_tp3":"1:3",
      "rsi":round(float(x.rsi),2),"atr_percent":round(float(atr/price*100),3),
      "volume_ratio":round(float(x.volume/x.volume_avg),2) if x.volume_avg else None,
      "checks":[k for k,v in checks.items() if v],
      "candle_utc":datetime.fromtimestamp(float(x.timestamp)/1000,tz=timezone.utc).isoformat(),
      "analysis":analysis,"support_trendline":support_trendline,"resistance_trendline":resistance_trendline,
      "chart":chart}

def liquid_usdt_perpetual_symbols(exchange)->list[str]:
    markets=exchange.load_markets()
    symbols=[s for s,m in markets.items() if m.get("active",True) and m.get("swap") is True
      and m.get("linear") is True and m.get("quote")=="USDT" and m.get("settle")=="USDT"]
    tickers=exchange.fetch_tickers(symbols)
    ranked=[]
    for symbol in symbols:
        t=tickers.get(symbol) or {}
        qv=t.get("quoteVolume")
        if qv is None and t.get("baseVolume") is not None and t.get("last") is not None:
            qv=float(t["baseVolume"])*float(t["last"])
        if qv is not None and float(qv)>=MIN_QUOTE_VOLUME: ranked.append((symbol,float(qv)))
    ranked.sort(key=lambda z:z[1],reverse=True)
    return [s for s,_ in ranked[:TOP_MARKETS]]

def scan()->list[dict[str,Any]]:
    exchange=make_exchange()
    symbols=liquid_usdt_perpetual_symbols(exchange)
    log.info("Scanning %d XT USDT-M perpetual markets on %s",len(symbols),TIMEFRAME)
    found=[]
    for i,symbol in enumerate(symbols,1):
        try:
            candles=exchange.fetch_ohlcv(symbol,timeframe=TIMEFRAME,limit=CANDLE_LIMIT)
            if candles:
                result=score_setup(symbol,indicators(candles))
                if result: found.append(result)
            log.info("%d/%d checked: %s",i,len(symbols),symbol)
        except (ccxt.BaseError,ValueError,KeyError,TypeError) as exc:
            log.warning("Skipped %s: %s",symbol,exc)
        time.sleep(PAUSE_SECONDS)
    return sorted(found,key=lambda x:(x["quality_score"],x["score"],x["volume_ratio"] or 0),reverse=True)


def update_trade_tracking(exchange, signals:list[dict[str,Any]])->None:
    """Track signal outcomes on closed 5m candles while signals are analyzed on 15m."""
    from datetime import timedelta
    path="trade_history.json"
    try:
        history=json.load(open(path,encoding="utf-8")) if __import__("os").path.exists(path) else {}
    except (OSError,json.JSONDecodeError):
        history={}
    now_ms=int(time.time()*1000)
    timeframe_ms=5*60*1000
    # Update previously opened paper signals in chronological candle order.
    for key,trade in list(history.items()):
        if trade.get("status")!="OPEN":
            continue
        try:
            since=int(trade.get("last_checked_ms",trade["signal_ms"]))+1
            candles=exchange.fetch_ohlcv(trade["symbol"],timeframe=TRACKING_TIMEFRAME,since=since,limit=500)
            for candle in candles:
                ts,op,high,low,close,volume=candle
                if int(ts)+timeframe_ms>now_ms:
                    continue
                stop=float(trade["stop_loss"])
                targets=[float(trade[f"take_profit_{n}"]) for n in (1,2,3)]
                long=trade["bias"]=="LONG"
                stop_hit=(float(low)<=stop if long else float(high)>=stop)
                target_hits=[(float(high)>=v if long else float(low)<=v) for v in targets]
                # If stop and any target are inside the same candle, assume the
                # adverse stop happened first; OHLC data cannot reveal intrabar order.
                if stop_hit:
                    trade["status"]="STOP"
                    trade["stop_time_ms"]=int(ts)
                    trade["last_checked_ms"]=int(ts)
                    break
                for n,hit in enumerate(target_hits,1):
                    field=f"tp{n}_hit"
                    if hit and not trade.get(field):
                        trade[field]=True
                        trade[f"tp{n}_time_ms"]=int(ts)
                trade["last_checked_ms"]=int(ts)
                if all(trade.get(f"tp{n}_hit") for n in (1,2,3)):
                    trade["status"]="COMPLETED"
                    break
        except Exception as exc:
            log.warning("Trade tracking skipped for %s: %s",trade.get("symbol"),exc)
    # Register fresh signals once; key includes the signal candle timestamp.
    for signal in signals:
        key=f'{signal["symbol"]}|{signal["bias"]}|{signal["candle_utc"]}'
        if key not in history:
            try:
                signal_ms=int(datetime.fromisoformat(signal["candle_utc"].replace("Z","+00:00")).timestamp()*1000)
            except (ValueError,TypeError):
                signal_ms=now_ms
            history[key]={
                "symbol":signal["symbol"],"bias":signal["bias"],"signal_ms":signal_ms,
                "last_checked_ms":signal_ms,"entry":signal["entry"],
                "stop_loss":signal["stop_loss"],
                "take_profit_1":signal["take_profit_1"],
                "take_profit_2":signal["take_profit_2"],
                "take_profit_3":signal["take_profit_3"],
                "status":"OPEN","tp1_hit":False,"tp2_hit":False,"tp3_hit":False
            }
    # Keep a bounded history; preserve all open trades and the latest 400 closed ones.
    closed=[(k,v) for k,v in history.items() if v.get("status")!="OPEN"]
    opened=[(k,v) for k,v in history.items() if v.get("status")=="OPEN"]
    history=dict(closed[-400:]+opened)
    for signal in signals:
        key=f'{signal["symbol"]}|{signal["bias"]}|{signal["candle_utc"]}'
        trade=history.get(key,{})
        long=signal["bias"]=="LONG"
        targets=[signal["take_profit_1"],signal["take_profit_2"],signal["take_profit_3"]]
        signal["target_tracking"]=[
            {"hit":bool(trade.get(f"tp{n}_hit",False)),
             "profit_pct":round(((float(price)-float(signal["entry"]))/float(signal["entry"])*100)*
                                (1 if long else -1),2)}
            for n,price in enumerate(targets,1)
        ]
        signal["tracking_status"]=trade.get("status","OPEN")
    with open(path,"w",encoding="utf-8") as f:
        json.dump(history,f,ensure_ascii=False,indent=2)

def main():
    try:
        signals=scan()
        # Update the persistent paper-trade ledger before publishing this scan.
        update_trade_tracking(make_exchange(), signals)
    except Exception as exc:
        log.exception("Scan or trade tracking failed: %s",exc)
        raise SystemExit(1)
    generated=datetime.now(timezone.utc).isoformat()
    print(f"\nXT USDT-M PERPETUAL SCAN | {TIMEFRAME} | {generated}")
    if not signals: print("No setups passed the filters. This is normal.")
    for s in signals:
        print(f'{s["symbol"]:<22} {s["bias"]:<5} {s["score"]}/5 entry={s["entry"]} SL={s["stop_loss"]} TP1={s["take_profit_1"]} TP2={s["take_profit_2"]} TP3={s["take_profit_3"]}')
    with open("signals.json","w",encoding="utf-8") as f:
        json.dump({"generated_utc":generated,"market_type":"XT USDT-M Perpetual",
          "timeframe":TIMEFRAME,"signals":signals},f,ensure_ascii=False,indent=2)
    print(f"Saved {len(signals)} candidate(s). No orders placed.")

if __name__=="__main__": main()
