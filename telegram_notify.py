"""Send the latest XT futures scan to Telegram chats that have started the bot."""
import json
import os
import urllib.parse
import urllib.request
import urllib.error
from html import escape
from pathlib import Path

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("ERROR: TELEGRAM_BOT_TOKEN secret is missing or empty. Check repository Actions secrets.")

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
        # Telegram's response body contains the useful error; never print the bot URL/token.
        raise RuntimeError(f"Telegram HTTP {exc.code} during {method}: {detail[:1000]}") from None
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error during Telegram {method}: {exc.reason}") from None
    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        raise RuntimeError(f"Telegram returned non-JSON data during {method}: {raw[:500]}") from None
    if not result.get("ok"):
        raise RuntimeError(
            f"Telegram API rejected {method}: {result.get('description', 'unknown error')} "
            f"(error_code={result.get('error_code', 'unknown')})"
        )
    return result.get("result", [])

def main():
    updates = api("getUpdates")
    chat_ids = set()
    for update in updates:
        message = update.get("message") or update.get("edited_message") or {}
        message_text = (message.get("text") or "").strip()
        chat = message.get("chat") or {}
        if message_text.startswith("/start") and chat.get("id") is not None:
            chat_ids.add(str(chat["id"]))

    if not chat_ids:
        print("NO_SUBSCRIBER: No /start update found. Open your bot in Telegram and press Start, then run the workflow again.")
        return

    report_path = Path("signals.json")
    if not report_path.exists():
        print("NO_REPORT: signals.json not found; no Telegram message sent.")
        return

    data = json.loads(report_path.read_text(encoding="utf-8"))
    signals = data.get("signals", [])
    generated = escape(str(data.get("generated_utc", "—")))
    header = (
        "📡 <b>XT USDT-M Futures Scanner</b>\\n"
        f"⏱ تایم‌فریم: <b>{escape(str(data.get('timeframe', '5m')))}</b>\\n"
        f"🕒 زمان تولید UTC: <code>{generated}</code>\\n"
    )
    if not signals:
        body = "فعلاً هیچ موقعیتی از فیلترهای ورود عبور نکرده است.\\n"
    else:
        cards = []
        for item in signals[:10]:
            symbol = escape(str(item.get("symbol", "—")).replace(":USDT", ""))
            bias = str(item.get("bias", "—"))
            direction = "🟢 <b>LONG</b>" if bias == "LONG" else "🔴 <b>SHORT</b>"
            quality = escape(str(item.get("quality_label", "—")))
            cards.append(
                f"\\n<b>{symbol}</b>  {direction}\\n"
                f"⭐ کیفیت: <b>{quality} {item.get('quality_score', 0)}/100</b> | "
                f"امتیاز: <b>{item.get('score', 0)}/5</b>\\n"
                f"🎯 ورود: <code>{item.get('entry', '—')}</code>\\n"
                f"🛑 حد ضرر: <code>{item.get('stop_loss', '—')}</code>\\n"
                f"هدف ۱: <code>{item.get('take_profit_1', '—')}</code>\\n"
                f"هدف ۲: <code>{item.get('take_profit_2', '—')}</code>\\n"
            )
        body = "".join(cards)
        if len(signals) > 10:
            body += f"\\nو {len(signals) - 10} نماد دیگر در داشبورد."
    footer = (
        "\\n\\n⚠️ این خروجی تحلیل خودکار است، نه توصیه مالی یا تضمین سود. "
        "قبل از هر تصمیم، قیمت و شرایط بازار را بررسی کن."
    )
    message = header + body + footer
    for chat_id in chat_ids:
        api("sendMessage", {
            "chat_id": chat_id,
            "text": message[:4000],
            "parse_mode": "HTML",
            "disable_web_page_preview": "true",
        })
        print(f"SUCCESS: Telegram report sent to chat {chat_id}.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"TELEGRAM_SEND_FAILED: {type(exc).__name__}: {exc}")
        raise SystemExit(1)
