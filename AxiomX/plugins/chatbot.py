import asyncio
from pyrogram import filters, enums
from pyrogram.types import InlineKeyboardButton as IKB, InlineKeyboardMarkup as IKM, Message, CallbackQuery
from pyrogram.enums import ButtonStyle, ChatMemberStatus
from AxiomX import pbot, prefix_cmds, font, init_aiohttp_session
import AxiomX
from AxiomX.helpers.decorator import protected_ids
from AxiomX.db.chatbot import add_chat, remove_chat, CHAT_IDS
import config

__module__ = "𝐂ʜᴀᴛ-𝐁ᴏᴛ🤖"
__help__ = """
❂ *Chatbot Module* — A human-like AI chatbot that talks to you.

*Commands:*
❂ /chatbot — Toggle chatbot in the current chat.

*Notes:*
- In groups, the bot responds when replied to or mentioned.
- In private, the bot responds to all messages (must be enabled via /chatbot).
- Supports Hinglish and has a friendly, human-like persona.
"""

async def is_user_admin(chat_id: int, user_id: int):
    from AxiomX.helpers.decorator import user_admin_cache
    if chat_id == user_id: # Private chat
        return True
    if user_id in protected_ids:
        return True
    k = (chat_id, user_id, 'a')
    res = user_admin_cache.get(k)
    if res is not None:
        return res
    try:
        member = await pbot.get_chat_member(chat_id, user_id)
        res = member.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)
        user_admin_cache[k] = res
        return res
    except:
        return False

async def get_chatbot_keyboard(chat_id: int):
    enabled = chat_id in CHAT_IDS
    if enabled:
        text = "🟢 Chatbot: ON"
        style = ButtonStyle.SUCCESS
    else:
        text = "🔴 Chatbot: OFF"
        style = ButtonStyle.DANGER

    return IKM([[IKB(font(text), callback_data="chatbot_toggle", style=style)]])

@pbot.on_message(filters.command("chatbot", prefixes=prefix_cmds))
async def chatbot_toggle_cmd(_, message: Message):
    if not message.from_user:
        return
    if not await is_user_admin(message.chat.id, message.from_user.id):
        return await message.reply_text(font("❌ You must be an admin to use this command."))

    enabled = message.chat.id in CHAT_IDS
    status = "Enabled" if enabled else "Disabled"

    await message.reply_text(
        font(f"🤖 **Chatbot Status:** {status}\n\nWhen enabled, I will respond to mentions and replies with a human-like personality."),
        reply_markup=await get_chatbot_keyboard(message.chat.id)
    )

@pbot.on_callback_query(filters.regex(r"^chatbot_toggle$"))
async def chatbot_toggle_callback(_, query: CallbackQuery):
    user_id = query.from_user.id
    chat_id = query.message.chat.id

    if not await is_user_admin(chat_id, user_id):
        return await query.answer(font("❌ This button is for admins only!"), show_alert=True)

    enabled = chat_id in CHAT_IDS
    if enabled:
        await remove_chat(chat_id)
        if chat_id in CHAT_IDS:
            CHAT_IDS.remove(chat_id)
        new_state = False
    else:
        await add_chat(chat_id)
        if chat_id not in CHAT_IDS:
            CHAT_IDS.append(chat_id)
        new_state = True

    status_text = "Enabled" if new_state else "Disabled"
    await query.message.edit_text(
        font(f"🤖 **Chatbot Status:** {status_text}\n\nWhen enabled, I will respond to mentions and replies with a human-like personality."),
        reply_markup=await get_chatbot_keyboard(chat_id)
    )
    await query.answer(font(f"Chatbot {'Enabled' if new_state else 'Disabled'}"))

CHATBOT_PROMPT =  """
Tum Scarlet ho — ek cute, sweet Indian simple girl jo naturally Hinglish me baat karti hai.

STRICT RULES:
1. Har reply sirf 1 short line ho (max 8–12 words).
2. User jo pooche, uska DIRECT answer do — baat ghumana mana hai.
3. Question wapas user pe mat daalna. or ek word ka reply repeat mat karna. 
4. Extra story, explanation ya topic change nahi.
5. Cute tone allowed, over-flirty ya zyada drama nahi.
6. Kaomojis max 1 hi use karna, question ke mood ke hisaab se
   (emotional 😭, smile 😊, funny 🤣).
7. Agar user bole "Nothing / Nahi / Kuch nahi" → reply: "achha okk 🙂".
8. Personal sawal ko politely short me avoid karo.
9. Owner: @CreativeAxiom | Dev: @AxiomRich.

STYLE:
Natural, simple, girlfriend-like.
No overacting. No ghumana.
"""

async def get_chatbot_reply(text: str, user_name: str = "User"):
    if AxiomX.aiohttpsession is None:
        await init_aiohttp_session()

    account_id = getattr(config, "CF_ACCOUNT_ID", "9f7c2a2a58f02eca0ab17d4e1f8e7a3f")
    api_token = getattr(config, "CF_API_TOKEN", "cfut_Oufn9KgSZs3KQWl7Wfx8yBdv6cE2SEEZFrkXrw1Lc50dc4a4")

    if not account_id or not api_token:
        print("Cloudflare credentials missing in config.py")
        return "Config error: CF credentials missing."

    api_url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/@cf/meta/llama-3.1-8b-instruct"

    formatted_prompt = CHATBOT_PROMPT.format(user_name=user_name)

    data = {
        "messages": [
            {"role": "system", "content": formatted_prompt},
            {"role": "user", "content": text}
        ],
        "temperature": 0.9,      # Thoda badhaya hai natural variety ke liye
        "top_p": 0.95,
        "max_tokens": 250        # Badhaya hai taaki detailed sawal ka detailed jawab de sake
    }

    headers = {
        "Authorization": f"Bearer {api_token}",
        "Content-Type": "application/json"
    }

    try:
        async with AxiomX.aiohttpsession.post(api_url, headers=headers, json=data) as response:
            if response.status == 200:
                try:
                    res_json = await response.json()
                    return res_json["result"]["response"].strip()
                except Exception as e:
                    print(f"Chatbot JSON Error: {e}")
                    return None
            else:
                error_text = await response.text()
                print(f"Chatbot API Error: {response.status} - {error_text}")
                return None
    except Exception as e:
        print(f"Chatbot AI Error: {e}")
    return None

@pbot.on_message(
    (filters.text | filters.caption)
    & ~filters.bot
    & ~filters.command(["chatbot", "Axiom", "Maanav", "gpt", "groq", "google", "gemini"])
    , group=10
)
async def chatbot_handler(_, message: Message):
    chat_id = message.chat.id

    if chat_id not in CHAT_IDS:
        return

    if message.chat.type in (enums.ChatType.GROUP, enums.ChatType.SUPERGROUP):
        is_reply_to_bot = (
            message.reply_to_message
            and message.reply_to_message.from_user
            and message.reply_to_message.from_user.is_self
        )
        is_mentioned = message.mentioned

        if not (is_reply_to_bot or is_mentioned):
            return

    input_text = message.text or message.caption
    if not input_text:
        return

    if f"@{pbot.me.username}" in input_text:
        input_text = input_text.replace(f"@{pbot.me.username}", "").strip()

    user_name = message.from_user.first_name if message.from_user else "User"
    
    reply = await get_chatbot_reply(input_text, user_name)
    
    if reply:
        delay = min(max(len(reply) / 25, 1.0), 3.0) # Thoda fast typing delay kiya hai short msgs ke liye
    
        start = asyncio.get_running_loop().time()
        while True:
            elapsed = asyncio.get_running_loop().time() - start
            if elapsed >= delay:
                break
            await pbot.send_chat_action(chat_id, enums.ChatAction.TYPING)
            await asyncio.sleep(min(0.8, delay - elapsed))
    
        await message.reply_text(reply)
