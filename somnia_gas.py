import asyncio
from web3 import Web3
from telegram import Bot, Update
from telegram.ext import Application, CommandHandler, ContextTypes

# --- 1. CONFIGURATION ---
TOKEN = input("🔑 Enter Telegram Bot Token: ").strip()
MY_ID = int(input("👤 Enter Telegram Chat ID: ").strip())
RPC_SOMNIA = "https://api.infra.mainnet.somnia.network"
EXPLORER_URL = "https://explorer.somnia.network"

web3 = Web3(Web3.HTTPProvider(RPC_SOMNIA))

# --- 2. LOGIC ENGINE ---
def get_gas_sync():
    try:
        if web3.is_connected():
            gas_wei = web3.eth.gas_price
            return float(web3.from_wei(gas_wei, 'gwei'))
        return None
    except: return None

def get_gas_meter(gas):
    """Visual Gas Meter & Smart Advice (English)"""
    if gas < 0.05:
        return "🟢 [||||------] EXTREMELY CHEAP", "🔥 Great time for on-chain activities! Mint/Bridge now."
    elif gas < 0.2:
        return "🟡 [||||||----] NORMAL", "✅ Network is stable. Transaction fees are reasonable."
    elif gas < 0.5:
        return "🟠 [||||||||--] MODERATE", "⏳ Slightly congested. Consider waiting if not urgent."
    else:
        return "🔴 [||||||||||] HIGH GAS", "❌ Busy network! Avoid high-fee transactions for now."

# --- 3. MESSAGE HANDLERS ---

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    gas = get_gas_sync()
    if gas:
        meter, advice = get_gas_meter(gas)
        msg = (
            f"👋 **Welcome to Somnia Pulse!**\n\n"
            f"⛽ Current Gas: `{gas:.6f}` Gwei\n"
            f"📊 Status: {meter}\n"
            f"💡 **Advice:** {advice}\n\n"
            f"🔗 [View on Explorer]({EXPLORER_URL})"
        )
        await update.message.reply_text(msg, parse_mode='Markdown')

async def auto_report_gas(context: ContextTypes.DEFAULT_TYPE):
    gas = get_gas_sync()
    if gas is not None:
        meter, advice = get_gas_meter(gas)
        msg = (
            f"🌐 **SOMNIA NETWORK PULSE**\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"⛽ **Gas Price:** `{gas:.6f}` Gwei\n"
            f"📊 **Status:** {meter}\n"
            f"💡 **Strategy:** {advice}\n\n"
            f"🔗 [Open Explorer]({EXPLORER_URL})"
        )
        await context.bot.send_message(chat_id=MY_ID, text=msg, parse_mode='Markdown')

# --- 4. EXECUTION ---
def main():
    print("🚀 Somnia Pulse Bot is starting...")
    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start_command))

    job_queue = application.job_queue
    job_queue.run_repeating(auto_report_gas, interval=60, first=1)

    print("✅ System Ready! Send /start to your bot on Telegram.")
    application.run_polling()

if __name__ == "__main__":
    main()