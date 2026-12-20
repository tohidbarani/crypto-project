const REPO_STATS_URL = "https://raw.githubusercontent.com/tohidbarani/crypto-project/main/trade_history.json";
const BUTTON = "📊 نمایش آمار";
const KEYBOARD = {
  keyboard: [[{ text: BUTTON }]],
  resize_keyboard: true,
  is_persistent: true
};

function esc(value) {
  return String(value).replace(/[&<>"]/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));
}

async function telegram(env, method, payload) {
  const response = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/${method}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(payload)
  });
  const result = await response.json();
  if (!response.ok || !result.ok) throw new Error(result.description || `Telegram API error: ${response.status}`);
  return result.result;
}

async function sendText(env, chatId, text, extra = {}) {
  return telegram(env, "sendMessage", {
    chat_id: chatId,
    text,
    parse_mode: "HTML",
    disable_web_page_preview: true,
    ...extra
  });
}

function percentage(value, base) {
  return base ? value / base * 100 : 0;
}

function bar(value, base, width = 10) {
  const filled = Math.max(0, Math.min(width, Math.round(percentage(value, base) / 100 * width)));
  return "▰".repeat(filled) + "▱".repeat(width - filled);
}

function line(label, value, base, icon) {
  const rate = base ? `${percentage(value, base).toFixed(1)}%` : "—";
  return `${icon} <b>${label}</b>  <code>${bar(value, base)}</code>  <b>${value}</b> <i>(${rate})</i>`;
}

async function showStats(env, chatId) {
  let history = {};
  const response = await fetch(REPO_STATS_URL, { cf: { cacheTtl: 0 } });
  if (response.ok) {
    try { history = await response.json(); } catch (_) { history = {}; }
  } else if (response.status !== 404) {
    await sendText(env, chatId, "⚠️ فعلاً نتونستم فایل آمار رو از مخزن دریافت کنم.", { reply_markup: KEYBOARD });
    return;
  }

  const trades = Object.values(history || {});
  const total = trades.length;
  const resolved = trades.filter(x => ["STOP", "COMPLETED"].includes(String(x.status || "").toUpperCase()));
  const stops = trades.filter(x => String(x.status || "").toUpperCase() === "STOP").length;
  const completed = trades.filter(x => String(x.status || "").toUpperCase() === "COMPLETED").length;
  const open = trades.filter(x => String(x.status || "").toUpperCase() === "OPEN").length;
  const hits = n => trades.filter(x => Boolean(x[`tp${n}_hit`])).length;

  const message = [
    "╭━━━━━━━━━━━━━━━━━━╮",
    "   📊 <b>داشبورد عملکرد سیگنال‌ها</b>",
    "╰━━━━━━━━━━━━━━━━━━╯",
    `📦 کل سیگنال‌ها: <b>${total}</b>   🧾 تعیین‌تکلیف‌شده: <b>${resolved.length}</b>`,
    "━━━━━━━━━━━━━━━━━━",
    "<b>🎯 نرخ لمس اهداف</b> <i>(از معاملات تعیین‌تکلیف‌شده)</i>",
    line("هدف اول", hits(1), resolved.length, "🥇"),
    line("هدف دوم", hits(2), resolved.length, "🥈"),
    line("هدف سوم", hits(3), resolved.length, "🥉"),
    "━━━━━━━━━━━━━━━━━━",
    "<b>📍 وضعیت معاملات</b> <i>(از کل سیگنال‌ها)</i>",
    line("تکمیل هر سه هدف", completed, total, "🟢"),
    line("برخورد به استاپ", stops, total, "🔴"),
    line("در حال پیگیری", open, total, "⏳"),
    "━━━━━━━━━━━━━━━━━━",
    "ℹ️ آمار با آخرین تاریخچه ثبت‌شده در مخزن محاسبه شده است."
  ].join("\n");

  await sendText(env, chatId, message, { reply_markup: KEYBOARD });
}

async function handleTelegram(request, env) {
  const secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token");
  if (!secret || secret !== env.WEBHOOK_SECRET) return new Response("Unauthorized", { status: 401 });

  const update = await request.json();
  const message = update.message;
  if (!message || !message.chat || !message.chat.id) return new Response("OK");

  const chatId = message.chat.id;
  const text = (message.text || "").trim();

  if (text === "/start" || text.startsWith("/start@")) {
    await sendText(env, chatId,
      "سلام! 👋\nگزارش تحلیل‌ها طبق برنامه ارسال می‌شه. هر زمان آمار عملکرد رو خواستی، دکمه زیر رو بزن.",
      { reply_markup: KEYBOARD }
    );
  } else if (text === BUTTON || text === "/stats" || text === "آمار") {
    await showStats(env, chatId);
  }
  return new Response("OK");
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (url.pathname === "/setup" && request.method === "GET") {
      if (!env.SETUP_KEY || request.headers.get("Authorization") !== `Bearer ${env.SETUP_KEY}`) {
        return new Response("Unauthorized", { status: 401 });
      }
      const webhookUrl = `${url.origin}/telegram`;
      const result = await telegram(env, "setWebhook", {
        url: webhookUrl,
        secret_token: env.WEBHOOK_SECRET,
        allowed_updates: ["message"],
        drop_pending_updates: false
      });
      return Response.json({ ok: true, webhook: webhookUrl, telegram: result });
    }

    if (url.pathname === "/telegram" && request.method === "POST") {
      try {
        return await handleTelegram(request, env);
      } catch (error) {
        return new Response("Webhook error", { status: 200 });
      }
    }

    return new Response("XT Telegram stats worker is running.");
  }
};
