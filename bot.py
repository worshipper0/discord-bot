import discord
from discord.ext import commands, tasks
from discord.ui import Select, View
import random
import asyncio
import json
import os
import sqlite3
from collections import defaultdict
from datetime import datetime, timedelta
import traceback
import time

import os
TOKEN = os.getenv('DISCORD_TOKEN')

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ===== CONFIG =====
CHANNEL_CONFIGS = {
    1457599493192028181: {"min_players": 4, "max_players": 4, "name": "4-player Game"},
    1457606846306320447: {"min_players": 8, "max_players": 8, "name": "8-player Game"}
}

GAME_LOG_CHANNEL_ID = 1457665798842876025  # Your game log channel
GUESSING_TIME = 60  # 60 seconds for impostor to guess creator

ROUNDS = 3
TIME_PER_TURN = 30
START_DELAY = 15  # 15 seconds before first turn
VOTING_TIME = 60  # 1 minute voting time
CLUES_REVIEW_TIME = 15  # 15 seconds for clues review
ROUND_DELAY = 5  # 5 seconds delay between rounds

# Stale game timeout (2 hours)
STALE_GAME_TIMEOUT = 7200  # seconds = 2 hours

# ===== CREATORS LIST =====
CREATORS = [
    "39daph", "Alexandra Botez", "Alinity", "Amouranth", "Andrea Botez",
    "AngelsKimi", "Ariasaki", "BrookeAB", "Cinna", "Emiru", "ExtraEmily",
    "Fanfan", "Fuslie", "Hyoon", "iGumdrop", "JustaMinx", "Kyedae",
    "LilyPichu", "Maya Higa", "QTCinderella", "QuarterJade", "Sakura",
    "Sommerset", "Starsmitten", "STPeach", "StrawberryTabby", "Supcaitlin",
    "Susu", "Sweet Anita", "Syanne", "Sydeon", "TinaKitten", "Pokimane",
    "Valkyrae", "xChocoBars", "Yvonnie", "Alissa Violet", "Anna Cramling",
    "Azzyland", "Bella Poarch", "Belle Delphine", "Brooke Monk", "Celine Dept",
    "Corinna Kopf", "Emma Langevin", "Hannahowo", "Heyimbee", "Lauren Alexis",
    "Loserfruit", "Neekolul", "SSSniperwolf", "Sara Saffari", "Sommer Ray",
    "Tara Yummy", "Talia Mar"
]

# ===== CREATOR IMAGES =====
CREATOR_IMAGES = {
    "39daph": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918074299875561/IMG_7535.png",
    "Alexandra Botez": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918074882887900/IMG_7536.png",
    "Alinity": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918075327352945/IMG_7537.jpg",
    "Amouranth": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918075906035816/IMG_7538.jpg",
    "Andrea Botez": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918076497559764/IMG_7539.png",
    "AngelsKimi": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918076875178207/IMG_7540.png",
    "Ariasaki": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918077206266127/IMG_7541.jpg",
    "BrookeAB": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918077550334068/IMG_7542.png",
    "Cinna": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918078041198704/IMG_7543.png",
    "Emiru": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918078431133772/IMG_7544.jpg",
    "ExtraEmily": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918098610061393/IMG_7545.png",
    "Fanfan": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918098987552881/IMG_7546.png",
    "Fuslie": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918099612242033/IMG_7547.jpg",
    "Hyoon": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918099972948171/IMG_7548.png",
    "iGumdrop": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918100304560148/IMG_7549.jpg",
    "JustaMinx": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918100614807645/IMG_7550.jpg",
    "Kyedae": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918100946288651/IMG_7551.jpg",
    "LilyPichu": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918101562724405/IMG_7552.png",
    "Maya Higa": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918102082682920/IMG_7554.png",
    "QTCinderella": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918102447718452/IMG_7555.jpg",
    "QuarterJade": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918118708903990/IMG_7556.png",
    "Sakura": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918119283790008/IMG_7557.jpg",
    "Sommerset": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918119837171944/IMG_7558.png",
    "Starsmitten": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918120336425095/IMG_7559.jpg",
    "STPeach": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918121028489471/IMG_7560.jpg",
    "StrawberryTabby": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918121531805954/IMG_7561.webp",
    "Supcaitlin": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918122320199768/IMG_7562.png",
    "Susu": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918122722988226/IMG_7563.jpg",
    "Sweet Anita": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918123217912042/IMG_7564.jpg",
    "Syanne": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918123645735076/IMG_7565.jpg",
    "Sydeon": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918144470323281/IMG_7566.jpg",
    "TinaKitten": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918144709656662/IMG_7567.webp",
    "Pokimane": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918144944541843/IMG_7568.jpg",
    "Valkyrae": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918145221103697/IMG_7569.jpg",
    "xChocoBars": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918145556906004/IMG_7570.jpg",
    "Yvonnie": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918145837928553/IMG_7571.png",
    "Alissa Violet": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918146173206709/IMG_7572.png",
    "Anna Cramling": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918146919927963/IMG_7573.jpg",
    "Azzyland": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918147192422585/IMG_7575.jpg",
    "Bella Poarch": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918147435827340/IMG_7576.jpg",
    "Brooke Monk": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918182797873366/IMG_7577.png",
    "Celine Dept": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918183083344064/IMG_7578.webp",
    "Corinna Kopf": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918183368429821/IMG_7580.jpg",
    "Emma Langevin": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918183812894946/IMG_7581.jpg",
    "Hannahowo": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918184215679120/IMG_7582.jpg",
    "Heyimbee": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918184538505257/IMG_7583.jpg",
    "Lauren Alexis": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918184916123863/IMG_7585.jpg",
    "Loserfruit": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918185213792299/IMG_7586.png",
    "Neekolul": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918185557983374/IMG_7587.png",
    "SSSniperwolf": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918185914503200/IMG_7594.png",
    "Sara Saffari": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918196144410798/IMG_7595.png",
    "Sommer Ray": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918196735676683/IMG_1099.jpg",
    "Tara Yummy": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918197138194536/IMG_7597.png",
    "Talia Mar": "https://cdn.discordapp.com/attachments/1410497473033801848/1457918197591183362/IMG_7598.jpg"
}

DEFAULT_CREATOR_IMAGE = "https://cdn.discordapp.com/attachments/1410497473033801848/1457918196735676683/IMG_1099.jpg"

def get_creator_image(creator_name):
    """Get the image URL for a creator (returns default if not found)"""
    name_lower = creator_name.lower()
    
    if creator_name in CREATOR_IMAGES:
        return CREATOR_IMAGES[creator_name]
    
    for name, url in CREATOR_IMAGES.items():
        if name.lower() == name_lower:
            return url
    
    if "sommerset" in name_lower:
        return CREATOR_IMAGES.get("Sommerset", DEFAULT_CREATOR_IMAGE)
    elif "starsmitten" in name_lower:
        return CREATOR_IMAGES.get("Starsmitten", DEFAULT_CREATOR_IMAGE)
    elif "stpeach" in name_lower or "st.peach" in name_lower:
        return CREATOR_IMAGES.get("STPeach", DEFAULT_CREATOR_IMAGE)
    elif "strawberrytabby" in name_lower:
        return CREATOR_IMAGES.get("StrawberryTabby", DEFAULT_CREATOR_IMAGE)
    elif "supcaitlin" in name_lower:
        return CREATOR_IMAGES.get("Supcaitlin", DEFAULT_CREATOR_IMAGE)
    elif "justaminx" in name_lower:
        return CREATOR_IMAGES.get("JustaMinx", DEFAULT_CREATOR_IMAGE)
    elif "qtcinderella" in name_lower:
        return CREATOR_IMAGES.get("QTCinderella", DEFAULT_CREATOR_IMAGE)
    elif "quarterjade" in name_lower:
        return CREATOR_IMAGES.get("QuarterJade", DEFAULT_CREATOR_IMAGE)
    elif "lily pichu" in name_lower or "lilypichu" in name_lower:
        return CREATOR_IMAGES.get("LilyPichu", DEFAULT_CREATOR_IMAGE)
    elif "tinakitten" in name_lower:
        return CREATOR_IMAGES.get("TinaKitten", DEFAULT_CREATOR_IMAGE)
    elif "xchocobars" in name_lower:
        return CREATOR_IMAGES.get("xChocoBars", DEFAULT_CREATOR_IMAGE)
    elif "extraemily" in name_lower:
        return CREATOR_IMAGES.get("ExtraEmily", DEFAULT_CREATOR_IMAGE)
    elif "angelskimi" in name_lower:
        return CREATOR_IMAGES.get("AngelsKimi", DEFAULT_CREATOR_IMAGE)
    elif "ariasaki" in name_lower:
        return CREATOR_IMAGES.get("Ariasaki", DEFAULT_CREATOR_IMAGE)
    
    return DEFAULT_CREATOR_IMAGE

def is_guess_correct(guess, correct_creator):
    """
    Check if the impostor's guess is correct.
    More strict than before - requires close match, not just a single letter.
    """
    guess = guess.strip().lower()
    correct = correct_creator.lower()
    
    # Exact match (case-insensitive)
    if guess == correct:
        return True
    
    # Remove common suffixes/titles for more flexible matching
    guess_clean = guess.replace(" ", "")
    correct_clean = correct.replace(" ", "")
    
    if guess_clean == correct_clean:
        return True
    
    # Check for close matches with Levenshtein distance (fuzzy matching)
    # But not too lenient - only allow small differences
    def levenshtein_distance(s1, s2):
        if len(s1) < len(s2):
            return levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    # Calculate distance between strings
    distance = levenshtein_distance(guess, correct)
    
    # Allow only if the distance is small relative to the length
    # (e.g., at most 2-3 characters off for longer names, 1 for shorter)
    max_allowed_distance = min(3, len(correct) // 4)
    if distance <= max_allowed_distance:
        return True
    
    # Check if guess contains most of the correct name (but not just a single letter)
    # For example: "Sommer" should match "Sommer Ray" but "s" should not
    if guess in correct and len(guess) > 1:
        # Make sure it's not just a single letter or very short fragment
        if len(guess) >= min(4, len(correct) - 2):
            return True
    
    # Check if correct name contains the guess (same rules as above)
    if correct in guess and len(correct) > 1:
        if len(correct) >= min(4, len(guess) - 2):
            return True
    
    # Check for partial matches on individual words
    guess_words = guess.split()
    correct_words = correct.split()
    
    # If guessing multiple words, require most to match
    if len(guess_words) > 1 and len(correct_words) > 1:
        matching_words = sum(1 for gw in guess_words if any(gw == cw or gw in cw or cw in gw for cw in correct_words))
        if matching_words >= min(2, len(guess_words)):
            return True
    
    # For single-word guesses, be more strict
    elif len(guess_words) == 1 and len(guess_words[0]) >= 4:
        guess_word = guess_words[0]
        # Check against each word in the correct name
        for correct_word in correct_words:
            if guess_word == correct_word:
                return True
            # Allow close matches for longer words
            if len(guess_word) >= 4 and len(correct_word) >= 4:
                if guess_word in correct_word or correct_word in guess_word:
                    if min(len(guess_word), len(correct_word)) >= 4:
                        return True
    
    return False

active_games = {}
game_channels = {}
player_in_game = {}
game_locks = {}

def cleanup_stale_games():
    """Clean up any stale game data from memory"""
    current_time = datetime.now()
    stale_channels = []
    cleaned_count = 0
    
    for channel_id, game in list(active_games.items()):
        if "start_time" in game:
            elapsed = (current_time - game["start_time"]).total_seconds()
            if elapsed > STALE_GAME_TIMEOUT:
                stale_channels.append(channel_id)
                cleaned_count += 1
    
    for channel_id in stale_channels:
        if channel_id in active_games:
            del active_games[channel_id]
        if channel_id in game_channels:
            del game_channels[channel_id]
        if channel_id in game_locks:
            del game_locks[channel_id]
        
        for player_id, player_channel_id in list(player_in_game.items()):
            if player_channel_id == channel_id:
                del player_in_game[player_id]
    
    if cleaned_count > 0:
        print(f"🧹 Cleaned up {cleaned_count} stale games")
    
    return cleaned_count

def is_player_in_any_game(user):
    """Check if a user is already in any game"""
    return user.id in player_in_game

def get_player_current_channel(user):
    """Get the channel ID where the user is currently in a game"""
    return player_in_game.get(user.id)

def remove_player_from_all_games(user):
    """Remove a player from all waiting lists and tracking"""
    user_id = user.id
    
    if user_id in player_in_game:
        del player_in_game[user_id]
    
    channels_to_remove = []
    for channel_id, game in list(active_games.items()):
        if user in game["players"]:
            game["players"].remove(user)
            
            if len(game["players"]) == 0:
                channels_to_remove.append(channel_id)
    
    for channel_id in channels_to_remove:
        if channel_id in active_games:
            del active_games[channel_id]
        if channel_id in game_channels:
            del game_channels[channel_id]
        if channel_id in game_locks:
            del game_locks[channel_id]

# Background task for automatic cleanup
@tasks.loop(minutes=5)
async def auto_cleanup():
    """Automatically clean up stale games every 5 minutes"""
    cleaned = cleanup_stale_games()
    if cleaned > 0:
        pass

@bot.event
async def on_ready():
    print(f"Bot logged in as {bot.user}")
    cleanup_stale_games()
    auto_cleanup.start()

@bot.event
async def on_message(message):
    if message.channel.id in game_channels and not message.author.bot:
        channel_lock = game_locks.get(message.channel.id)
        if not channel_lock:
            return await bot.process_commands(message)
        
        async with channel_lock:
            if message.channel.id in active_games:
                game = active_games[message.channel.id]
                players = game.get("players", [])
                
                # Check if this is during clue giving phase
                if ("current_player_index" in game and 
                    "current_round" in game and 
                    game["current_round"] <= ROUNDS and 
                    players and 
                    not game.get("guessing_phase") and 
                    not game.get("secret_votes")):
                    
                    current_player = players[game["current_player_index"]]
                    
                    # If message is from a player who is NOT the current player
                    if message.author in players and message.author != current_player:
                        try:
                            await message.delete()
                            warning_msg = await message.channel.send(
                                f"⏸️ {message.author.mention} It's not your turn! Please wait for {current_player.mention} to give their clue.",
                                delete_after=5
                            )
                        except:
                            pass
                        return
                
                # Check if it's voting phase
                is_voting_phase = "secret_votes" in game
                
                # Check if it's guessing phase
                is_guessing_phase = "guessing_phase" in game and game["guessing_phase"]
                
                # Handle guessing phase - only impostor can speak
                if is_guessing_phase:
                    impostor = game.get("impostor")
                    if message.author != impostor:
                        try:
                            await message.delete()
                            warning_msg = await message.channel.send(
                                f"⏸️ {message.author.mention} Please wait! Only the impostor can guess right now.",
                                delete_after=5
                            )
                        except:
                            pass
                        return
                
                # For non-players during game (spectators)
                if (message.author not in players and 
                    not is_voting_phase and 
                    not is_guessing_phase and
                    message.author.id != bot.user.id):
                    try:
                        await message.delete()
                        try:
                            warning_embed = discord.Embed(
                                title="⏸️ Game in Progress",
                                description=f"A game is currently running in #{message.channel.name}",
                                color=discord.Color.orange()
                            )
                            warning_embed.add_field(name="Please wait", value="Only players can send messages during the game.", inline=False)
                            await message.author.send(embed=warning_embed)
                        except:
                            pass
                    except:
                        pass
                    return
    
    await bot.process_commands(message)

@bot.command()
@commands.has_permissions(administrator=True)
async def force_cleanup(ctx):
    """Force cleanup of stale games (Admin only)"""
    cleaned = cleanup_stale_games()
    if cleaned > 0:
        await ctx.send(f"🧹 Force cleaned {cleaned} stale game(s)")
    else:
        await ctx.send("✅ No stale games found")

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return
    elif isinstance(error, commands.CommandOnCooldown):
        await ctx.send(f"⏰ Please wait {error.retry_after:.1f} seconds before using this command again.", delete_after=5)
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ You don't have permission to use this command.", delete_after=5)
    else:
        print(f"Command error in {ctx.command}: {error}")
        traceback.print_exc()

@bot.command()
async def play(ctx):
    """Join a game"""
    if ctx.channel.id not in CHANNEL_CONFIGS:
        await ctx.send("❌ This channel is not configured for games.", delete_after=5)
        return
    
    config = CHANNEL_CONFIGS[ctx.channel.id]
    
    if ctx.channel.id not in game_locks:
        game_locks[ctx.channel.id] = asyncio.Lock()
    
    async with game_locks[ctx.channel.id]:
        if ctx.channel.id in game_channels:
            await ctx.send("❌ A game is already in progress in this channel!", delete_after=5)
            return
        
        if is_player_in_any_game(ctx.author):
            current_channel_id = get_player_current_channel(ctx.author)
            current_channel = bot.get_channel(current_channel_id)
            
            if current_channel_id == ctx.channel.id:
                await ctx.send(f"❌ You are already in this game! Use `!leave` to exit.", delete_after=5)
            else:
                await ctx.send(f"❌ You are already in a game in {current_channel.mention}! Leave that game first with `!leave` in that channel.", delete_after=5)
            return
        
        if ctx.channel.id not in active_games:
            active_games[ctx.channel.id] = {
                "players": [],
                "host": ctx.author,
                "forfeit": False,
                "game_ended": False,
                "config": config,
                "start_time": datetime.now()
            }
        
        game = active_games[ctx.channel.id]
        
        if ctx.author in game["players"]:
            await ctx.send(f"{ctx.author.mention} you already joined. Use `!leave` to exit.", delete_after=5)
            return
        
        remove_player_from_all_games(ctx.author)
        
        game["players"].append(ctx.author)
        player_in_game[ctx.author.id] = ctx.channel.id
        
        player_count = len(game["players"])
        max_players = config["max_players"]
        
        await ctx.send(f"✅ {ctx.author.mention} joined ({player_count}/{max_players})")
        
        if player_count == config["min_players"]:
            if player_count < max_players:
                await ctx.send(f"🎯 **Minimum players reached!** Waiting for more players... (up to {max_players} total)")
        
        if player_count == max_players:
            game_channels[ctx.channel.id] = True
            await start_game(ctx, game)

@bot.command()
async def leave(ctx):
    """Leave a waiting game"""
    if ctx.channel.id in game_locks:
        async with game_locks[ctx.channel.id]:
            if ctx.channel.id in active_games:
                game = active_games[ctx.channel.id]
                if ctx.author in game["players"]:
                    game["players"].remove(ctx.author)
                    player_count = len(game["players"])
                    max_players = game["config"]["max_players"]
                    
                    if ctx.author.id in player_in_game:
                        del player_in_game[ctx.author.id]
                    
                    await ctx.send(f"✅ {ctx.author.mention} left the game. ({player_count}/{max_players} remaining)")
                    
                    if player_count == 0:
                        del active_games[ctx.channel.id]
                        if ctx.channel.id in game_channels:
                            del game_channels[ctx.channel.id]
                        if ctx.channel.id in game_locks:
                            del game_locks[ctx.channel.id]
                        await ctx.send("🗑️ Game cleared.")
                else:
                    await ctx.send("You're not in a game.", delete_after=5)
            else:
                await ctx.send("No active game.", delete_after=5)
    else:
        await ctx.send("No active game.", delete_after=5)

async def start_game(ctx, game):
    """Start the game with proper error handling"""
    config = game["config"]
    players = game["players"]
    creator = random.choice(CREATORS)
    impostor = random.choice(players)
    
    game["creator"] = creator
    game["impostor"] = impostor
    game["current_round"] = 1
    game["current_player_index"] = 0
    game["clues"] = {player: [] for player in players}
    game["votes"] = {}
    game["dm_failed"] = []
    
    for player in players:
        try:
            if player == impostor:
                embed = discord.Embed(
                    title="🎭 YOU ARE THE IMPOSTOR",
                    description="You do NOT know the creator.\nBlend in with other players!",
                    color=discord.Color.red()
                )
                embed.add_field(name="Goal", value="Survive 3 rounds without being voted out", inline=False)
                embed.add_field(name="Strategy", value="• Listen to other players' clues\n• Give vague but believable clues\n• Don't be too obvious", inline=False)
                await player.send(embed=embed)
            else:
                embed = discord.Embed(
                    title=f"🎯 CREATOR: **{creator}**",
                    description="Give 1-3 word clues related to this creator.",
                    color=discord.Color.green()
                )
                embed.add_field(name="Rules", value="• 1-3 words per clue\n• 30 seconds per turn", inline=False)
                embed.add_field(name="Strategy", value="• Be creative with clues\n• Avoid obvious giveaways\n• Watch for suspicious players\n• Remember: one impostor among you!", inline=False)
                await player.send(embed=embed)
        except:
            game["dm_failed"].append(player)
    
    start_embed = discord.Embed(
        title=f"🎮 GAME STARTED - {config['name']}",
        description=f"**{len(players)} players** | **{ROUNDS} rounds** | **{TIME_PER_TURN}s per turn**\n\n🎭 **1 Impostor among you!**",
        color=discord.Color.blue()
    )
    start_embed.add_field(name="📩 CHECK YOUR DMs!", value="Your role (Creator or Impostor) has been sent to your DMs!", inline=False)
    
    if game["dm_failed"]:
        failed_players = ", ".join([p.mention for p in game["dm_failed"]])
        start_embed.add_field(name="⚠️ DM FAILED", value=f"Could not DM: {failed_players}\nPlease enable DMs!", inline=False)
    
    start_embed.add_field(name="Rules", value="• 1-3 words per clue\n• 30 seconds per turn\n• 3 rounds total", inline=False)
    start_embed.add_field(name="Spectators", value="Please don't send messages during the game", inline=False)
    start_embed.add_field(name="Voting", value=f"After 3 rounds, vote for the impostor.\n**{VOTING_TIME} seconds** to vote\nTie = Impostor wins!", inline=False)
    start_embed.add_field(name="🎭 Impostor's Last Chance", value="If impostor is voted out, they get 60 seconds to guess the creator!", inline=False)
    
    start_msg = await ctx.send(embed=start_embed)
    
    start_time = time.time()
    for i in range(START_DELAY, -1, -1):
        try:
            elapsed = time.time() - start_time
            remaining = max(0, START_DELAY - int(elapsed))
            
            await start_msg.edit(embed=discord.Embed(
                title=f"🎮 GAME STARTED - {config['name']}",
                description=f"**{len(players)} players** | **{ROUNDS} rounds** | **{TIME_PER_TURN}s per turn**\n\n🎭 **1 Impostor among you!**\n\n📩 Check your DMs for your role!\n\nStarting in **{remaining}** seconds...",
                color=discord.Color.blue()
            ))
            
            target_time = start_time + (START_DELAY - remaining + 1)
            sleep_time = target_time - time.time()
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
            
            if remaining == 0:
                break
                
        except:
            break
    
    await asyncio.sleep(1)
    await play_round(ctx, game)

async def play_round(ctx, game):
    """Play a round with FIXED timer management"""
    if game.get("forfeit"):
        await end_game(ctx, game, "Game forfeited due to timeout")
        return
    
    players = game["players"]
    current_player = players[game["current_player_index"]]
    
    turn_embed = discord.Embed(
        title=f"🔄 ROUND {game['current_round']} / {ROUNDS}",
        description=f"**{current_player.mention}'s turn!**\n\n**⏰ {TIME_PER_TURN} seconds remaining**",
        color=discord.Color.gold()
    )
    turn_embed.add_field(name="Clue Type", value="1-3 words only", inline=True)
    
    turn_msg = await ctx.send(embed=turn_embed)
    
    timer_task = None
    clue_received = False
    start_time = time.time()
    
    async def update_timer():
        nonlocal clue_received
        last_displayed = TIME_PER_TURN
        
        while not clue_received:
            try:
                elapsed = time.time() - start_time
                time_left = max(0, TIME_PER_TURN - int(elapsed))
                
                if time_left != last_displayed and time_left >= 0:
                    await turn_msg.edit(embed=discord.Embed(
                        title=f"🔄 ROUND {game['current_round']} / {ROUNDS}",
                        description=f"**{current_player.mention}'s turn!**\n\n**⏰ {time_left} seconds remaining**",
                        color=discord.Color.gold()
                    ).add_field(name="Clue Type", value="1-3 words only", inline=True))
                    last_displayed = time_left
                
                if elapsed >= TIME_PER_TURN:
                    break
                    
                await asyncio.sleep(0.1)
                
            except Exception as e:
                print(f"Timer error: {e}")
                break
    
    timer_task = asyncio.create_task(update_timer())
    
    try:
        def check(m):
            words = m.content.split()
            return m.author == current_player and m.channel == ctx.channel and 1 <= len(words) <= 3
        
        clue_msg = await bot.wait_for('message', timeout=TIME_PER_TURN, check=check)
        clue_received = True
        
        if timer_task and not timer_task.done():
            timer_task.cancel()
        
        game["clues"][current_player].append(clue_msg.content.lower())
        
        await ctx.send(f"✅ {current_player.mention} gave clue: **{clue_msg.content}**")
        
    except asyncio.TimeoutError:
        clue_received = True
        if timer_task and not timer_task.done():
            timer_task.cancel()
        
        elapsed = time.time() - start_time
        if elapsed >= TIME_PER_TURN:
            game["forfeit"] = True
            forfeit_msg = f"⏰ {current_player.mention} didn't give a clue in time. Game forfeited."
            await ctx.send(forfeit_msg)
            await end_game(ctx, game, forfeit_msg)
            return
        else:
            await ctx.send(f"⚠️ Timer error occurred.")
            await end_game(ctx, game, "Timer error")
            return
    except Exception as e:
        print(f"Error in play_round: {e}")
        if timer_task and not timer_task.done():
            timer_task.cancel()
        game["forfeit"] = True
        await end_game(ctx, game, f"Game error: {str(e)}")
        return
    
    game["current_player_index"] = (game["current_player_index"] + 1) % len(players)
    
    if game["current_player_index"] == 0:
        game["current_round"] += 1
        
        if game["current_round"] > ROUNDS:
            await start_voting(ctx, game)
        else:
            if game["current_round"] > 1:
                round_delay_msg = await ctx.send(f"⏱️ **Next round starts in {ROUND_DELAY} seconds...**")
                start_time_delay = time.time()
                
                for i in range(ROUND_DELAY, -1, -1):
                    try:
                        elapsed_delay = time.time() - start_time_delay
                        remaining_delay = max(0, ROUND_DELAY - int(elapsed_delay))
                        
                        if remaining_delay >= 0:
                            await round_delay_msg.edit(content=f"⏱️ **Next round starts in {remaining_delay} seconds...**")
                        
                        target_time_delay = start_time_delay + (ROUND_DELAY - remaining_delay + 1)
                        sleep_time_delay = target_time_delay - time.time()
                        if sleep_time_delay > 0:
                            await asyncio.sleep(sleep_time_delay)
                        
                        if remaining_delay == 0:
                            break
                    except:
                        break
                
                try:
                    await round_delay_msg.delete()
                except:
                    pass
                await asyncio.sleep(1)
            
            await play_round(ctx, game)
    else:
        await play_round(ctx, game)

async def start_voting(ctx, game):
    """Start the voting phase - USING CHANNEL-BASED DROPDOWN"""
    if game.get("forfeit"):
        return
    
    players = game["players"]
    
    clues_text = ""
    for player in players:
        clues = game["clues"][player]
        if clues:
            clues_text += f"**{player.display_name}:** {', '.join([f'`{c}`' for c in clues])}\n"

    clues_embed = discord.Embed(
        title="📝 CLUES SUMMARY",
        description=clues_text or "No clues given",
        color=discord.Color.purple()
    )
    
    await ctx.send(embed=clues_embed)
    
    countdown_msg = await ctx.send(f"**Review the clues above. Voting begins in {CLUES_REVIEW_TIME} seconds...**")
    
    start_time = time.time()
    for i in range(CLUES_REVIEW_TIME, -1, -1):
        try:
            elapsed = time.time() - start_time
            remaining = max(0, CLUES_REVIEW_TIME - int(elapsed))
            
            if remaining >= 0:
                await countdown_msg.edit(content=f"**Review the clues above. Voting begins in {remaining} seconds...**")
            
            target_time = start_time + (CLUES_REVIEW_TIME - remaining + 1)
            sleep_time = target_time - time.time()
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
            
            if remaining == 0:
                break
        except:
            break
    
    try:
        await countdown_msg.delete()
    except:
        pass

    # Create voting dropdown in the channel
    vote_embed = discord.Embed(
        title="🗳️ VOTING COMMENCES!",
        description=f"**⏰ {VOTING_TIME} seconds remaining**\n\n**Use the dropdown below to vote!**\n\nEach player selects who they think is the impostor.",
        color=discord.Color.orange()
    )
    vote_embed.add_field(name="How to Vote", value="• Select a player from the dropdown menu", inline=False)
    vote_embed.add_field(name="Rules", value="• Person with majority votes is voted out (Tie = Impostor wins)", inline=False)
    
    # Create select menu options for all players
    options = []
    for player in players:
        options.append(discord.SelectOption(
            label=player.display_name,
            value=str(player.id),
            description=f"Vote for {player.display_name}",
            emoji="👤"
        ))
    
    # Create the select menu
    select = Select(
        placeholder="Select who you think is the impostor...",
        options=options,
        custom_id=f"vote_select_{ctx.channel.id}"
    )
    
    votes = {}
    voters = set()
    game["secret_votes"] = {}
    game["voters"] = set()
    
    voting_complete = asyncio.Event()
    timer_expired = False
    all_voted_message_sent = False
    
    async def voting_timer():
        nonlocal timer_expired, all_voted_message_sent
        start_time_voting = time.time()
        last_displayed = VOTING_TIME
        
        try:
            while not voting_complete.is_set():
                elapsed = time.time() - start_time_voting
                time_left = max(0, VOTING_TIME - int(elapsed))
                
                if time_left != last_displayed and time_left >= 0:
                    try:
                        await vote_msg.edit(embed=discord.Embed(
                            title="🗳️ VOTING COMMENCES!",
                            description=f"**⏰ {time_left} seconds remaining**\n\n**Use the dropdown below to vote!**\n\n**{len(voters)}/{len(players)} players have voted**",
                            color=discord.Color.orange()
                        ).add_field(
                            name="How to Vote", 
                            value="• Select a player from the dropdown menu", 
                            inline=False
                        ).add_field(
                            name="Rules", 
                            value="• Person with majority votes is voted out (Tie = Impostor wins)", 
                            inline=False
                        ))
                        last_displayed = time_left
                    except:
                        pass
                
                if len(voters) == len(players) and not all_voted_message_sent:
                    all_voted_message_sent = True
                    await ctx.send("✅ All players have voted! Revealing results...")
                    voting_complete.set()
                    return
                
                if elapsed >= VOTING_TIME:
                    timer_expired = True
                    if len(voters) > 0:
                        await ctx.send(f"⏰ **Voting closed!** {len(voters)}/{len(players)} votes received")
                    voting_complete.set()
                    return
                
                await asyncio.sleep(0.1)
                
        except Exception as e:
            print(f"Voting timer error: {e}")
            voting_complete.set()
    
    timer_task = asyncio.create_task(voting_timer())
    
    async def select_callback(interaction):
        nonlocal votes, voters, all_voted_message_sent
        
        # Check if this is a game player
        if interaction.user not in players:
            await interaction.response.send_message("❌ Only players can vote!", ephemeral=True)
            return
        
        # Check if this player has already voted
        if interaction.user in voters:
            await interaction.response.send_message("❌ You have already voted!", ephemeral=True)
            return
        
        # Get the selected value
        selected_value = select.values[0]
        voted_player_id = int(selected_value)
        
        # Find the voted player
        voted_player = None
        for p in players:
            if p.id == voted_player_id:
                voted_player = p
                break
        
        if voted_player:
            # Record the vote
            votes[voted_player] = votes.get(voted_player, 0) + 1
            voters.add(interaction.user)
            game["secret_votes"][interaction.user] = voted_player
            game["voters"].add(interaction.user)
            
            # Send confirmation (ephemeral - only the voter sees it)
            if voted_player == interaction.user:
                await interaction.response.send_message("✅ You voted for **yourself**", ephemeral=True)
            else:
                await interaction.response.send_message(f"✅ You voted for **{voted_player.display_name}**", ephemeral=True)
            
            # Update the voting message to show vote count
            remaining_votes = len(players) - len(voters)
            if remaining_votes > 0:
                try:
                    await vote_msg.edit(embed=discord.Embed(
                        title="🗳️ VOTING COMMENCES!",
                        description=f"**⏰ {VOTING_TIME} seconds remaining**\n\n**Use the dropdown below to vote!**\n\n**{len(voters)}/{len(players)} players have voted**\n{remaining_votes} vote(s) remaining",
                        color=discord.Color.orange()
                    ).add_field(
                        name="How to Vote", 
                        value="• Select a player from the dropdown menu", 
                        inline=False
                    ).add_field(
                        name="Rules", 
                        value="• Person with majority votes is voted out (Tie = Impostor wins)", 
                        inline=False
                    ))
                except:
                    pass
            
            # Check if all players have voted
            if len(voters) == len(players) and not all_voted_message_sent:
                voting_complete.set()
    
    select.callback = select_callback
    
    # Create view with the select menu
    view = View()
    view.add_item(select)
    view.timeout = VOTING_TIME
    
    # Store the view in the game to prevent garbage collection
    game["voting_view"] = view
    
    # Send the voting message with dropdown
    vote_msg = await ctx.send(embed=vote_embed, view=view)
    game["vote_msg"] = vote_msg
    
    # Wait for voting to complete
    try:
        await asyncio.wait_for(voting_complete.wait(), timeout=VOTING_TIME + 5)
    except asyncio.TimeoutError:
        pass
    
    # Stop the view to prevent further interactions
    if "voting_view" in game:
        game["voting_view"].stop()
    
    if timer_task and not timer_task.done():
        timer_task.cancel()
    
    await asyncio.sleep(2)
    await reveal_votes(ctx, game, votes, voters)

async def reveal_votes(ctx, game, votes, voters):
    """Reveal voting results"""
    players = game["players"]
    actual_impostor = game["impostor"]
    creator = game["creator"]
    
    reveal_embed = discord.Embed(
        title="🔍 VOTE RESULTS REVEAL!",
        color=discord.Color.purple()
    )
    
    vote_details = ""
    for voter in players:
        if voter in game.get("secret_votes", {}):
            voted_for = game["secret_votes"][voter]
            vote_emoji = "🎯" if voted_for == actual_impostor else "❌"
            if voted_for == voter:
                vote_emoji = "👤"
            vote_details += f"{vote_emoji} **{voter.display_name}** voted for **{voted_for.display_name}**\n"
        else:
            vote_details += f"⏰ **{voter.display_name}** didn't vote\n"
    
    reveal_embed.add_field(name="Individual Votes", value=vote_details or "No votes", inline=False)
    
    vote_summary = ""
    for player in players:
        vote_count = votes.get(player, 0)
        vote_summary += f"**{player.display_name}:** {vote_count} vote(s)\n"
    
    reveal_embed.add_field(name="Vote Count", value=vote_summary, inline=False)
    
    reveal_embed.add_field(name="🎭 The Impostor Was", value=actual_impostor.mention, inline=True)
    
    if not votes:
        reveal_embed.color = discord.Color.red()
        reveal_embed.add_field(name="🏆 FINAL RESULT", value=f"😈 **IMPOSTOR WINS!**\nNo votes submitted!", inline=False)
        game["winner"] = "impostor"
        game["winning_players"] = [actual_impostor]
        game["losing_players"] = [p for p in players if p != actual_impostor]
        await ctx.send(embed=reveal_embed)
        await end_game(ctx, game, "No votes submitted - Impostor wins!")
        return
    else:
        max_votes = max(votes.values())
        impostor_candidates = [p for p, v in votes.items() if v == max_votes]
        
        if len(impostor_candidates) == 1:
            voted_impostor = impostor_candidates[0]
            
            if voted_impostor == actual_impostor:
                reveal_embed.color = discord.Color.green()
                reveal_embed.add_field(
                    name="🏆 INITIAL RESULT", 
                    value=f"🎉 **IMPOSTOR VOTED OUT!**\n{actual_impostor.mention} was eliminated!\n\n🎭 **Impostor's Last Chance:** Guess the creator in {GUESSING_TIME} seconds to win!",
                    inline=False
                )
                game["initial_result"] = "impostor_voted_out"
                game["voted_impostor"] = voted_impostor
                await ctx.send(embed=reveal_embed)
                
                await asyncio.sleep(3)
                await impostor_guessing_chance(ctx, game, actual_impostor)
                return
            else:
                reveal_embed.color = discord.Color.red()
                reveal_embed.add_field(
                    name="🏆 FINAL RESULT", 
                    value=f"😈 **IMPOSTOR WINS!**\nWrong person voted out!\n{actual_impostor.mention} **wins**!",
                    inline=False
                )
                reveal_embed.add_field(name="😢 Wrongly Eliminated", value=voted_impostor.mention, inline=True)
                game["winner"] = "impostor"
                game["winning_players"] = [actual_impostor]
                game["losing_players"] = [p for p in players if p != actual_impostor]
                await ctx.send(embed=reveal_embed)
                await end_game(ctx, game, "Wrong person voted out - Impostor wins!")
                return
        else:
            tied_players = ", ".join([p.mention for p in impostor_candidates])
            reveal_embed.color = discord.Color.red()
            reveal_embed.add_field(
                name="🏆 FINAL RESULT", 
                value=f"😈 **IMPOSTOR WINS!**\nTie vote!\n{actual_impostor.mention} **wins**!",
                inline=False
            )
            reveal_embed.add_field(name="🤝 Tied Players", value=tied_players, inline=False)
            game["winner"] = "impostor"
            game["winning_players"] = [actual_impostor]
            game["losing_players"] = [p for p in players if p != actual_impostor]
            await ctx.send(embed=reveal_embed)
            await end_game(ctx, game, "Tie vote - Impostor wins!")
            return

async def impostor_guessing_chance(ctx, game, impostor):
    """Give the impostor a chance to guess the creator"""
    creator = game["creator"]
    
    game["guessing_phase"] = True
    
    guess_embed = discord.Embed(
        title="🎭 IMPOSTOR'S LAST CHANCE!",
        description=(
            f"{impostor.mention}, you were voted out!\n\n"
            f"**You have {GUESSING_TIME} seconds to guess the creator!**\n\n"
            f"Type your guess in chat. If you guess correctly, you win!\n"
            f"If you guess wrong or run out of time, civilians win!"
        ),
        color=discord.Color.gold()
    )
    
    guess_msg = await ctx.send(embed=guess_embed)
    
    timer_task = None
    guess_received = False
    start_time = time.time()
    
    async def update_guessing_timer():
        nonlocal guess_received
        last_displayed = GUESSING_TIME
        
        while not guess_received:
            try:
                elapsed = time.time() - start_time
                time_left = max(0, GUESSING_TIME - int(elapsed))
                
                if time_left != last_displayed and time_left >= 0:
                    await guess_msg.edit(embed=discord.Embed(
                        title="🎭 IMPOSTOR'S LAST CHANCE!",
                        description=(
                            f"{impostor.mention}, you were voted out!\n\n"
                            f"**⏰ {time_left} seconds remaining to guess the creator!**\n\n"
                            f"Type your guess in chat. If you guess correctly, you win!\n"
                            f"If you guess wrong or run out of time, civilians win!"
                        ),
                        color=discord.Color.gold()
                    ))
                    last_displayed = time_left
                
                if elapsed >= GUESSING_TIME:
                    break
                    
                await asyncio.sleep(0.1)
                
            except Exception as e:
                print(f"Guessing timer error: {e}")
                break
    
    timer_task = asyncio.create_task(update_guessing_timer())
    
    try:
        def check(m):
            return m.author == impostor and m.channel == ctx.channel
        
        guess_msg_content = await bot.wait_for('message', timeout=GUESSING_TIME, check=check)
        guess_received = True
        
        if timer_task and not timer_task.done():
            timer_task.cancel()
        
        guess = guess_msg_content.content.strip()
        
        # Use the new, stricter guess checking function
        if is_guess_correct(guess, creator):
            result_embed = discord.Embed(
                title="🎭 IMPOSTOR GUESSED CORRECTLY!",
                description=(
                    f"{impostor.mention} guessed **{guess_msg_content.content}**!\n"
                    f"The correct creator was: **{creator}**\n\n"
                    f"😈 **IMPOSTOR WINS!**\n"
                    f"Despite being voted out, the impostor correctly guessed the creator!\n"
                    f"{impostor.mention} **wins the game!**"
                ),
                color=discord.Color.red()
            )
            await ctx.send(embed=result_embed)
            
            game["winner"] = "impostor"
            game["winning_players"] = [impostor]
            game["losing_players"] = [p for p in game["players"] if p != impostor]
            game["guessing_result"] = "correct"
            
        else:
            result_embed = discord.Embed(
                title="🎭 IMPOSTOR GUESSED WRONG!",
                description=(
                    f"{impostor.mention} guessed: **{guess_msg_content.content}**\n"
                    f"The correct creator was: **{creator}**\n\n"
                    f"🎉 **CIVILIANS WIN!**\n"
                    f"The impostor failed to guess the creator!\n"
                    f"Civilians successfully eliminated the impostor!"
                ),
                color=discord.Color.green()
            )
            await ctx.send(embed=result_embed)
            
            game["winner"] = "civilians"
            game["winning_players"] = [p for p in game["players"] if p != impostor]
            game["losing_players"] = [impostor]
            game["guessing_result"] = "wrong"
            
    except asyncio.TimeoutError:
        guess_received = True
        if timer_task and not timer_task.done():
            timer_task.cancel()
        
        result_embed = discord.Embed(
            title="⏰ TIME'S UP!",
            description=(
                f"{impostor.mention} didn't guess in time!\n"
                f"The correct creator was: **{creator}**\n\n"
                f"🎉 **CIVILIANS WIN!**\n"
                f"The impostor ran out of time to guess!\n"
                f"Civilians successfully eliminated the impostor!"
            ),
            color=discord.Color.green()
        )
        await ctx.send(embed=result_embed)
        
        game["winner"] = "civilians"
        game["winning_players"] = [p for p in game["players"] if p != impostor]
        game["losing_players"] = [impostor]
        game["guessing_result"] = "timeout"
    
    finally:
        if timer_task and not timer_task.done():
            timer_task.cancel()
        game["guessing_phase"] = False
    
    if game["winner"] == "impostor":
        final_message = f"🏁 **GAME OVER**\n\n😈 **IMPOSTOR WINS!**\n{impostor.mention} correctly guessed the creator after being voted out!"
    else:
        winning_civilians = ", ".join([p.mention for p in game["winning_players"]])
        final_message = f"🏁 **GAME OVER**\n\n🎉 **CIVILIANS WIN!**\n{winning_civilians}"
    
    await ctx.send(final_message)
    await end_game(ctx, game, final_message)

async def post_game_log(game, ctx):
    """Post game result to the game log channel"""
    if game.get("forfeit"):
        print(f"Game forfeited, skipping game log for {ctx.channel.name}")
        return
    
    players = game.get("players", [])
    winner = game.get("winner")
    winning_players = game.get("winning_players", [])
    losing_players = game.get("losing_players", [])
    
    if not players or not winner:
        print(f"No players or winner found for game log in {ctx.channel.name}")
        return
    
    channel_name = game["config"]["name"]
    creator = game.get("creator", "Unknown")
    creator_image = get_creator_image(creator)
    
    print(f"Posting game log for {len(players)} players in {channel_name}...")
    
    game_log_channel = bot.get_channel(GAME_LOG_CHANNEL_ID)
    if not game_log_channel:
        print(f"Game log channel not found (ID: {GAME_LOG_CHANNEL_ID})")
        return
    
    if winner == "civilians":
        result_text = "🎉 Civilians won!"
        color = discord.Color.green()
    else:
        result_text = "😈 Impostor won!"
        color = discord.Color.red()
    
    game_log_embed = discord.Embed(
        title=f"📝 {channel_name} Game Log",
        description=f"**{result_text}**",
        color=color
    )
    
    game_log_embed.set_thumbnail(url=creator_image)
    
    if winner == "civilians":
        civilians = ", ".join([p.mention for p in winning_players])
        impostor = game.get("impostor").mention if game.get("impostor") else "Unknown"
        game_log_embed.add_field(name="🏆 Winning Civilians", value=civilians, inline=False)
        game_log_embed.add_field(name="🎭 Impostor", value=impostor, inline=True)
    else:
        impostor = game.get("impostor").mention if game.get("impostor") else "Unknown"
        civilians = ", ".join([p.mention for p in losing_players])
        game_log_embed.add_field(name="🎭 Winning Impostor", value=impostor, inline=False)
        game_log_embed.add_field(name="😢 Eliminated Civilians", value=civilians, inline=True)
    
    game_log_embed.add_field(name="📝 Creator", value=f"**{creator}**", inline=True)
    
    clues_text = ""
    for player in players:
        clues = game["clues"][player]
        if clues:
            clues_text += f"**{player.display_name}:** {', '.join([f'`{c}`' for c in clues])}\n"
    
    if clues_text:
        game_log_embed.add_field(name="📋 Clues Given", value=clues_text[:1024], inline=False)
    
    if game.get("initial_result") == "impostor_voted_out":
        guessing_result = game.get("guessing_result")
        if guessing_result == "correct":
            game_log_embed.add_field(name="🎭 Last Chance", value="Guessed correctly!", inline=True)
        elif guessing_result == "wrong":
            game_log_embed.add_field(name="🎭 Last Chance", value="Guessed wrong", inline=True)
        elif guessing_result == "timeout":
            game_log_embed.add_field(name="🎭 Last Chance", value="Ran out of time", inline=True)
    
    game_log_embed.set_footer(text=f"{channel_name} • {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    try:
        await game_log_channel.send(embed=game_log_embed)
        print(f"✅ Game log posted to game log channel")
    except Exception as e:
        print(f"❌ Failed to post game log to channel: {e}")

async def end_game(ctx, game, winner_text):
    """Clean up game and announce winner WITH CREATOR IMAGE FINAL REVEAL"""
    try:
        if not game.get("forfeit"):
            print(f"Attempting to post game log for game in {ctx.channel.name}")
            await post_game_log(game, ctx)
            print(f"Game log posted for {ctx.channel.name}")
    except Exception as e:
        print(f"Error posting game log: {e}")
        traceback.print_exc()
    
    creator = game.get("creator", "Unknown")
    creator_image = get_creator_image(creator)
    
    final_reveal_embed = discord.Embed(
        title="🎬 FINAL REVEAL",
        color=discord.Color.purple()
    )
    
    final_reveal_embed.set_image(url=creator_image)
    final_reveal_embed.add_field(name="🎯 The Creator Was", value=f"**{creator}**", inline=False)
    
    impostor = game.get("impostor")
    if impostor:
        final_reveal_embed.add_field(name="🎭 The Impostor Was", value=impostor.mention, inline=True)
    
    await ctx.send(embed=final_reveal_embed)
    
    await asyncio.sleep(1)
    
    players = game.get("players", [])
    for player in players:
        if player.id in player_in_game:
            del player_in_game[player.id]
    
    channel_id = ctx.channel.id
    if channel_id in game_channels:
        del game_channels[channel_id]
    if channel_id in active_games:
        del active_games[channel_id]
    if channel_id in game_locks:
        del game_locks[channel_id]

@bot.command()
async def debug(ctx):
    """Show game status"""
    if ctx.channel.id in active_games:
        game = active_games[ctx.channel.id]
        players = ", ".join([p.name for p in game["players"]]) if game["players"] else "None"
        status = f"**Channel:** {ctx.channel.name}\n"
        status += f"**Players:** {players}\n"
        status += f"**Min/Max:** {game['config']['min_players']}/{game['config']['max_players']}\n"
        status += f"**Forfeit:** {game.get('forfeit', False)}\n"
        status += f"**Game Ended:** {game.get('game_ended', False)}\n"
        status += f"**Start Time:** {game.get('start_time', 'Not set')}\n"
        status += f"**Channel Locked:** {ctx.channel.id in game_channels}"
        
        embed = discord.Embed(title="🔧 DEBUG INFO", description=status, color=discord.Color.blue())
        await ctx.send(embed=embed, delete_after=10)
    else:
        await ctx.send("No active game in this channel.", delete_after=5)

bot.run(TOKEN)