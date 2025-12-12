import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
import google.generativeai as genai
import logging
import requests
import time

load_dotenv()

DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
WEATHER_API_KEY = os.getenv('WEATHER_API_KEY')
POLLINATIONS_API_KEY = os.getenv('POLLINATIONS_API_KEY')  # API key for premium models

# Setup logging (optimized for performance)
logging.basicConfig(
    filename='logs/bot.log',
    level=logging.WARNING,  # Changed from INFO to WARNING to reduce I/O
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Configure Gemini API
genai.configure(api_key=GEMINI_API_KEY)

def load_system_prompt():
    """Load system prompt from file."""
    try:
        with open('system_prompt.txt', 'r', encoding='utf-8') as f:
            return f.read().strip()
    except FileNotFoundError:
        print("Warning: system_prompt.txt not found, using default prompt")
        return "You are a helpful Discord bot. Respond naturally and helpfully to user messages."
    except Exception as e:
        print(f"Warning: Error loading system prompt: {e}")
        return "You are a helpful Discord bot. Respond naturally and helpfully to user messages."

# Load system prompt
SYSTEM_PROMPT = load_system_prompt()

def get_weather(city="Hanoi"):
    """Fetch weather data from OpenWeatherMap API."""
    print(f"🌤️ Weather Tool: Fetching weather data for city '{city}'")
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
    try:
        print("📡 Weather Tool: Sending request to OpenWeatherMap API...")
        response = requests.get(url, timeout=8)  # Reduced from 10 to 8 seconds
        print(f"📡 Weather Tool: Received response (status: {response.status_code})")

        if response.status_code == 200:
            data = response.json()
            temp = data['main']['temp']
            feels_like = data['main']['feels_like']
            humidity = data['main']['humidity']
            description = data['weather'][0]['description']
            wind_speed = data['wind']['speed']

            # Translate weather descriptions to Vietnamese
            weather_translations = {
                "clear sky": "trời quang",
                "few clouds": "ít mây",
                "scattered clouds": "mây rải rác",
                "broken clouds": "mây nhiều",
                "overcast clouds": "mây âm u",
                "light rain": "mưa nhỏ",
                "moderate rain": "mưa vừa",
                "heavy rain": "mưa to",
                "thunderstorm": "bão",
                "snow": "tuyết",
                "mist": "sương mù"
            }

            vn_description = weather_translations.get(description, description)
            result = f"Thời tiết ở {city}: {vn_description}, nhiệt độ {temp}°C (cảm giác như {feels_like}°C), độ ẩm {humidity}%, gió {wind_speed} m/s"
            print(f"✅ Weather Tool: Successfully retrieved weather data ({len(result)} characters)")
            return result
        elif response.status_code == 404:
            print(f"❌ Weather Tool: City '{city}' not found")
            return f"Không tìm thấy thông tin thời tiết cho thành phố {city}. Vui lòng kiểm tra tên thành phố."
        elif response.status_code == 401:
            print("❌ Weather Tool: API key error")
            return "Lỗi API key thời tiết. Vui lòng kiểm tra cấu hình."
        else:
            print(f"❌ Weather Tool: API error (status: {response.status_code})")
            return f"Không thể lấy thông tin thời tiết (mã lỗi: {response.status_code})"
    except requests.exceptions.Timeout:
        print("❌ Weather Tool: Request timeout")
        return "Quá thời gian chờ khi lấy thông tin thời tiết. Vui lòng thử lại."
    except requests.exceptions.RequestException as e:
        logging.error(f"Weather API request error: {e}")
        print(f"❌ Weather Tool: Request exception: {e}")
        return "Lỗi kết nối khi lấy thông tin thời tiết."
    except Exception as e:
        logging.error(f"Weather API error: {e}")
        print(f"❌ Weather Tool: Unexpected error: {e}")
        return "Dịch vụ thời tiết tạm thời không khả dụng."

def generate_image(prompt):
    """Generate image using Pollinations AI Turbo model for fast, high-quality images."""
    print(f"🎨 Image Tool: Generating image for prompt '{prompt}'")
    try:
        # Pollinations AI endpoint for image generation (no API key required)
        encoded_prompt = requests.utils.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

        # Add parameters for better quality
        params = {
            "width": 768,  # Reduced from 1024 to 768 for efficiency
            "height": 768,  # Reduced from 1024 to 768 for efficiency
            "model": "turbo",  # Use turbo model for faster generation
            "nologo": "false"  # Keep watermark for free tier
        }

        print("📡 Image Tool: Sending request to Pollinations AI Turbo model...")
        response = requests.get(url, params=params, timeout=20)  # Reduced from 30 to 20 seconds
        print(f"📡 Image Tool: Received response (status: {response.status_code})")

        if response.status_code == 200:
            # Return the image URL directly
            result = f"Ảnh đã được tạo thành công! {response.url}"
            print(f"✅ Image Tool: Successfully generated image: {response.url}")
            return result
        else:
            print(f"❌ Image Tool: Generation failed (status: {response.status_code})")
            return f"Không thể tạo ảnh (mã lỗi: {response.status_code})"

    except requests.exceptions.Timeout:
        print("❌ Image Tool: Request timeout")
        return "Quá thời gian chờ khi tạo ảnh. Vui lòng thử lại."
    except requests.exceptions.RequestException as e:
        logging.error(f"Pollinations API request error: {e}")
        print(f"❌ Image Tool: Request exception: {e}")
        return "Lỗi kết nối khi tạo ảnh."
    except Exception as e:
        logging.error(f"Image generation error: {e}")
        print(f"❌ Image Tool: Unexpected error: {e}")
        return "Dịch vụ tạo ảnh tạm thời không khả dụng."

async def generate_image_async(message, prompt):
    """Generate image asynchronously and send follow-up message with embedded image."""
    try:
        print(f"🎨 Image Tool: Starting async generation for '{prompt}'")

        # Generate image URL first
        encoded_prompt = requests.utils.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

        params = {
            "width": 768,  # Optimized resolution for efficiency
            "height": 768,
            "model": "turbo",
            "nologo": "false"
        }

        print("📡 Image Tool: Sending request to Pollinations AI Turbo model...")
        response = requests.get(url, params=params, timeout=30)
        print(f"📡 Image Tool: Received response (status: {response.status_code})")

        if response.status_code == 200:
            # Download the image
            print("📥 Image Tool: Downloading image...")
            image_data = response.content

            # Create Discord file object
            from io import BytesIO
            image_file = discord.File(BytesIO(image_data), filename=f"{prompt.replace(' ', '_')}.png")

            # Send embed with image attachment
            embed = discord.Embed(
                title=f"🎨 Ảnh được tạo: {prompt}",
                description="Tạo bởi Pollinations AI Turbo model",
                color=0x00ff00
            )
            embed.set_image(url=f"attachment://{prompt.replace(' ', '_')}.png")

            await message.reply(embed=embed, file=image_file)
            print(f"✅ Image Tool: Successfully sent embedded image for '{prompt}'")

        else:
            print(f"❌ Image Tool: Generation failed (status: {response.status_code})")
            embed = discord.Embed(
                description=f"Không thể tạo ảnh cho: **{prompt}** (mã lỗi: {response.status_code})",
                color=0xff0000
            )
            await message.reply(embed=embed)

    except requests.exceptions.Timeout:
        print("❌ Image Tool: Request timeout")
        embed = discord.Embed(
            description=f"Quá thời gian chờ khi tạo ảnh cho: **{prompt}**",
            color=0xff0000
        )
        await message.reply(embed=embed)

    except requests.exceptions.RequestException as e:
        logging.error(f"Pollinations API request error: {e}")
        print(f"❌ Image Tool: Request exception: {e}")
        embed = discord.Embed(
            description=f"Lỗi kết nối khi tạo ảnh cho: **{prompt}**",
            color=0xff0000
        )
        await message.reply(embed=embed)

    except Exception as e:
        logging.error(f"Image generation error: {e}")
        print(f"❌ Image Tool: Unexpected error: {e}")
        embed = discord.Embed(
            description=f"Dịch vụ tạo ảnh tạm thời không khả dụng cho: **{prompt}**",
            color=0xff0000
        )
        await message.reply(embed=embed)

def classify_intent(message_content):
    """Classify user intent using decision tree: weather, search, image, or normal."""
    # Use cached normalized text if possible (simple optimization)
    import re
    content_lower = message_content.lower().strip()
    content_normalized = re.sub(r'\s+', ' ', content_lower)  # Replace multiple spaces with single space

    print(f"🤖 Agent System: Classifying intent for: '{message_content[:50]}...' (normalized: '{content_normalized[:50]}...')")

    # Weather intent - highest priority (expanded keywords)
    weather_keywords = [
        "thời tiết", "weather", "nhiệt độ", "mưa", "bão", "tuyết", "sương mù", "độ ẩm", "gió",
        "thoi tiet", "nhiet do", "bao", "tuyet", "suong mu", "do am"
    ]
    if any(keyword in content_normalized for keyword in weather_keywords):
        print("🌤️ Agent System: Classified as WEATHER intent")
        return "weather"

    # Image generation intent (expanded keywords)
    image_keywords = [
        "tạo ảnh", "vẽ", "generate image", "hình ảnh", "draw", "create image",
        "tao anh", "ve", "hinh anh", "ve anh", "tao hinh"
    ]
    if any(keyword in content_normalized for keyword in image_keywords):
        print("🎨 Agent System: Classified as IMAGE intent")
        return "image"

    # Search intent - information seeking (expanded keywords)
    search_keywords = [
        "tin tức", "news", "giá", "price", "cập nhật", "update", "hôm nay", "today",
        "bây giờ", "now", "mới nhất", "latest", "tìm", "search", "kiểm tra", "check",
        "xem", "see", "tìm hiểu", "research", "báo cáo", "report", "thông tin", "information",
        "biết", "know", "hỏi", "ask", "có gì mới", "what's new", "xảy ra", "happened",
        "tim kiem", "kiem tra", "tim hieu", "bao cao", "thong tin"
    ]
    if any(keyword in content_normalized for keyword in search_keywords):
        print("🔍 Agent System: Classified as SEARCH intent")
        return "search"

    # Default to normal conversation
    print("💬 Agent System: Classified as NORMAL intent")
    return "normal"

def search_web_information(query):
    """Search web for information using Gemini Search model - Agent's search tool."""
    try:
        print(f"🔍 Agent Search Tool: Searching web for: {query}")

        headers = {
            "Authorization": f"Bearer {POLLINATIONS_API_KEY}",
            "Content-Type": "application/json"
        }

        search_prompt = f"Tìm kiếm và tóm tắt thông tin về: {query}. Hãy cung cấp thông tin chính xác, cập nhật nhất có thể."

        payload = {
            "model": "gemini-search",
            "messages": [
                {"role": "system", "content": "Bạn là một công cụ tìm kiếm thông tin. Hãy tìm kiếm thông tin chính xác và cập nhật từ web. Trả lời bằng tiếng Việt một cách ngắn gọn và hữu ích."},
                {"role": "user", "content": search_prompt}
            ],
            "max_tokens": 800,  # More tokens for search results
            "temperature": 0.3  # Lower temperature for factual search
        }

        response = requests.post(
            "https://text.pollinations.ai/openai",
            json=payload,
            headers=headers,
            timeout=60  # Longer timeout for search
        )

        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content'].strip()
            print("✅ Agent Search Tool: Web search successful")
            return content
        else:
            print(f"❌ Agent Search Tool: Search failed: {response.status_code}")
            return None

    except Exception as e:
        print(f"❌ Agent Search Tool: Search error: {e}")
        return None

        payload = {
            "model": "gemini-search",
            "messages": [
                {"role": "system", "content": "Bạn là một công cụ tìm kiếm thông tin. Hãy tìm kiếm thông tin chính xác và cập nhật từ web. Trả lời bằng tiếng Việt một cách ngắn gọn và hữu ích."},
                {"role": "user", "content": search_prompt}
            ],
            "max_tokens": 800,  # More tokens for search results
            "temperature": 0.3  # Lower temperature for factual search
        }

        response = requests.post(
            "https://text.pollinations.ai/openai",
            json=payload,
            headers=headers,
            timeout=60  # Longer timeout for search
        )

        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content'].strip()
            print("✅ Agent Search Tool: Web search successful")
            return content
        else:
            print(f"❌ Agent Search Tool: Search failed: {response.status_code}")
            return None

    except Exception as e:
        print(f"❌ Agent Search Tool: Search error: {e}")
        return None

def generate_text_with_gemini(prompt, conversation_history=None):
    """Fast Gemini fallback with minimal models."""

    # Only try the fastest Gemini model
    try:
        print("🧠 Agent System: Using Gemini fallback (all Pollinations models failed)")
        print(f"📝 Agent System: Gemini prompt length: {len(prompt)} characters")

        model = genai.GenerativeModel("models/gemini-1.5-flash")  # Fastest Gemini model

        # Create simple context
        context = "Bạn là một trợ lý AI thông minh, luôn trả lời bằng tiếng Việt.\n\n"

        # Add minimal conversation history
        if conversation_history:
            context += "Lịch sử:\n"
            for msg in conversation_history[-2:]:  # Only last 2 messages for speed
                context += msg + "\n"
            context += "\n"

        context += f"Tin nhắn: {prompt}\n\nTrả lời ngắn gọn."
        print(f"📝 Agent System: Gemini context length: {len(context)} characters")

        print("📡 Agent System: Sending request to Gemini API...")
        response = model.generate_content(context)
        content = response.text.strip()

        print(f"✅ Agent System: Gemini success ({len(content)} characters)")
        return content

    except Exception as e:
        print(f"❌ Agent System: Gemini failed: {e}")
        return "Xin lỗi, dịch vụ AI tạm thời không khả dụng. Vui lòng thử lại sau."

def generate_text_with_pollinations(prompt, conversation_history=None):
    """Generate text using Pollinations AI with integrated search tool system."""

    # Use search-capable models for better responses
    search_models = [
        "gemini-search",  # PRIMARY: Gemini with Google Search capability
        "gemini",         # Fallback: Regular Gemini (also has search)
        "deepseek"        # Final fallback: DeepSeek reasoning
    ]

    headers = {
        "Authorization": f"Bearer {POLLINATIONS_API_KEY}",
        "Content-Type": "application/json"
    }

    for model in search_models:
        try:
            print(f"🧠 Agent System: Trying model: {model}")

            # Build messages array
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]

            # Add conversation history (keep only essential context)
            if conversation_history:
                # Only keep last 2 exchanges (4 messages) for speed
                recent_history = conversation_history[-4:]
                for msg in recent_history:
                    if msg.startswith("User: "):
                        messages.append({"role": "user", "content": msg[6:]})
                    elif msg.startswith("Bot: "):
                        messages.append({"role": "assistant", "content": msg[5:]})

            # Add current prompt
            messages.append({"role": "user", "content": prompt})
            print(f"📝 Agent System: Built message array with {len(messages)} messages")

            payload = {
                "model": model,
                "messages": messages,
                "max_tokens": 400,  # Reduced from 500 to 400 for efficiency
                "temperature": 0.7  # Higher temperature for search responses
            }

            print(f"📡 Agent System: Sending request to {model}...")
            response = requests.post(
                "https://text.pollinations.ai/openai",
                json=payload,
                headers=headers,
                timeout=35  # Reduced from 45 to 35 seconds for search models
            )
            print(f"📡 Agent System: Received response from {model} (status: {response.status_code})")

            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content'].strip()
                print(f"✅ Agent System: {model} success")
                return content
            else:
                print(f"❌ Agent System: {model} failed: {response.status_code} - {response.text[:100]}")
                continue

        except Exception as e:
            print(f"❌ Agent System: Error with {model}: {e}")
            continue

    # Fast fallback to free openai model
    print("🔄 Agent System: All search models failed, using free openai model...")
    try:
        payload = {
            "model": "openai",
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 300  # Reduced from 500 to 300 for fallback efficiency
        }

        print("📡 Agent System: Sending request to free openai model...")
        response = requests.post(
            "https://text.pollinations.ai/openai",
            json=payload,
            timeout=12  # Reduced from 15 to 12 seconds for fallback
        )
        print(f"📡 Agent System: Received response from free openai (status: {response.status_code})")

        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content'].strip()
            print("✅ Agent System: Free openai fallback success")
            return content

    except Exception as e:
        print(f"❌ Agent System: Free model failed: {e}")

    # Final fast fallback to Gemini
    print("🔄 Agent System: Using Gemini fallback...")
    print("📡 Agent System: Calling generate_text_with_gemini...")
    result = generate_text_with_gemini(prompt, conversation_history)
    print("✅ Agent System: Gemini fallback completed")
    return result
    return result

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

# Short-term memory: dict of user_id -> list of messages
user_memories = {}

MAX_HISTORY = 6  # Reduced to save memory

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}')
    logging.info(f'Bot logged in as {bot.user}')

    print("🤖 Agent System: Bot is ready! Integrated search tool active.")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if str(message.channel.id) != "1407985996900864041":
        return

    user_id = str(message.author.id)

    # Initialize memory if not exists
    if user_id not in user_memories:
        user_memories[user_id] = []

    # Add user message to history
    user_memories[user_id].append(f"User: {message.content}")

    # Keep only last MAX_HISTORY messages
    if len(user_memories[user_id]) > MAX_HISTORY:
        user_memories[user_id] = user_memories[user_id][-MAX_HISTORY:]

    print(f"🧠 Memory: User {user_id} has {len(user_memories[user_id])} messages in history")
    logging.info(f"User {user_id}: {message.content}")
    print(f"👤 User {message.author.name} ({user_id}): {message.content}")

    # Show typing indicator while generating response
    async with message.channel.typing():
        # Agent Decision Tree: Classify intent and activate appropriate tool
        intent = classify_intent(message.content)
        retrieved_data = ""

        if intent == "weather":
            print("🌤️ Agent System: Weather tool activated via decision tree")
            city = "Hanoi"  # default
            vietnamese_cities = {
                "hà nội": "Hanoi", "sài gòn": "Ho Chi Minh City", "đà nẵng": "Da Nang",
                "cần thơ": "Can Tho", "nam định": "Nam Dinh", "hải phòng": "Hai Phong"
            }

            message_lower = message.content.lower()
            for vn_city, en_city in vietnamese_cities.items():
                if vn_city in message_lower:
                    city = en_city
                    break

            retrieved_data = get_weather(city)
            print(f"🌤️ Weather Tool: Retrieved data for city '{city}'")

        elif intent == "image":
            print("🎨 Agent System: Image generation tool activated via decision tree")
            image_prompt = message.content.strip()
            prefixes_to_remove = ["tạo ảnh", "vẽ", "generate image", "create image", "draw", "hình ảnh"]
            for prefix in prefixes_to_remove:
                if image_prompt.lower().startswith(prefix):
                    image_prompt = image_prompt[len(prefix):].strip()
                    break

            # Send immediate response to avoid Discord timeout
            embed = discord.Embed(description=f"🎨 Đang tạo ảnh cho: **{image_prompt}**\nVui lòng chờ trong giây lát...", color=0x00ff00)
            await message.reply(embed=embed)
            print(f"🎨 Image Tool: Sent immediate response for prompt '{image_prompt}'")

            # Generate image asynchronously to avoid blocking
            import asyncio
            asyncio.create_task(generate_image_async(message, image_prompt))
            return  # Exit early to avoid double response

        elif intent == "search":
            print("🤖 Agent System: Detected need for information search, activating search tool...")
            search_query = message.content.strip()
            search_result = search_web_information(search_query)
            if search_result:
                retrieved_data = f"Thông tin từ công cụ tìm kiếm:\n{search_result}"
                print("✅ Agent System: Search tool provided information")
            else:
                retrieved_data = "Không thể tìm kiếm thông tin từ web, sẽ trả lời dựa trên kiến thức có sẵn."
                print("⚠️ Agent System: Search tool failed, using knowledge base")

        # Create prompt using system prompt (optimize context building)
        context_parts = [f"Lịch sử chat:"]

        # Only add recent conversation history (last 2 exchanges)
        recent_messages = user_memories[user_id][-4:]  # Last 4 messages = 2 exchanges
        for msg in recent_messages:
            context_parts.append(msg)

        context_parts.append(f"\nTin nhắn mới: {message.content}")

        if retrieved_data:
            context_parts.append(f"\nThông tin từ công cụ: {retrieved_data}")

        context = "\n".join(context_parts)
        prompt = f"{SYSTEM_PROMPT}\n\n{context}\n\nTrả lời tự nhiên, hữu ích."

        print(f"🤖 Agent System: Created prompt with {len(prompt)} characters (optimized)")
        if retrieved_data:
            print(f"📋 Agent System: Using tool data: {retrieved_data[:100]}...")

        try:
            # Generate response using agent system with integrated search tool
            print("🧠 Agent System: Calling AI model for response...")
            bot_reply = generate_text_with_pollinations(prompt, user_memories[user_id])
            print(f"✅ Agent System: AI response generated ({len(bot_reply)} characters)")

            # Add to history
            user_memories[user_id].append(f"Bot: {bot_reply}")
            if len(user_memories[user_id]) > MAX_HISTORY:
                user_memories[user_id] = user_memories[user_id][-MAX_HISTORY:]

            print(f"🧠 Memory: Added bot response to user {user_id} history (total: {len(user_memories[user_id])} messages)")

            # Simple embed response
            embed = discord.Embed(description=bot_reply, color=0x00ff00)
            await message.reply(embed=embed)
            print(f"📤 Bot Response: Sent to Discord ({len(bot_reply)} characters)")

        except Exception as e:
            logging.error(f"Error: {e}")
            print(f"❌ Agent System: Error occurred: {e}")
            embed = discord.Embed(description="Có lỗi xảy ra, vui lòng thử lại!", color=0xff0000)
            await message.reply(embed=embed)

bot.run(DISCORD_TOKEN)