import discord
from discord.ext import tasks
import random
import os
import re

# ─────────────────────────────────────────────
#  CREDENTIALS — token is stored as a Replit Secret (DISCORD_BOT_TOKEN)
# ─────────────────────────────────────────────
DISCORD_TOKEN = os.environ["DISCORD_BOT_TOKEN"]

CHANNEL_IDS = [
    1527892219502002278,
    1529170223691862196,
    1529176792152412341,
]

PHRASES = [
    "Siwoo is dumbass",
    "Sigma Rizz",
    "Wtf",
    "Bruh",
]

# ─────────────────────────────────────────────
#  CONTEXT → EMOJI MAPPING
#  Each entry: (keywords_regex, [standard emoji candidates], [custom emoji name hints])
#  Keywords are matched case-insensitively against the message text.
# ─────────────────────────────────────────────
CONTEXT_MAP = [
    # Funny / lol
    (r"\b(lol|lmao|lmfao|haha|hehe|funny|hilarious|💀|skull|bruh|💀)\b",
     ["😂", "🤣", "💀", "😹", "😆"],
     ["lol", "lmao", "skull", "dead", "funny", "kek", "pepelol"]),

    # Hype / exciting
    (r"\b(hype|lets go|let'?s go|yooo+|goat|fire|banger|w+|insane|crazy|dope|epic)\b",
     ["🔥", "🗣️", "💯", "🚀", "😤", "⚡"],
     ["fire", "hype", "goat", "pepehype", "pog", "pogchamp", "w"]),

    # Agreement / yes
    (r"\b(yes|yeah|yep|yup|agree|true|facts|real|based|fr|forsure|exactly|absolutely|correct|right)\b",
     ["👍", "✅", "💯", "🤝", "👏"],
     ["yes", "based", "agree", "facts", "true", "pepeyes"]),

    # Disagreement / no
    (r"\b(no|nope|nah|disagree|wrong|false|cap|bs|bullshit|lie|lying)\b",
     ["👎", "❌", "🙅", "😒"],
     ["no", "nah", "cap", "wrong", "pepeno", "feelsbad"]),

    # Sad / negative
    (r"(?:\b(sad|rip|oof|damn|unfortunate|miss|cry|crying|depressed|lonely|hurt|pain)\b|:\()",
     ["😢", "😭", "💔", "😔", "🥺"],
     ["sad", "rip", "oof", "cry", "feelsbadman", "pepesad", "peeposad"]),

    # Angry / frustrated
    (r"\b(mad|angry|wtf|what the (fuck|heck)|annoyed|frustrated|hate|rage|bruh|ugh)\b",
     ["😤", "😡", "🤬", "💢", "😠"],
     ["mad", "angry", "rage", "wtf", "angy", "peperage"]),

    # Love / wholesome
    (r"\b(love|heart|wholesome|cute|adorable|sweet|beautiful|gorgeous|❤️|<3)\b",
     ["❤️", "🥰", "😍", "💕", "🫶"],
     ["love", "heart", "wholesome", "cute", "aww", "pepeheart"]),

    # Food
    (r"\b(food|eat|hungry|pizza|burger|sushi|ramen|chicken|rice|snack|lunch|dinner|breakfast|yum|delicious|cook|boba|tea|coffee)\b",
     ["😋", "🍕", "🍔", "🍜", "🤤", "🍱"],
     ["food", "hungry", "yum", "eat", "nom", "pepefood"]),

    # Gaming
    (r"\b(game|gaming|play|win|lose|gg|ez|noob|skill|ranked|grind|stream|fps|moba|mmo|controller|console|pc|minecraft|valorant|league|fortnite)\b",
     ["🎮", "🕹️", "👾", "🏆", "💪"],
     ["gg", "ez", "game", "gaming", "noob", "pepega", "monka"]),

    # Surprised / shocked
    (r"\b(wow|omg|oh my god|no way|what|wait|seriously|really|bruh|bro|shocked|insane)\b",
     ["😱", "😮", "🤯", "👀", "😳"],
     ["wow", "shock", "surprised", "omg", "eyes", "pepegazm", "monkas"]),

    # Sleepy / tired
    (r"\b(tired|sleep|sleepy|exhausted|bed|nap|yawn|zzz|night|gn|goodnight)\b",
     ["😴", "💤", "🥱", "😪"],
     ["sleep", "tired", "zzz", "goodnight", "pepesleep"]),

    # Flex / rich / money
    (r"\b(money|rich|flex|cash|bag|broke|expensive|cheap|paid|grind|hustle|\$)\b",
     ["💰", "💸", "🤑", "💵", "😎"],
     ["money", "rich", "bag", "cash", "peepomoney"]),

    # Skill / achievement / win
    (r"\b(win|won|first|clutch|carry|skill|goat|best|ace|champion|pro)\b",
     ["🏆", "🥇", "💪", "👑", "🎉"],
     ["win", "trophy", "crown", "goat", "chad", "pepehands"]),
]

# Fallback pool — used when no context matches
FALLBACK_STANDARD = ["👀", "🗿", "🤔", "✨", "💫", "😌", "🫡", "🤷"]
FALLBACK_CUSTOM_HINTS = ["peepo", "pepe", "kek", "omegaLUL"]


def find_custom_emoji(guild_emojis: list[discord.Emoji], hints: list[str]) -> discord.Emoji | None:
    """Return the first custom emoji whose name contains any of the hints."""
    lower_hints = [h.lower() for h in hints]
    for emoji in guild_emojis:
        if any(hint in emoji.name.lower() for hint in lower_hints):
            return emoji
    return None


def pick_contextual_emoji(text: str, guild_emojis: list[discord.Emoji]) -> discord.Emoji | str:
    """
    Analyse message text and return a contextually relevant emoji.
    Always prioritises custom server emojis; only falls back to standard Unicode
    if the server has no custom emojis at all.
    """
    lower = text.lower()

    for pattern, standard_pool, custom_hints in CONTEXT_MAP:
        if re.search(pattern, lower):
            if guild_emojis:
                # Try a name-matched custom emoji first
                matched = find_custom_emoji(guild_emojis, custom_hints)
                if matched:
                    return matched
                # Context matched but no name match — return any custom emoji
                return random.choice(guild_emojis)
            # No custom emojis on this server — use standard
            return random.choice(standard_pool)

    # No context matched
    if guild_emojis:
        # Try generic hint match, otherwise any custom emoji
        matched = find_custom_emoji(guild_emojis, FALLBACK_CUSTOM_HINTS)
        return matched if matched else random.choice(guild_emojis)

    return random.choice(FALLBACK_STANDARD)


# ─────────────────────────────────────────────
#  BOT SETUP
# ─────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)


@tasks.loop(minutes=20)
async def scheduled_message():
    # Resolve guild emojis from the first available channel
    guild_emojis: list[discord.Emoji] = []
    for cid in CHANNEL_IDS:
        ch = client.get_channel(cid)
        if ch and ch.guild:
            guild_emojis = list(ch.guild.emojis)
            break

    # Pick ONE content for this tick (same message sent to every channel)
    if guild_emojis and random.random() < 0.5:
        content = str(random.choice(guild_emojis))   # Option B: custom emoji
    else:
        content = random.choice(PHRASES)              # Option A: phrase

    timestamp = discord.utils.utcnow().strftime("%H:%M:%S")
    for channel_id in CHANNEL_IDS:
        channel = client.get_channel(channel_id)
        if channel is None:
            print(f"[{timestamp}] [ERROR] Could not find channel {channel_id}.")
            continue
        await channel.send(content, silent=True)
        print(f"[{timestamp}] #{channel.name} → {content!r} (silent)")


@scheduled_message.before_loop
async def before_scheduled():
    await client.wait_until_ready()


@client.event
async def on_ready():
    print(f"Logged in as {client.user} (ID: {client.user.id})")
    print(f"Will message {len(CHANNEL_IDS)} channel(s) every 20 minutes")
    if not scheduled_message.is_running():
        scheduled_message.start()


@client.event
async def on_message(message: discord.Message):
    # Ignore the bot's own messages
    if message.author == client.user:
        return

    guild_emojis = list(message.guild.emojis) if message.guild else []
    print(f"Detected custom emojis: {[e.name for e in guild_emojis]}")

    emoji = pick_contextual_emoji(message.content, guild_emojis)
    await message.add_reaction(emoji)


client.run(DISCORD_TOKEN)