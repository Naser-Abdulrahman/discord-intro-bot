import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Bot Configuration
TOKEN = os.getenv('DISCORD_TOKEN')
PREFIX = os.getenv('BOT_PREFIX', 'ib!')
BOT_CREATOR = os.getenv('BOT_CREATOR', 'Naser-Abdulrahman')
SUPPORT_SERVER = os.getenv('SUPPORT_SERVER_URL', '')
REPO_URL = 'https://github.com/Naser-Abdulrahman/discord-intro-bot'
INTROS_DIR = 'intros'
DATA_FILE = 'data/users.json'
FFMPEG_PATH = os.path.abspath("bin/ffmpeg.exe")

# Admin Configuration
ADMIN_ID = int(os.getenv('ADMIN_USER_ID', 0))
SPECIAL_MANAGERS = [int(x.strip()) for x in os.getenv('SPECIAL_MANAGERS', '').split(',') if x.strip().isdigit()]
SPECIAL_TARGET = int(os.getenv('SPECIAL_TARGET_ID', 0))

# Permissions Setup
# Ensure ffmpeg bin is in PATH for yt-dlp/ffmpeg processes
if os.path.exists(os.path.dirname(FFMPEG_PATH)):
    os.environ["PATH"] += os.pathsep + os.path.dirname(FFMPEG_PATH)

# Ensure directories exist
os.makedirs(INTROS_DIR, exist_ok=True)
os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
