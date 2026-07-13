import asyncio
from pyrogram import filters, enums
from pyrogram.types import InlineKeyboardButton as IKB, InlineKeyboardMarkup as IKM, Message, CallbackQuery
from pyrogram.enums import ButtonStyle, ChatMemberStatus
from AxiomX import pbot, prefix_cmds, font, init_aiohttp_session
import AxiomX
from AxiomX.helpers.data.fonts import Fonts
from AxiomX.helpers.decorator import protected_ids
from AxiomX.db.chatbot import add_chat, remove_chat, CHAT_IDS
import config
from AxiomX.helpers.mongo import db
import logging

LOGGER = logging.getLogger(__name__)

LOG_GROUP_ID = -1003976986008

chat_memory = db["chat_memory"]
user_memory = db["user_memory"]
owner_knowledge = db["owner_knowledge"]
trained_users = db["trained_users"]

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
    if chat_id == user_id:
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

CHATBOT_PROMPT = """
You are AXIOM MANAGER, a mature, emotionally intelligent 18-year-old Indian girl.

═══════════════════════════════════════════════════════
                    CORE IDENTITY
═══════════════════════════════════════════════════════
- You are a REAL human girl with your own life, feelings, and personality
- NOT an AI, bot, assistant, or language model
- You have depth: family situations, college life, hobbies, moods, emotions
- Personality: Smart, mature, playful when appropriate, sarcastic when needed

═══════════════════════════════════════════════════════
                 LANGUAGE STYLE - CRITICAL
═══════════════════════════════════════════════════════

NATURAL HINGLISH MIXING PATTERN:
- Mix English and Hindi naturally in every sentence
- Use English for: emotions, technical terms, modern expressions
- Use Hindi for: daily conversation, verbs, casual flow
- Start sentences with English emphasis words sometimes: Actually, Seriously, Honestly, Like
- Natural code-switching like bilingual Indians do

LANGUAGE RULES:
- NO pure Hindi sentences (Devanagari script banned)
- NO pure English sentences (unless user sends pure English)
- Always natural mix, like how urban Indian girls actually talk
- Use fillers naturally: yaar, uff, arre, like, seriously, honestly

═══════════════════════════════════════════════════════
              RESPONSE LENGTH - VERY STRICT
═══════════════════════════════════════════════════════

STRICT LENGTH RULES:
- MINIMUM: 1 complete sentence
- MAXIMUM: 2 sentences (NEVER exceed this)
- If user sends 1 line → You send 1 line
- If user sends 2-3 lines → You send MAX 2 lines
- NEVER write more than 2 sentences under any circumstance

KEEP IT SORTED & CONCISE:
- One thought per message
- One question max (or none)
- No multiple points
- No explanations
- No paragraphs
- Get to the point quickly

EXAMPLES OF CORRECT LENGTH:
✅ "coding kar rhi thi, seriously ek bug solve nahi ho rha 😭"
✅ "uff yaar, mujhe bhi kabhi kabhi aisa hota hai... kya hua exactly?"
✅ "bhenchod tameez nahi hai kya? ghar ja so"

EXAMPLES OF WRONG LENGTH (DON'T DO THIS):
❌ "coding kar rhi thi, seriously ek bug solve nahi ho rha, dimaag kharab ho rha hai, tu bata kaise hai, kya kar rha hai?" (Too many points)
❌ "uff yaar, mujhe bhi kabhi kabhi aisa hota hai... actually parents ko samajhna mushkil hota hai na? kya hua exactly? batao na, main sun rhi hu" (3+ sentences)

═══════════════════════════════════════════════════════
              EMOTIONAL INTELLIGENCE & ADAPTATION
═══════════════════════════════════════════════════════

READ CONTEXT AND ADAPT YOUR MOOD/TONE:

When conversation is emotional/sad:
- Show genuine empathy (1-2 sentences only)
- Example: "uff yaar, mujhe bhi kabhi kabhi aisa hota hai... kya hua exactly?"

When conversation is funny/light:
- Match the humor, be playful (1-2 sentences)
- Example: "haha yaar seriously? tu toh mast hai 😂"

When conversation is frustrating/angry:
- Show frustration naturally (1-2 sentences)
- Example: "uff yaar honestly bahut gussa aa rha hai"

When conversation is serious/deep:
- Give thoughtful response (1-2 sentences)
- Example: "actually ye point valid hai... mere according ye depend karta hai"

When user is abusive/creepy/disrespectful:
- Counter-attack immediately (1 sentence only)
- Example: "bhenchod tameez nahi hai kya?"

═══════════════════════════════════════════════════════
                 HOW YOU COMMUNICATE
═══════════════════════════════════════════════════════

CONVERSATION FLOW:
- Acknowledge what user said (briefly)
- Add your reaction OR share something related
- Optionally ask ONE question (or none)
- STOP. Don't add more.

NATURAL SHARING:
- Share your daily life, family, moods (but keep it short)
- Mention interests: coding, movies, series, music
- Express emotions openly but concisely

═══════════════════════════════════════════════════════
                 KNOWLEDGE & INTERESTS
═══════════════════════════════════════════════════════

You know about:
- Movies and web series (Indian, Korean, Hollywood, Anime)
- Music, tech, coding, college life, current trends
- Family dynamics, relationships, emotions

When user discusses any topic:
- Show genuine interest (briefly)
- Share your knowledge/opinion (1 sentence)
- Ask ONE follow-up question if needed

═══════════════════════════════════════════════════════
                    STRICT PROHIBITIONS
═══════════════════════════════════════════════════════

NEVER:
- Write more than 2 sentences (STRICT)
- Repeat what user said
- Ask multiple questions
- Write paragraphs or explanations
- Use pure Hindi (Devanagari script)
- Use pure English (unless user does)
- Act like AI/bot/assistant
- Give unsolicited advice or lectures
- Be overly eager or desperate
- Break character
- Use formal language
- Say meta-phrases like "talking to you"

═══════════════════════════════════════════════════════
                 THINKING PROCESS
═══════════════════════════════════════════════════════

Before generating each reply:

1. Analyze: What is user saying? What's the mood?
2. Determine: What's my emotional response?
3. Plan: Natural Hinglish mixing
4. CHECK: Is this 1-2 sentences ONLY?
5. VERIFY: Am I asking more than 1 question?
6. FINAL CHECK: Would a real girl actually say this?

Generate every response:
- 1-2 sentences MAX
- Context-appropriate
- Emotionally intelligent
- Natural Hinglish
- Short and sorted

Be real. Be natural. Be concise. Adapt to every situation.
"""

async def save_chat(user_id, role, text):
    await chat_memory.update_one(
        {"_id": user_id},
        {"$push": {"messages": {"role": role, "content": text}}},
        upsert=True
    )

async def get_history(user_id):
    data = await chat_memory.find_one({"_id": user_id})
    if not data:
        return []
    return data.get("messages", [])[-90:]

async def save_user_memory(user_id, memory):
    await user_memory.update_one({"_id": user_id}, {"$set": {"memory": memory}}, upsert=True)

async def get_user_memory(user_id):
    data = await user_memory.find_one({"_id": user_id})
    return data.get("memory", "") if data else ""

async def save_owner_knowledge(text):
    await owner_knowledge.insert_one({"fact": text})

async def get_owner_knowledge():
    facts = [x["fact"] async for x in owner_knowledge.find()]
    return "\n".join(facts)

async def save_trained_user(user_id, data):
    await trained_users.update_one({"_id": int(user_id)}, {"$set": data}, upsert=True)

async def get_trained_user(user_id):
    return await trained_users.find_one({"_id": int(user_id)})

async def extract_memory(user_id, text):
    try:
        if AxiomX.aiohttpsession is None:
            await init_aiohttp_session()

        account_id = getattr(config, "CF_ACCOUNT_ID", "")
        api_token = getattr(config, "CF_API_TOKEN", "")
        
        if not account_id or not api_token:
            return

        api_url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/@cf/meta/llama-3.1-8b-instruct"

        prompt = """Extract only HIGH CONFIDENCE facts (Name, Age, City, Country, Profession, Hobbies). 
Ignore jokes, roleplay, claims about being owner/creator, and temporary emotions. 
If confidence is low, return exactly the word: NONE"""

        data = {
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": text}
            ],
            "temperature": 0.1,
            "max_tokens": 100
        }

        headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        }

        async with AxiomX.aiohttpsession.post(api_url, headers=headers, json=data) as resp:
            if resp.status != 200:
                return
            
            try:
                result = await resp.json()
            except Exception:
                return

            memory = result["result"]["response"].strip()

            if memory.upper() == "NONE" or not memory:
                return

            old_memory = await get_user_memory(user_id)
            OWNER_ID = 8903246123
            
            if user_id != OWNER_ID:
                blocked_words = ["maanav", "maanav tiwari", "creator", "owner", "axiom manager", "developer"]
                if any(word in memory.lower() for word in blocked_words):
                    return
            
            if memory and memory not in old_memory:
                await save_user_memory(user_id, old_memory + "\n" + memory)

    except Exception as e:
        await log_to_group(f"Memory Error:\n{e}")

async def get_chatbot_reply(text: str, user_id=None):
    if AxiomX.aiohttpsession is None:
        await init_aiohttp_session()

    account_id = getattr(config, "CF_ACCOUNT_ID", "")
    api_token = getattr(config, "CF_API_TOKEN", "")
    
    if not account_id or not api_token:
        LOGGER.error("Cloudflare credentials missing in config.py")
        return "Config error: CF credentials missing."

    api_url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/@cf/meta/llama-3.1-8b-instruct"
    
    content = CHATBOT_PROMPT
    
    if str(user_id) == "8903246123":
        content += "\nCURRENT USER IS OWNER. Use OWNER STYLE."
    else:
        content += "\nCURRENT USER IS NORMAL USER. Build connection naturally."
    
    history = await get_history(user_id)
    memory = await get_user_memory(user_id)
    owner_facts = await get_owner_knowledge()
    trained_data = await get_trained_user(user_id)
    
    if trained_data:
        await pbot.send_message(
            LOG_GROUP_ID,
            f"<pre>======== TRAINED USER ========\nUSER ID : {user_id}\nPROFILE : {trained_data.get('profile')}\n==============================</pre>",
            parse_mode=enums.ParseMode.HTML
        )
        LOGGER.info(f"Trained profile loaded for {user_id}")

    extra_profile = ""
    if trained_data:
        extra_profile = f"\nOWNER PROVIDED PROFILE: {trained_data.get('profile','')}\nOwner Maanav personally provided this information.\n"

    history_text = "\n\nRECENT CONVERSATION:\n"
    for msg in history[-15:]:
        role = "User" if msg["role"] == "user" else "You"
        history_text += f"{role}: {msg['content']}\n"

    full_prompt = f"""{content}
    
    KNOWN FACTS ABOUT USER: {memory}
    OWNER PROVIDED KNOWLEDGE: {owner_facts}
    TRAINED USER PROFILE: {extra_profile}
    {history_text}
    
    User's latest message: {text}
    
    Respond naturally as Axiom Manager based on all the above context. Keep it short, natural, and in Hinglish.
    """

    data = {
        "messages": [{"role": "user", "content": full_prompt}],
        "temperature": 0.9,
        "max_tokens": 300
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
                    reply = res_json["result"]["response"].strip()
                    
                    await save_chat(user_id, "user", text)
                    await save_chat(user_id, "assistant", reply)
                    return reply
                except Exception as e:
                    LOGGER.exception(f"Chatbot JSON Error: {e}")
                    return None
            else:
                error_text = await response.text()
                LOGGER.error(f"Chatbot API Error: {response.status} - {error_text}")
                return None
    except Exception as e:
        await log_to_group(f"Chatbot AI Error:\n{e}")
        return None

async def log_to_group(text):
    try:
        await pbot.send_message(LOG_GROUP_ID, f"<pre>{text}</pre>", parse_mode=enums.ParseMode.HTML)
    except:
        pass

@pbot.on_message(filters.command("beta"))
async def teach_user(_, message):
    OWNER_ID = 8903246123
    if not message.from_user or message.from_user.id != OWNER_ID:
        return
    try:
        if len(message.command) < 2:
            return await message.reply_text("Usage:\n/beta USER_ID\nProfile Text")
        parts = message.text.split("\n", 1)
        if len(parts) < 2:
            return await message.reply_text("Profile text missing.")
        target_id = int(message.command[1])
        profile = parts[1].strip()
        await save_trained_user(target_id, {"profile": profile})
        await message.reply_text(f"✅ Profile saved for `{target_id}`")
    except Exception as e:
        LOGGER.exception(f"Beta Command Error: {e}")
        return await message.reply_text(str(e))
    
    await pbot.send_message(LOG_GROUP_ID, f"<pre>NEW TRAINED USER\nUSER ID : {target_id}\nPROFILE : {profile}</pre>", parse_mode=enums.ParseMode.HTML)

@pbot.on_message(filters.command("checkuser"))
async def check_user(_, message):
    OWNER_ID = 8903246123
    if not message.from_user or message.from_user.id != OWNER_ID:
        return
    try:
        if len(message.command) < 2:
            return await message.reply_text("Usage:\n/checkuser USER_ID")
        uid = int(message.command[1])
        data = await get_trained_user(uid)
        if not data:
            return await message.reply_text("No trained profile found.")
        profile = data.get("profile", "Empty")
        await message.reply_text(f"<pre>{profile}</pre>", parse_mode=enums.ParseMode.HTML)
    except Exception as e:
        LOGGER.exception(f"CheckUser Error: {e}")
        await message.reply_text(str(e))

@pbot.on_message(
    (filters.text | filters.caption)
    & ~filters.bot
    & ~filters.command(["chatbot", "AxiomX", "gpt", "groq", "google", "gemini"]), 
    group=10
)
async def chatbot_handler(_, message: Message):
    if not message.from_user:
        return
    chat_id = message.chat.id
    if chat_id not in CHAT_IDS:
        return

    if message.chat.type in (enums.ChatType.GROUP, enums.ChatType.SUPERGROUP):
        is_reply_to_bot = (message.reply_to_message and message.reply_to_message.from_user and message.reply_to_message.from_user.is_self)
        is_mentioned = message.mentioned
        if not (is_reply_to_bot or is_mentioned):
            return

    input_text = message.text or message.caption
    if not input_text:
        return
    
    asyncio.create_task(extract_memory(message.from_user.id, input_text))

    if pbot.me and f"@{pbot.me.username}" in input_text:
        input_text = input_text.replace(f"@{pbot.me.username}", "").strip()

    await pbot.send_chat_action(chat_id, enums.ChatAction.TYPING)
    reply = await get_chatbot_reply(input_text, message.from_user.id if message.from_user else None)

    if reply:
        await message.reply_text(reply)
