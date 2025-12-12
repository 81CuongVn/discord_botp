# Discord Bot

A smart Vietnamese Discord bot using **Pollinations AI** with integrated agent system featuring decision tree classification, search capabilities, and specialized tools.

## Features

- **Agent Decision Tree System**: Intelligent classification of user intents (weather, search, image generation, normal conversation)
- **Integrated Search Tool**: Real-time web search using Gemini models with Google Search integration
- **Advanced Weather Tool**: City detection and Vietnamese weather translations
- **AI Image Generation**: Creative image creation using Pollinations AI **Turbo model** for fast, high-quality images (no API key required!)
- **Optimized Performance**: Prioritized search-capable models (gemini-search, gemini, deepseek) with fast fallbacks
- **System Prompt Integration**: Consistent RanniBot personality across all responses
- **Conversation Memory**: Short-term memory per user for context preservation
- **Clean Discord Embeds**: Natural chatbot-like responses
- **Comprehensive Logging**: Full logging to `logs/bot.log`
- **Multi-Model Fallback**: Gemini search models → Gemini regular → DeepSeek → Free OpenAI → Local Gemini

## Agent System Architecture

The bot uses an intelligent decision tree to classify user intents:

1. **Weather Intent**: Detects weather-related queries → Activates weather API tool
2. **Search Intent**: Detects information-seeking queries → Activates web search tool
3. **Image Intent**: Detects image generation requests → Activates Pollinations AI **Turbo model** for fast image generation
4. **Normal Intent**: Regular conversation → Uses AI models with conversation context

## Quick Start (Windows)

### One-Click Setup and Run
**Simplest option - everything automated:**
```bash
setup_and_run.bat
```
This script automatically handles:
- ✅ Python version check
- ✅ Virtual environment creation
- ✅ Dependency installation
- ✅ Environment validation
- ✅ Bot startup

### Alternative Options

#### Option 1: Automated Setup Only
1. **Run setup**: Double-click `setup.bat` to create virtual environment and install dependencies
2. **Configure environment**: Create `.env` file with your API keys
3. **Run bot**: Double-click `run_bot.bat` to start the bot

#### Option 2: Manual Setup
1. Activate the virtual environment: `.\venv\Scripts\Activate.ps1`
2. Install dependencies: `pip install -r requirements.txt`
3. Create a `.env` file in the project root:
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and add your actual API keys:
   ```env
   DISCORD_TOKEN=your_actual_bot_token_here
   WEATHER_API_KEY=your_openweathermap_api_key_here
   GEMINI_API_KEY=your_gemini_api_key_here
   POLLINATIONS_API_KEY=your_pollinations_api_key_here
   ```
4. Run the bot: `python main.py` or double-click `run_bot.bat`

## File Structure

```
discord-bot-python/
├── main.py              # Main bot script with agent decision tree system
├── system_prompt.txt    # RanniBot personality and behavior guidelines
├── setup_and_run.bat    # One-click setup and run script (RECOMMENDED)
├── setup.bat            # Setup script for virtual environment
├── run_bot.bat          # Quick start script for Windows
├── test_intent.py       # Intent classification test script
├── test_image.py        # Image generation test script
├── test_performance.py  # Performance testing script
├── requirements.txt     # Dependencies
├── .env                 # Environment variables (create from template)
├── logs/                # Log files
└── README.md            # This file
```
├── setup.bat            # Automated setup script for Windows
├── .env.example         # Environment variables template
├── test_intent.py       # Intent classification test script
├── test_image.py        # Image generation test script
├── test_performance.py  # Performance optimization test script
├── requirements.txt     # Dependencies
├── .env                 # Environment variables (create this)
├── logs/                # Log files
└── README.md            # This file
```

## Performance Optimizations

The bot is optimized for minimal resource usage:

### Memory Management
- **Limited conversation history**: Max 6 messages per user (reduced from 10)
- **Optimized context building**: Only essential conversation history included
- **Efficient text processing**: Normalized text with regex caching

### Network Efficiency
- **Reduced timeouts**: Weather (8s), Search (45s), Image (20s), Fallback (12s)
- **Optimized image resolution**: 768x768 (reduced from 1024x1024)
- **Minimal API calls**: Smart model fallback chain

### Response Optimization
- **Reduced token limits**: Primary (400), Fallback (300)
- **Streamlined prompts**: Optimized context building
- **Async operations**: Non-blocking image generation

### Logging Efficiency
- **Reduced I/O**: WARNING level logging (reduced from INFO)
- **Selective debug output**: Terminal logging for development only

### Agent Decision Tree Classification:
1. **Weather Queries** → Weather Tool (OpenWeatherMap API)
2. **Search/Information Queries** → Search Tool (Gemini Search models)
3. **Image Generation** → Image Tool (Pollinations AI)
4. **Normal Conversation** → AI Response (with conversation context)

### Examples:

**Weather Tool:**
- User: "Thời tiết Hà Nội hôm nay?"
- Agent: Classifies as "weather" → Activates weather tool → Returns real-time weather data

**Search Tool:**
- User: "Tin tức công nghệ mới nhất?"
- Agent: Classifies as "search" → Activates search tool → Searches web and summarizes

**Image Tool:**
- User: "Tạo ảnh một chú mèo dễ thương"
- Agent: Classifies as "image" → Activates Pollinations AI Turbo model → Returns generated image URL

**Normal Conversation:**
- User: "Chào bạn, bạn là ai?"
- Agent: Classifies as "normal" → Uses AI models with system prompt → Returns personality-consistent response

The bot maintains conversation history per user and responds with clean Discord embeds.

## Customization

### Bot Personality
Edit the `system_prompt.txt` file to customize the bot's personality, behavior, and response style. The bot will automatically load this prompt when starting.

Example customizations:
- Change the bot's name
- Modify response style (formal/casual)
- Add specific instructions for certain topics
- Change language preferences

### Weather Tool
The bot can provide real-time weather information for major Vietnamese cities. Simply ask in Vietnamese or English.

**Supported Cities:**
- Hà Nội / Hanoi
- Sài Gòn / Hồ Chí Minh / Ho Chi Minh City
- Đà Nẵng / Da Nang
- Cần Thơ / Can Tho
- Nam Định / Nam Dinh
- Hải Phòng / Hai Phong
- Đà Lạt / Da Lat
- Huế / Hue

**Weather Information Includes:**
- Current temperature and "feels like" temperature
- Weather description (translated to Vietnamese)
- Humidity percentage
- Wind speed

### Image Generation
The bot can generate creative images using Polination AI. Simply describe what you want to create in Vietnamese or English.

**How to Use:**
- "Tạo ảnh một chú mèo dễ thương" (Create an image of a cute cat)
- "Vẽ một bức tranh phong cảnh núi rừng" (Draw a mountain landscape painting)
- "Generate image of a futuristic city" (English also works)

**Features:**
- High-quality image generation (1024x1024 resolution)
- Supports Vietnamese and English descriptions
- Creative and artistic results

### Model Selection
The bot uses **Pollinations AI** with **search-capable models** for enhanced responses:

**Primary Models (search-enabled):**
- **Gemini Search** - Gemini 2.5 Flash Lite with Google Search capability
- **Gemini** - Regular Gemini 2.5 Flash Lite (also search-capable)
- **DeepSeek** - Advanced reasoning model as final fallback

**Fallback System:**
- If search models fail, automatically switches to **free OpenAI model**
- Final fallback to **Google Gemini** for guaranteed availability

**Search Capabilities:**
- Real-time web search for current information
- Enhanced responses with up-to-date data
- Better accuracy for time-sensitive queries
- Ensures continuous operation with optimal speed

**Context Management:**
- Maintains conversation history per user (last 10 messages)
- Keeps chat context seamless across model switches
- Automatically falls back while preserving conversation flow