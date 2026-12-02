
import discord
from discord.ext import commands
from typing import Union
import os
import asyncio
import logging
import platform
import uuid
import sys

# Local Modules
import config
import utils
import download_service

# --- Logging Setup ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("bot.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# --- Bot Setup ---
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(
    command_prefix=commands.when_mentioned_or(config.PREFIX),
    intents=intents,
)

# Per-guild state to track the active intro session
bot.current_intro_tokens = {}

# --- Events ---

@bot.event
async def on_ready():
    """Triggered when the bot is ready."""
    logger.info(f'Logged in as {bot.user} (ID: {bot.user.id})')

@bot.event
async def on_message(message: discord.Message):
    """Ignores other bots, responds to bare mentions with prefix/help info, and processes commands."""
    if message.author.bot:
        return

    if bot.user and message.content.strip() in (f"<@{bot.user.id}>", f"<@!{bot.user.id}>"):
        await message.channel.send(
            f"Hi! My prefix is `{config.PREFIX}` (or you can mention me). "
            f"Use `{config.PREFIX}help` to see commands or `{config.PREFIX}info` for bot details."
        )
        return

    await bot.process_commands(message)

@bot.event
async def on_command_error(ctx: commands.Context, error: commands.CommandError):
    """Centralized error handling for commands."""
    # Never reply to unknown commands (keeps channels clean)
    if isinstance(error, commands.CommandNotFound):
        return

    # Unwrap CommandInvokeError if present
    original = getattr(error, "original", error)

    if isinstance(error, (commands.MissingRequiredArgument, commands.BadArgument, commands.UserInputError)):
        usage = f"{config.PREFIX}{ctx.command.qualified_name} {ctx.command.signature}".strip()
        await ctx.send(f"Invalid arguments. Usage: `{usage}`")
        return

    if isinstance(error, commands.CommandOnCooldown):
        await ctx.send(f"You're using this command too quickly. Please try again in {error.retry_after:.1f}s.")
        return

    if isinstance(error, commands.MissingPermissions):
        missing = ", ".join(error.missing_permissions)
        await ctx.send(f"You don't have the required permissions to run this command ({missing}).")
        return

    if isinstance(error, commands.BotMissingPermissions):
        missing = ", ".join(error.missing_permissions)
        await ctx.send(f"I'm missing required permissions to complete that action ({missing}).")
        return

    if isinstance(original, discord.Forbidden):
        await ctx.send("I don't have permission to perform that action here.")
        return

    if isinstance(original, discord.HTTPException):
        if original.status == 429:
            await ctx.send("I'm currently being rate-limited by Discord. Please try again shortly.")
        else:
            await ctx.send("A Discord API error occurred. Please try again later.")
        logger.error(f"Discord HTTP error in command '{ctx.command}': {original}")
        return

    logger.error(f"Unhandled error in command '{ctx.command}': {error}", exc_info=original)
    await ctx.send("An unexpected error occurred while running that command. Please try again later.")

@bot.event
async def on_voice_state_update(member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
    """
    Handles voice state updates to play intros when a user joins a channel.
    """
    if member.bot:
        return
        
    # Check if user joined a channel (before.channel is None means they were not in voice before)
    # We explicitly ignore channel switching (where before.channel is not None)
    if after.channel is not None and before.channel is None:
        user_id = str(member.id)
        data = utils.load_user_data()
        
        if user_id in data and os.path.exists(data[user_id]):
            # Ensure the bot has permission to connect and speak before attempting playback
            perms = after.channel.permissions_for(member.guild.me)
            if not (perms.connect and perms.speak):
                logger.warning(f"Missing voice permissions (connect/speak) in {after.channel.name} ({member.guild.id})")
                return

            intro_path = data[user_id]
            logger.info(f"Playing intro for {member.display_name} ({user_id})")
            
            # Generate a new token for this guild's playback request
            guild_id = member.guild.id
            current_token = str(uuid.uuid4())
            bot.current_intro_tokens[guild_id] = current_token
            
            voice_client = member.guild.voice_client
            
            try:
                # Connection Logic
                if voice_client and voice_client.is_connected():
                    if voice_client.channel.id != after.channel.id:
                        await voice_client.move_to(after.channel)
                    
                    if voice_client.is_playing():
                        voice_client.stop()
                else:
                    voice_client = await after.channel.connect()
                
                # Check token before playing
                if bot.current_intro_tokens.get(guild_id) != current_token:
                    return

                source = discord.FFmpegPCMAudio(intro_path, executable=config.FFMPEG_PATH)
                voice_client.play(source)
                
                # Wait for playback to finish
                while voice_client.is_playing():
                    await asyncio.sleep(1)
                    if bot.current_intro_tokens.get(guild_id) != current_token:
                        return
                
                # Disconnect if we are still the owner of the active token
                if bot.current_intro_tokens.get(guild_id) == current_token:
                    bot.current_intro_tokens.pop(guild_id, None)
                    if voice_client.is_connected():
                        await voice_client.disconnect()
                
            except Exception as e:
                logger.error(f"Error playing intro for {member}: {e}")
                # cleanup
                if bot.current_intro_tokens.get(guild_id) == current_token:
                    bot.current_intro_tokens.pop(guild_id, None)
                    if voice_client and voice_client.is_connected():
                        await voice_client.disconnect()

# --- Commands ---

@bot.command(name='info')
async def info_command(ctx: commands.Context):
    """Displays information about IntroBot, its creator, and links."""
    embed = discord.Embed(
        title="IntroBot Info",
        description="Plays a custom YouTube audio clip (up to 20s) when you join a voice channel.",
        color=discord.Color.blurple(),
    )
    embed.add_field(name="Prefix", value=f"`{config.PREFIX}` or mention", inline=True)
    embed.add_field(name="Library", value=f"discord.py `{discord.__version__}` (Python `{platform.python_version()}`)", inline=True)
    embed.add_field(name="Creator", value=config.BOT_CREATOR, inline=True)
    embed.add_field(name="Repository & Contact", value=f"[GitHub]({config.REPO_URL})", inline=True)
    if config.SUPPORT_SERVER:
        embed.add_field(name="Support Server", value=f"[Join Support]({config.SUPPORT_SERVER})", inline=True)
    embed.add_field(
        name="Legal",
        value=f"[Terms of Service]({config.REPO_URL}/blob/master/TERMS_OF_SERVICE.md) | "
              f"[Privacy Policy]({config.REPO_URL}/blob/master/PRIVACY_POLICY.md)",
        inline=False,
    )
    await ctx.send(embed=embed)

@bot.command(name='removeintro')
async def remove_intro(ctx: commands.Context):
    """Removes your saved intro and deletes your stored audio clip."""
    user_id = str(ctx.author.id)
    data = utils.load_user_data()
    if user_id not in data:
        await ctx.send("You don't currently have an intro set.")
        return

    intro_path = data.pop(user_id)
    utils.save_user_data(data)
    if intro_path and os.path.exists(intro_path):
        try:
            os.remove(intro_path)
        except OSError as e:
            logger.error(f"Failed to delete intro file for {user_id}: {e}")

    await ctx.send("Your intro has been removed and your stored audio clip has been deleted.")
    logger.info(f"Removed intro for user {user_id}")

@bot.command(name='assignintro')
@commands.cooldown(1, 15, commands.BucketType.user)
async def assign_intro(ctx, url: str, start_time: str, end_time: str):
    """
    Downloads a portion of a YouTube video to use as an intro.
    Usage: ib!assignintro <url> <start> <end>
    Example: ib!assignintro https://youtu.be/dQw4w9WgXcQ 0:00 0:10
    """
    await _process_intro_request(ctx, ctx.author.id, url, start_time, end_time)

@bot.command(name='assignuser')
async def assign_user(ctx, member_or_url: Union[discord.Member, str], arg2: str = None, arg3: str = None, arg4: str = None):
    """
    (Admin Only) Assigns an intro to another user.
    Usage:
      ib!assignuser @User <url> <start> <end>
      ib!assignuser <url> <start> <end> (Defaults to special target)
    """
    target_id = 0
    url = ""
    start_time = ""
    end_time = ""

    # Parse arguments based on overloading
    if isinstance(member_or_url, discord.Member):
        # Format: @User URL START END
        if not all([arg2, arg3, arg4]):
            await ctx.send(f"Invalid arguments. Usage: `{config.PREFIX}assignuser @User <url> <start> <end>`")
            return
        target_id = member_or_url.id
        url = arg2
        start_time = arg3
        end_time = arg4
    else:
        # Format: URL START END (Default target)
        if not all([member_or_url, arg2, arg3]):
             await ctx.send(f"Invalid arguments. Usage: `{config.PREFIX}assignuser <url> <start> <end>`")
             return
             
        target_id = config.SPECIAL_TARGET
        url = member_or_url
        start_time = arg2
        end_time = arg3

    # Check Permissions
    is_admin = (ctx.author.id == config.ADMIN_ID)
    is_special_case = (ctx.author.id in config.SPECIAL_MANAGERS and target_id == config.SPECIAL_TARGET)

    if not (is_admin or is_special_case):
        await ctx.send("You do not have permission to use this command for this user.")
        return
    
    await _process_intro_request(ctx, target_id, url, start_time, end_time)

async def _process_intro_request(ctx, target_user_id, url, start_time, end_time):
    """
    Helper function to process the intro request: validation, download, and saving.
    """
    target_user_id = str(target_user_id)
    
    # 1. Validate YouTube URL
    if not utils.is_valid_youtube_url(url):
        await ctx.send("Invalid arguments. Please provide a valid single YouTube video link (playlists and non-YouTube URLs are not supported).")
        return

    # 2. Parse & Validate Time
    start_sec = utils.parse_time(start_time)
    end_sec = utils.parse_time(end_time)

    if end_sec <= start_sec:
        await ctx.send("Invalid arguments. End time must be greater than start time (e.g. `0:00 0:10`).")
        return
        
    if end_sec - start_sec > 20: 
        await ctx.send("Invalid arguments. Intro cannot be longer than 20 seconds.")
        return

    await ctx.send("Downloading and processing your intro...")

    # 3. Download
    try:
        final_path = await download_service.download_intro_segment(url, start_sec, end_sec, target_user_id)
        
        # 4. Save Data
        data = utils.load_user_data()
        data[target_user_id] = final_path
        utils.save_user_data(data)
        
        await ctx.send("Intro set successfully!")
        logger.info(f"Set intro for user {target_user_id}")

    except download_service.DownloadError as e:
        await ctx.send("Failed to download or process video.")
        logger.error(f"Download Service Error: {e}")
    except Exception as e:
        await ctx.send("An unexpected error occurred while processing your intro. Please try again later.")
        logger.error(f"Unexpected Error processing intro: {e}")

if __name__ == "__main__":
    if not config.TOKEN:
        print("Error: DISCORD_TOKEN not found. Please set it in your environment or .env file.")
    else:
        bot.run(config.TOKEN)

