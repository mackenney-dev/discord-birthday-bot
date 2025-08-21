# Discord Birthday Bot 

A Discord bot that helps track and celebrate birthdays in your server! Users can save their birthdays and the bot will automatically notify everyone when it's someone's special day.

## Features

- **Set Birthday**: Users can save their birthday using `/mkbd set` (one per user)
- **View Upcoming Birthdays**: See all saved birthdays with `/mkbd nextbd`
- **Edit Birthday**: Users can edit their birthday using `/mkbd editbd`
- **Delete Birthday**: Users can delete their birthday using `/mkbd deletebd`
- **Test Bot**: Test if the bot is working with `/mkbd test`
- **Automatic Notifications**: Bot checks daily at 10:00 AM and tags everyone when it's someone's birthday
- **Age Calculation**: Birthday messages include the user's age
- **Persistent Storage**: Birthdays are saved in a JSON file and persist between bot restarts

## Setup Instructions

### 1. Create a Discord Bot

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Go to the "Bot" section and click "Add Bot"
4. Copy the bot token (you'll need this later)
5. Under "Privileged Gateway Intents", enable:
   - Message Content Intent
   - Server Members Intent

### 2. Invite Bot to Your Server

1. Go to the "OAuth2" → "URL Generator" section
2. Select "bot" under scopes
3. Select the following permissions:
   - Send Messages
   - Use Slash Commands
   - Read Message History
   - Mention Everyone
4. Copy the generated URL and open it in your browser to invite the bot

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Bot

#### Option A: Local Development
1. Copy `config.example.json` to `config.json`
2. Replace `"YOUR_BOT_TOKEN_HERE"` with your actual bot token
3. Save the file

#### Option B: Environment Variables (Recommended for hosting)
1. Set the environment variable: `DISCORD_TOKEN=your_bot_token_here`
2. The bot will automatically use the environment variable

### 5. Run the Bot

```bash
python birthday_bot.py
```

## Usage

### Commands

- `/mkbd set` - Set your birthday (opens a modal where you enter DD/MM/YYYY format)
- `/mkbd nextbd` - View all upcoming birthdays with days remaining
- `/mkbd editbd` - Edit your existing birthday
- `/mkbd deletebd` - Delete your birthday from the system
- `/mkbd test` - Test if the bot is working (responds after 1 second)
- `/mkbd help` - Show comprehensive help in Spanish

### Birthday Notifications

The bot automatically checks for birthdays every day at 10:00 AM. When it's someone's birthday, it will send:
```
HEY! @everyone ES EL CUMPLEAÑOS DE @[user_ID]!! ¡cumple X años!
```

## File Structure

- `birthday_bot.py` - Main bot code
- `config.example.json` - Example configuration file
- `requirements.txt` - Python dependencies
- `Procfile` - For hosting platforms (Railway, Heroku)
- `runtime.txt` - Python version specification
- `HOSTING_GUIDE.md` - Complete hosting guide
- `README.md` - This file
- `LICENSE` - MIT License
- `CONTRIBUTING.md` - Contributing guidelines

## How It Works

1. **Birthday Storage**: Birthdays are stored in `config.json` with user IDs as keys
2. **Daily Check**: The bot runs a task every 24 hours to check for birthdays
3. **Slash Commands**: Uses Discord's slash command system for easy interaction
4. **Data Persistence**: All birthday data is saved to JSON and loaded on startup

## Troubleshooting

- **Bot not responding**: Make sure the bot token is correct and the bot has proper permissions
- **Commands not showing**: The bot needs to be invited with "Use Slash Commands" permission
- **Birthday notifications not working**: Ensure the bot has "Mention Everyone" permission

## Security Notes

- Never share your bot token publicly
- The bot only stores user IDs and birthdays, no other personal information
- All commands are public (visible to everyone in the channel) for better community interaction

## Contributing

Feel free to modify and improve this bot! Some ideas for enhancements:
- Add birthday reminders (1 week before, 1 day before)
- Add birthday themes or custom messages
- Add birthday statistics
- Add timezone support
