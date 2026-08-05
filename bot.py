
import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request
import uvicorn
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

load_dotenv()
TOKEN=os.getenv("BOT_TOKEN")
CHANNEL=os.getenv("CHANNEL_USERNAME")
verified=set(); acked=set()

app=FastAPI()
tg=Application.builder().token(TOKEN).build()

WELCOME="""👋 Welcome to BManHub!

Before messaging me, please join our official community.

🚀 Crypto
💎 Web3
🎁 Giveaways
🎯 Betting Picks
🎟 Promo Codes

After joining, tap "✅ I've Joined" below."""

def kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 Join Channel",url=f"https://t.me/{CHANNEL.lstrip('@')}")],
        [InlineKeyboardButton("✅ I've Joined",callback_data="verify")]
    ])

async def start(update:Update,ctx:ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WELCOME,reply_markup=kb())

async def verify(update:Update,ctx:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    try:
        m=await ctx.bot.get_chat_member(CHANNEL,q.from_user.id)
        if m.status in ("member","administrator","creator"):
            verified.add(q.from_user.id)
            await q.message.reply_text("✅ Verification successful!\n\nYou can now send me a message.")
        else:
            await q.message.reply_text("❌ Please join the channel before sending a message.")
    except:
        await q.message.reply_text("❌ Verification failed. Ensure the bot is an admin in the channel.")

async def incoming(update:Update,ctx:ContextTypes.DEFAULT_TYPE):
    uid=update.effective_user.id
    if uid not in verified:
        await update.effective_message.reply_text("Please use /start and verify first.")
        return
    if uid not in acked:
        acked.add(uid)
        await update.effective_message.reply_text("✅ Message received!\n\nThanks for contacting BManHub.\n\nI'll get back to you as soon as possible.")

tg.add_handler(CommandHandler("start",start))
tg.add_handler(CallbackQueryHandler(verify))
tg.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND,incoming))

@app.on_event("startup")
async def startup():
    await tg.initialize()
    await tg.start()
    url=os.environ["RENDER_EXTERNAL_URL"]+"/"+TOKEN
    await tg.bot.set_webhook(url)

@app.post("/{token}")
async def webhook(token:str,request:Request):
    if token!=TOKEN: return {"ok":False}
    data=await request.json()
    update=Update.de_json(data,tg.bot)
    await tg.process_update(update)
    return {"ok":True}

@app.get("/")
async def root():
    return {"status":"BManHub Bot Running"}

if __name__=="__main__":
    uvicorn.run(app,host="0.0.0.0",port=int(os.getenv("PORT",10000)))
