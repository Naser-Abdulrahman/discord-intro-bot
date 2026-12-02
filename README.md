# IntroBot

A Discord bot that plays custom intro muisc when users join a voice channel.

## Features

- **Assign Intro**: Users can assign a specific segment of a YouTube video as their intro.
- **Admin Management**: Admins can assign intros to other users.
- **Automatic Playback**: Plays the assigned intro when a user joins a voice channel.

## Setup

1.  **Clone the repository.**
2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Configure Environment:**
    Create a `.env` file in the root directory with the following variables:
    ```env
    DISCORD_TOKEN=your_token_here
    ADMIN_USER_ID=your_id_here
    SPECIAL_MANAGERS=id1,id2
    SPECIAL_TARGET_ID=target_user_id
    ```
4.  **FFmpeg:**
    Ensure `ffmpeg.exe` is located in `bin/ffmpeg.exe` or installed globally in your system PATH.

## Usage

Run the bot:
```bash
python main.py
```

### Commands

Prefix: `ib!` (or mention `@IntroBot`)

- `ib!assignintro <url> <start> <end>`
  - Example: `ib!assignintro https://youtu.be/dQw4w9WgXcQ 0:00 0:10`
  - Downloads and assigns the intro. Max 20 seconds.

- `ib!removeintro`
  - Removes your saved intro and deletes your stored audio clip.

- `ib!info`
  - Displays bot information, library version, creator, and links.

- `ib!assignuser @User <url> <start> <end>` (Admin/Manager Only)
  - Assigns an intro to a specific user.

## Project Structure

- `main.py`: Main bot entry point.
- `config.py`: Configuration and environment variables.
- `utils.py`: Helper functions for data management.
- `download_service.py`: Logic for downloading audio from YouTube.
- `data/`: Stores user intro mappings.
- `intros/`: Stores downloaded audio files.

## Legal

- [Terms of Service](TERMS_OF_SERVICE.md)
- [Privacy Policy](PRIVACY_POLICY.md)
