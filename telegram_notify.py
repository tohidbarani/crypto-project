""""Send readable XT futures signal cards to Telegram subscribers."""
import json
import os
import urllib.parse
import urllib.request
import urllib.error
from html import escape
from pathlib import Path

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("ERROR: TELEGRAM_BOT_TOKEN secret is missing or empty.")

def api(method, payload=None):
    data = urllib.parse.urlencode(payload or {}).encode()
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=data if payload is not None else None,
        method="POST" if payload is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Telegram HTTP {exc.code} during {method}: {detail[:800]}") from None
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error during Telegram {method}: {exc.reason}") from None
    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        raise RuntimeError(f"Telegram returned non-JSON data during {method}: {raw[:300]}") from None
    if not result.get("ok"):
        raise RuntimeError(f"Telegram API rejected {method}: {result.get('description', 'unknown error')}")
    return result.get("result", [])

def show(value):
    if value is None or value == "":
        return "—"
    if isinstance(value, float):
        return f"{value:.8g}"
    return str(value)

def main():
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not chat_id:
        raise SystemExit("ERROR: TELEGRAM_CHAT_ID secret is missing or empty.")
    chat_ids = {chat_id}

    report_path = Path("signals.json")
    if not report_path.exists():
        print("NO_REPORT: signals.json not found.")
        return

    data = json.loads(report_path.read_text(encoding="utf-8"))
    signals = data.get("signals", [])
    history_path = Path("trade_history.json")
    try:
        history = json.loads(history_path.read_text(encoding="utf-8")) if history_path.exists() else {}
    except (OSError, json.JSONDecodeError):
        history = {}
    trades = list(history.values())
    total_trades = len(trades)
    resolved = [x for x in trades if x.get("status") in ("STOP", "COMPLETED")]
    stop_count = sum(x.get("status") == "STOP" for x in trades)
    completed_count = sum(x.get("status") == "COMPLETED" for x in trades)
    open_count = sum(x.get("status") == "OPEN" for x in trades)
    def hit_count(n):
        return sum(bool(x.get(f"tp{n}_hit")) for x in trades)
    resolved_count = len(resolved)
    def pct(value, base):
        return (value / base * 100) if base else 0.0

    def progress(value, base, width=10):
        rate = pct(value, base)
        filled = min(width, round(rate / 100 * width))
        return "▰" * filled + "▱" * (width - filled)

    def stat_line(label, value, base, icon):
        rate = pct(value, base)
        rate_text = f"{rate:.1f}%" if base else "—"
        bar = progress(value, base)
        return f"{icon} <b>{label}</b>  <code>{bar}</code>  <b>{value}</b> <i>({rate_text})</i>"

    stats_message = (
        "╭━━━━━━━━━━━━━━━━━━╮\n"
        "     📊 <b>داشبورد عملکرد سیگنال‌ها</b>\n"
        "╰━━━━━━━━━━━━━━━━━━╯\n"
        f"📦 کل سیگنال‌ها: <b>{total_trades}</b>     "
        f"🧾 تعیین‌تکلیف‌شده: <b>{resolved_count}</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "<b>🎯 نرخ لمس اهداف</b>  <i>(از سیگنال‌های تعیین‌تکلیف‌شده)</i>\n"
        + stat_line("هدف اول", hit_count(1), resolved_count, "🥇") + "\n"
        + stat_line("هدف دوم", hit_count(2), resolved_count, "🥈") + "\n"
        + stat_line("هدف سوم", hit_count(3), resolved_count, "🥉") + "\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "<b>📍 وضعیت معاملات</b>  <i>(از کل سیگنال‌ها)</i>\n"
        + stat_line("تکمیل هر سه هدف", completed_count, total_trades, "🟢") + "\n"
        + stat_line("برخورد به استاپ", stop_count, total_trades, "🔴") + "\n"
        + stat_line("در حال پیگیری", open_count, total_trades, "⏳") + "\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "ℹ️ نوارها درصد هر شاخص را نشان می‌دهند؛ "
        "نرخ اهداف فقط بین معاملات تعیین‌تکلیف‌شده محاسبه شده است."
    )
    timeframe = escape(show(data.get("timeframe", "5m")))
    generated = escape(show(data.get("generated_utc", "—")))

    messages = [
        "📊 <b>گزارش تحلیل فیوچرز XT</b>\n"
        f"⏱ تایم‌فریم: <b>{timeframe}</b>\n"
        f"🕒 زمان تولید (UTC): <code>{generated}</code>\n"
        f"📌 تعداد فرصت‌های شناسایی‌شده: <b>{len(signals)}</b>"
    ]

    # Send the performance dashboard before individual signal cards.
    messages.append(stats_message)

    if not signals:
        messages.append("🔎 در این اسکن، سیگنالی از فیلترهای ورود عبور نکرد.")
    else:
        for index, item in enumerate(signals[:10], 1):
            symbol = escape(show(item.get("symbol", "—")).replace(":USDT", ""))
            bias = str(item.get("bias", "—")).upper()
            direction = "🟢 <b>لانگ (LONG)</b>" if bias == "LONG" else "🔴 <b>شورت (SHORT)</b>"
            quality = escape(show(item.get("quality_label", "—")))
            score = escape(show(item.get("score", "—")))
            qscore = escape(show(item.get("quality_score", "—")))
            entry = escape(show(item.get("entry")))
            stop = escape(show(item.get("stop_loss")))
            tp1 = escape(show(item.get("take_profit_1")))
            tp2 = escape(show(item.get("take_profit_2")))
            tp3 = escape(show(item.get("take_profit_3")))
            tracking = item.get("target_tracking", [])
            def target_line(n, price):
                state = tracking[n-1] if len(tracking) >= n else {}
                hit = bool(state.get("hit"))
                mark = "✅" if hit else "▫️"
                pct = f'{float(state.get("profit_pct", 0)):+.2f}%'
                return f"{mark}  <b>هدف {n}</b> <code>{price}</code>&#160;&#160;│&#160;&#160;<b>{pct}</b>"
            status = str(item.get("tracking_status", "OPEN")).upper()
            hit_targets = [
                n for n in (1, 2, 3)
                if len(tracking) >= n and bool(tracking[n-1].get("hit"))
            ]
            if status == "COMPLETED":
                status_text = "🏆 تکمیل هر سه هدف"
            elif status == "STOP":
                last_hit = max(hit_targets, default=0)
                status_text = (
                    f"🛑 استاپ بعد از هدف {last_hit}"
                    if last_hit else "🛑 استاپ قبل از هدف اول"
                )
            elif status == "OPEN":
                status_text = "🟡 در انتظار هدف بعدی"
            else:
                status_text = "وضعیت نامشخص"
            card = (
                f"━━━━━━━━━━━━━━━━━━\n"
                f"🔹 <b>#{index}  {symbol}</b>\n"
                f"{direction}\n"
                f"⭐ کیفیت: <b>{quality} ({qscore}/100)</b>\n"
                f"📈 امتیاز: <b>{score}/5</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"🟦 ورود       <code>{entry}</code>\n"
                f"🟥 حد ضرر    <code>{stop}</code>\n"
                f"{target_line(1, tp1)}\n"
                f"{target_line(2, tp2)}\n"
                f"{target_line(3, tp3)}\n"
                f"📍 وضعیت: <b>{escape(str(status_text))}</b>"
            )
            messages.append(card)


    if len(signals) > 10:
        messages.append(f"➕ تعداد {len(signals) - 10} نماد دیگر در گزارش کامل موجود است.")

    messages.append(
        "⚠️ این گزارش تحلیل خودکار است و توصیه قطعی خریدوفروش نیست. "
        "قبل از هر تصمیم، قیمت لحظه‌ای و ریسک معامله را بررسی کن."
    )

    for chat_id in chat_ids:
        for part in messages:
            api("sendMessage", {
                "chat_id": chat_id,
                "text": part,
                "parse_mode": "HTML",
                "disable_web_page_preview": "true",
            })
        print(f"SUCCESS: Telegram report sent to chat {chat_id} in {len(messages)} formatted messages.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"TELEGRAM_SEND_FAILED: {type(exc).__name__}: {exc}")
        raise SystemExit(1)
