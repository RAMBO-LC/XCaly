from typing import Dict

class ContextEngine:
    def __init__(self):
        self.location = "New York, NY" # Default/Mock
        
    def get_weather(self) -> str:
        # Mock weather
        return "Sunny, 72°F"

    def get_traffic(self, destination: str) -> str:
        # Mock traffic
        return "Heavy traffic, +15 mins delay"

    def get_context(self) -> Dict[str, str]:
        return {
            "weather": self.get_weather(),
            "location": self.location
        }
