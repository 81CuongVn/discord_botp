class ElysiaReasoning:
    def __init__(self):
        self.rules = {
            "NEGATIVE": {
                "high_confidence": "User is distressed. Prioritize empathy and support.",
                "low_confidence": "User might be neutral or sarcastic. Clarify intent."
            },
            "POSITIVE": {
                "question": "User is curious. Provide informative response with data retrieval.",
                "statement": "User is sharing positively. Engage conversationally."
            }
        }

    def reason(self, intent, confidence, has_question, retrieved_data, history, message=""):
        # Check for weather queries first, regardless of intent
        weather_keywords = ["weather", "temperature", "forecast", "rain", "sunny", "cloudy", "hot", "cold", "thời tiết", "nhiệt độ"]
        is_weather_query = any(keyword in message.lower() for keyword in weather_keywords)
        
        # Check for image generation requests
        image_keywords = ["tạo ảnh", "vẽ", "generate image", "create image", "draw", "hình ảnh", "image", "picture", "photo"]
        is_image_query = any(keyword in message.lower() for keyword in image_keywords)
        
        if is_weather_query:
            base_reasoning = "User is asking about weather. Fetch real-time data."
            action = "Fetch real-time weather data."
        elif is_image_query:
            base_reasoning = "User is requesting image generation. Create an image based on their description."
            action = "Generate image from description."
        else:
            # Level 1: Intent analysis
            if intent == "NEGATIVE":
                if confidence > 0.8:
                    base_reasoning = self.rules["NEGATIVE"]["high_confidence"]
                    action = "Offer empathy and ask for details."
                else:
                    base_reasoning = self.rules["NEGATIVE"]["low_confidence"]
                    action = "Seek clarification."
            else:  # POSITIVE or neutral
                if has_question:
                    base_reasoning = self.rules["POSITIVE"]["question"]
                    action = "Answer question using retrieved data."
                else:
                    base_reasoning = self.rules["POSITIVE"]["statement"]
                    action = "Continue conversation naturally."

        # Level 2: Context from history
        history_length = len(history)
        if history_length > 5:
            context_reasoning = "Conversation is ongoing. Maintain coherence."
        else:
            context_reasoning = "New conversation. Be welcoming."

        # Level 3: Data availability
        if retrieved_data:
            data_reasoning = "Relevant data retrieved. Incorporate into response."
        else:
            data_reasoning = "No specific data found. Respond generally."

        # Combine reasoning
        full_reasoning = f"{base_reasoning} {context_reasoning} {data_reasoning}"

        return full_reasoning, action