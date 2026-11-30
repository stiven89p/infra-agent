"""Canal Telegram con long polling (Bot API oficial vía python-telegram-bot)."""
import asyncio
import logging

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from app import agent, config

log = logging.getLogger("bot")

AYUDA = (
    "Soy *InfraBot*, asistente de Infraestructura de TI.\n\n"
    "• *Preguntas conceptuales* (respondo con el corpus y cito documento y página):\n"
    "  _¿Qué es un error budget?_  _¿Qué modelos de servicio define NIST?_\n"
    "• *Cálculos de disponibilidad/SLA*:\n"
    "  _¿Cuánto downtime al mes permite 99,95 %?_\n"
    "  _3 servidores de 99 % en paralelo_   _MTBF 1000 h y MTTR 4 h_\n\n"
    "En CPU la respuesta puede tardar unos segundos."
)


async def _typing(chat, stop: asyncio.Event):
    """Mantiene visible 'escribiendo…' (Telegram la borra a los ~5 s)."""
    while not stop.is_set():
        await chat.send_action(ChatAction.TYPING)
        try:
            await asyncio.wait_for(stop.wait(), timeout=4)
        except asyncio.TimeoutError:
            pass


async def cmd_start(update: Update, _: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_markdown(AYUDA)


async def on_message(update: Update, _: ContextTypes.DEFAULT_TYPE):
    q = update.message.text or ""
    user = f"tg:{update.effective_user.id}"
    stop = asyncio.Event()
    typing = asyncio.create_task(_typing(update.effective_chat, stop))
    try:
        # el agente es síncrono (llamadas HTTP a Ollama): se ejecuta en un hilo
        r = await asyncio.to_thread(agent.responder, q, user)
        texto = r.texto
    except Exception:
        log.exception("error respondiendo")
        texto = "Ocurrió un error interno procesando tu mensaje. Inténtalo de nuevo."
    finally:
        stop.set()
        await typing
    for i in range(0, len(texto), 4000):  # límite de 4096 caracteres por mensaje
        await update.message.reply_text(texto[i:i + 4000])


def run():
    if not config.TELEGRAM_BOT_TOKEN:
        raise SystemExit("Falta TELEGRAM_BOT_TOKEN en .env")
    app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler(["start", "ayuda", "help"], cmd_start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    log.info("Bot iniciado (long polling)")
    app.run_polling(allowed_updates=Update.ALL_TYPES)
