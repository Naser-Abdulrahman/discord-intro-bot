import os
import asyncio
import yt_dlp
import logging
from config import INTROS_DIR, FFMPEG_PATH

logger = logging.getLogger(__name__)

class DownloadError(Exception):
    pass

def _run_yt_dlp(opts, url):
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])

async def download_intro_segment(url, start_sec, end_sec, target_user_id):
    """
    Downloads a segment of audio from a URL using yt-dlp and ffmpeg.
    Returns the path to the downloaded file if successful.
    """
    output_filename = f"{target_user_id}.mp3"
    output_path = os.path.join(INTROS_DIR, output_filename)
    
    # Clean up any partial files handled by yt-dlp, though overwrite is True
    
    def download_range_func(info_dict, ydl):
        return [{'start_time': start_sec, 'end_time': end_sec}]

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(INTROS_DIR, f"{target_user_id}.%(ext)s"),
        'download_ranges': download_range_func,
        'ffmpeg_location': FFMPEG_PATH,
        'noplaylist': True,
        'match_filter': yt_dlp.utils.match_filter_func("!is_live & !is_upcoming"),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'force_keyframes_at_cuts': True,
        'overwrite': True,
        'quiet': True,
        # 'logger': logger # Could pass logger but yt-dlp logger interface is specific
    }

    try:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, lambda: _run_yt_dlp(ydl_opts, url))
        
        if os.path.exists(output_path):
            return output_path
        else:
            raise DownloadError("File not found after download attempt.")
            
    except Exception as e:
        logger.error(f"Download error for user {target_user_id}: {e}")
        raise DownloadError(str(e))
