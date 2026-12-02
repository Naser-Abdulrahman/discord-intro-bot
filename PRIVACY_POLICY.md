# Privacy Policy — IntroBot

**Last Updated:** December 1, 2026

This Privacy Policy explains what information **IntroBot** ("the Bot") collects, how it is used, and how you can request its deletion.

## 1. Information We Collect
IntroBot collects only the minimal data required to provide its voice-intro functionality:

- **Discord User IDs:** Stored in a local mapping file (`data/users.json`) to link your Discord account to your chosen intro audio file.
- **Audio Clips:** The trimmed audio segment (maximum 20 seconds, saved as an `.mp3` file named by your Discord User ID) downloaded from the YouTube URL you submit via `ib!assignintro` (or assigned by a server/bot admin via `ib!assignuser`).
- **Operational Logs:** Temporary runtime logs (`bot.log`) recording basic events (such as timestamps, Discord display names/user IDs when an intro is played or set, and error messages) used solely for debugging and stability.
- **Voice State Events:** The Bot listens to Discord voice state updates in real time to detect when a user with an assigned intro joins a voice channel. Voice audio from users is **never** recorded or stored.
- **Message Content:** The Bot reads messages solely to detect and process bot commands (`ib!assignintro`, `ib!removeintro`, `ib!info`, `ib!assignuser`) or direct bot mentions. Non-command messages are ignored and **never** logged or stored.

## 2. How We Use Information
Collected data is used exclusively to:
- Download and store your selected intro audio clip.
- Play your intro clip when you join a voice channel.
- Diagnose errors and maintain Bot reliability.

## 3. Data Sharing & Third Parties
- We do **not** sell, rent, or share your data with third parties.
- When you submit a YouTube URL, the Bot fetches the requested audio segment from YouTube using `yt-dlp`. No personal Discord data is sent to YouTube.

## 4. Data Retention
- Your Discord User ID mapping and intro `.mp3` file are retained until you overwrite your intro with a new one or request deletion.
- Operational log files are retained temporarily for troubleshooting and periodically cleared.

## 5. Data Deletion & Your Rights
You may delete your stored Discord User ID and intro audio file at any time by:
- Running the `ib!removeintro` command in Discord for immediate self-service deletion; or
- Opening a deletion request issue on the [GitHub repository](https://github.com/Naser-Abdulrahman/discord-intro-bot) with your Discord User ID.

Manual deletion requests are processed promptly (typically within 7 days).

## 6. Children's Privacy
IntroBot is not intended for use by anyone under the minimum age required by Discord's Terms of Service. If you believe data from an underage user has been stored, please contact us for immediate removal.

## 7. Changes to This Policy
We may update this Privacy Policy from time to time. Changes will be reflected by the "Last Updated" date at the top of this document.

## 8. Contact
If you have questions about this Privacy Policy or your data, please contact us via the [GitHub repository](https://github.com/Naser-Abdulrahman/discord-intro-bot).
