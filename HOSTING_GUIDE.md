# 🚀 Discord Bot Hosting Guide - 24/7 Hosting Options

This guide covers various options to host your Discord birthday bot 24/7 without using your personal computer.

## 🌟 Free Hosting Options

### 1. **Railway** (Recommended for beginners)
- **Cost**: Free tier available
- **Pros**: Easy deployment, automatic restarts, good free tier
- **Cons**: Limited resources on free tier
- **Setup**: 
  1. Go to [railway.app](https://railway.app)
  2. Connect your GitHub account
  3. Create new project from GitHub repo
  4. Add environment variables (bot token)
  5. Deploy!

### 2. **Render**
- **Cost**: Free tier available
- **Pros**: Simple deployment, good documentation
- **Cons**: Free tier has limitations
- **Setup**:
  1. Go to [render.com](https://render.com)
  2. Connect GitHub account
  3. Create new Web Service
  4. Point to your repository
  5. Add environment variables

### 3. **Heroku** (Limited free tier)
- **Cost**: Free tier discontinued, paid plans start at $5/month
- **Pros**: Very reliable, great documentation
- **Cons**: No longer free
- **Setup**: Similar to Railway/Render

### 4. **Replit**
- **Cost**: Free tier available
- **Pros**: Built-in IDE, easy to use
- **Cons**: Free tier has limitations, may sleep after inactivity
- **Setup**:
  1. Go to [replit.com](https://replit.com)
  2. Create new Python project
  3. Upload your bot files
  4. Add environment variables
  5. Use UptimeRobot to keep it awake

## 💰 Paid Hosting Options

### 1. **DigitalOcean**
- **Cost**: $4-12/month
- **Pros**: Full control, reliable, scalable
- **Cons**: Requires server management knowledge
- **Best for**: Users with Linux/server experience

### 2. **AWS EC2**
- **Cost**: $3-15/month
- **Pros**: Highly reliable, scalable
- **Cons**: Complex setup, requires AWS knowledge
- **Best for**: Advanced users

### 3. **Google Cloud Platform**
- **Cost**: $5-20/month
- **Pros**: Reliable, good free tier credits
- **Cons**: Complex setup
- **Best for**: Users familiar with cloud platforms

### 4. **VPS Providers**
- **Cost**: $3-10/month
- **Providers**: Vultr, Linode, OVH
- **Pros**: Full control, reliable
- **Cons**: Requires server management
- **Best for**: Users with server experience

## 🔧 Required Changes for Hosting

### 1. **Environment Variables**
Instead of using `config.json`, use environment variables:

```python
import os

# In your bot code, replace:
# token = config.get('token')
# With:
token = os.getenv('DISCORD_TOKEN')
```

### 2. **Create a `requirements.txt`** (already done)
Your bot already has this file.

### 3. **Create a `Procfile`** (for Heroku/Railway)
Create a file named `Procfile` (no extension):
```
worker: python birthday_bot.py
```

### 4. **Create a `runtime.txt`** (for Heroku)
Create a file named `runtime.txt`:
```
python-3.11.0
```

## 🚀 Quick Setup Guide (Railway)

### Step 1: Prepare Your Code
1. Make sure your bot code uses environment variables
2. Ensure all files are in a GitHub repository

### Step 2: Deploy on Railway
1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project"
4. Select "Deploy from GitHub repo"
5. Choose your repository
6. Add environment variable: `DISCORD_TOKEN` = your bot token
7. Deploy!

### Step 3: Monitor
- Railway will show logs in real-time
- Bot will automatically restart if it crashes
- Free tier includes 500 hours/month

## 🔍 Monitoring Your Bot

### 1. **Uptime Monitoring**
- **UptimeRobot**: Free uptime monitoring
- **StatusCake**: Free tier available
- **Pingdom**: Paid service

### 2. **Logs**
Most hosting platforms provide logs:
- Railway: Built-in log viewer
- Render: Logs in dashboard
- Heroku: `heroku logs --tail`

## 💡 Tips for 24/7 Hosting

1. **Use Environment Variables**: Never commit your bot token to code
2. **Handle Errors Gracefully**: Add try-catch blocks for network issues
3. **Monitor Resources**: Keep an eye on memory/CPU usage
4. **Backup Data**: Your `config.json` with birthdays should be backed up
5. **Test Locally**: Always test changes before deploying

## 🆘 Troubleshooting

### Common Issues:
1. **Bot goes offline**: Check logs for errors
2. **Memory issues**: Optimize your code
3. **Rate limiting**: Add delays between API calls
4. **Token issues**: Ensure environment variable is set correctly

### Getting Help:
- Discord.py documentation
- Hosting platform documentation
- Discord developer community

## 🎯 Recommended for Beginners

**Start with Railway** - it's the easiest option:
- Simple setup
- Good free tier
- Automatic restarts
- Built-in monitoring

Once you're comfortable, you can move to more advanced options like VPS hosting for full control.
