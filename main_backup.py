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

# Setup logging
logging.basicConfig(filename='logs/bot.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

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
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
    try:
        response = requests.get(url, timeout=10)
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
            
            return f"Thời tiết ở {city}: {vn_description}, nhiệt độ {temp}°C (cảm giác như {feels_like}°C), độ ẩm {humidity}%, gió {wind_speed} m/s"
        elif response.status_code == 404:
            return f"Không tìm thấy thông tin thời tiết cho thành phố {city}. Vui lòng kiểm tra tên thành phố."
        elif response.status_code == 401:
            return "Lỗi API key thời tiết. Vui lòng kiểm tra cấu hình."
        else:
            return f"Không thể lấy thông tin thời tiết (mã lỗi: {response.status_code})"
    except requests.exceptions.Timeout:
        return "Quá thời gian chờ khi lấy thông tin thời tiết. Vui lòng thử lại."
    except requests.exceptions.RequestException as e:
        logging.error(f"Weather API request error: {e}")
        return "Lỗi kết nối khi lấy thông tin thời tiết."
    except Exception as e:
        logging.error(f"Weather API error: {e}")
        return "Dịch vụ thời tiết tạm thời không khả dụng."

def generate_image(prompt):
    """Generate image using Pollinations AI API."""
    try:
        # Pollinations AI endpoint for image generation (no API key required)
        encoded_prompt = requests.utils.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"
        
        # Add parameters for better quality
        params = {
            "width": 1024,
            "height": 1024,
            "model": "flux",  # Use flux model for better quality
            "nologo": "false"  # Keep watermark for free tier
        }
        
        response = requests.get(url, params=params, timeout=60)
        
        if response.status_code == 200:
            # Return the image URL directly
            return f"Ảnh đã được tạo thành công! {response.url}"
        else:
            return f"Không thể tạo ảnh (mã lỗi: {response.status_code})"
            
    except requests.exceptions.Timeout:
        return "Quá thời gian chờ khi tạo ảnh. Vui lòng thử lại."
    except requests.exceptions.RequestException as e:
        logging.error(f"Pollinations API request error: {e}")
        return "Lỗi kết nối khi tạo ảnh."
    except Exception as e:
        logging.error(f"Image generation error: {e}")
        return "Dịch vụ tạo ảnh tạm thời không khả dụng."

def generate_text_with_gemini(prompt, conversation_history=None):
    """Fast Gemini fallback with minimal models."""

    # Only try the fastest Gemini model
    try:
        print("🧠 Using Gemini fallback")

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

        response = model.generate_content(context)
        content = response.text.strip()

        print("✅ Gemini success")
        return content

    except Exception as e:
        print(f"❌ Gemini failed: {e}")
        return "Xin lỗi, dịch vụ AI tạm thời không khả dụng. Vui lòng thử lại sau."

def search_web_information(query):
    """Search web for information using Gemini Search model."""
    try:
        print(f"🔍 Searching web for: {query}")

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
            print("✅ Web search successful")
            return content
        else:
            print(f"❌ Search failed: {response.status_code}")
            return None

    except Exception as e:
        print(f"❌ Search error: {e}")
        return None

def agent_reasoning_with_search(user_message, user_memories):
    """Agent reasoning with integrated search capability."""

    # Simple reasoning: detect if search is needed
    search_keywords = [
        "thời tiết", "weather", "tin tức", "news", "giá", "price", "cập nhật", "update",
        "hôm nay", "today", "bây giờ", "now", "mới nhất", "latest", "tìm", "search",
        "kiểm tra", "check", "xem", "see", "tìm hiểu", "research"
    ]

    needs_search = any(keyword in user_message.lower() for keyword in search_keywords)

    retrieved_data = ""
    if needs_search:
        print("🤖 Agent detected need for search, activating search tool...")
        search_result = search_web_information(user_message)
        if search_result:
            retrieved_data = f"Thông tin tìm kiếm được:\n{search_result}"
        else:
            retrieved_data = "Không thể tìm kiếm thông tin, sẽ trả lời dựa trên kiến thức có sẵn."

    # Create context with search results if available
    context = f"Lịch sử chat:\n" + "\n".join(user_memories[-3:])
    context += f"\n\nTin nhắn mới: {user_message}"
    if retrieved_data:
        context += f"\n\n{retrieved_data}"

    prompt = f"{SYSTEM_PROMPT}\n\n{context}\n\nTrả lời một cách tự nhiên và hữu ích, sử dụng thông tin tìm kiếm được nếu có."

    return prompt
    """Generate text using Pollinations AI with search-capable models."""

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
            print(f"🧠 Trying search model: {model}")

            # Build messages array
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]

            # Add conversation history if available
            if conversation_history:
                for msg in conversation_history[-4:]:  # Reduced to 4 messages for speed
                    if msg.startswith("User: "):
                        messages.append({"role": "user", "content": msg[6:]})
                    elif msg.startswith("Bot: "):
                        messages.append({"role": "assistant", "content": msg[5:]})

            # Add current prompt
            messages.append({"role": "user", "content": prompt})

            payload = {
                "model": model,
                "messages": messages,
                "max_tokens": 500,
                "temperature": 0.7  # Higher temperature for search responses
            }

            response = requests.post(
                "https://text.pollinations.ai/openai",
                json=payload,
                headers=headers,
                timeout=45  # Longer timeout for search models
            )

            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content'].strip()
                print(f"✅ {model} success")
                return content
            else:
                print(f"❌ {model} failed: {response.status_code} - {response.text[:100]}")
                continue

        except Exception as e:
            print(f"❌ Error with {model}: {e}")
            continue

    # Fast fallback to free openai model
    print("🔄 All search models failed, using free openai model...")
    try:
        payload = {
            "model": "openai",
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 500
        }

        response = requests.post(
            "https://text.pollinations.ai/openai",
            json=payload,
            timeout=15  # Very short timeout for fallback
        )

        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content'].strip()
            print("✅ Free openai fallback success")
            return content

    except Exception as e:
        print(f"❌ Free model failed: {e}")

    # Final fast fallback to Gemini
    print("🔄 Using Gemini fallback...")
    return generate_text_with_gemini(prompt, conversation_history)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

# Short-term memory: dict of user_id -> list of messages
user_memories = {}

MAX_HISTORY = 10  # Limit to avoid token overflow

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}')
    logging.info(f'Bot logged in as {bot.user}')
    
    # Commented out Gemini model listing - using Pollinations AI instead
    # try:
    #     models = genai.list_models()
    #     print("Available Gemini models:")
    #     for model in models:
    #         if 'generateContent' in model.supported_generation_methods:
    #             print(f"- {model.name}")
    # except Exception as e:
    #     print(f"Error listing models: {e}")
    
    print("🤖 Bot is ready! Using Pollinations AI with Gemma 27B model.")

@bot.event
async def on_message(message):
    if message.author == bot.user:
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
    
    logging.info(f"User {user_id}: {message.content}")

    # Show typing indicator while generating response
    async with message.channel.typing():
        # Simple intent detection
        has_question = "?" in message.content or message.content.lower().startswith(("có", "là", "thế nào", "sao", "tại sao"))

        # Quick weather detection
        retrieved_data = ""
        if has_question and any(word in message.content.lower() for word in ["thời tiết", "weather", "nhiệt độ", "mưa"]):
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

        # Quick image detection
        elif any(word in message.content.lower() for word in ["tạo ảnh", "vẽ", "generate image", "hình ảnh"]):
            image_prompt = message.content.strip()
            prefixes_to_remove = ["tạo ảnh", "vẽ", "generate image", "create image", "draw", "hình ảnh"]
            for prefix in prefixes_to_remove:
                if image_prompt.lower().startswith(prefix):
                    image_prompt = image_prompt[len(prefix):].strip()
                    break

            retrieved_data = generate_image(image_prompt)

        # Create prompt using system prompt
        context = f"Lịch sử chat:\n" + "\n".join(user_memories[user_id][-3:]) + f"\n\nTin nhắn mới: {message.content}"
        if retrieved_data:
            context += f"\n\nThông tin bổ sung: {retrieved_data}"

        prompt = f"{SYSTEM_PROMPT}\n\n{context}\n\nTrả lời tự nhiên, hữu ích."

        try:
            # Generate response
            bot_reply = generate_text_with_pollinations(prompt, user_memories[user_id])

            # Add to history
            user_memories[user_id].append(f"Bot: {bot_reply}")
            if len(user_memories[user_id]) > MAX_HISTORY:
                user_memories[user_id] = user_memories[user_id][-MAX_HISTORY:]

            # Simple embed response
            embed = discord.Embed(description=bot_reply, color=0x00ff00)
            await message.reply(embed=embed)

        except Exception as e:
            logging.error(f"Error: {e}")
            embed = discord.Embed(description="Có lỗi xảy ra, vui lòng thử lại!", color=0xff0000)
            await message.reply(embed=embed)

bot.run(DISCORD_TOKEN)