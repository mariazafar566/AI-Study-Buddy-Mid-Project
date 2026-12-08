


from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

# Connect to Gemini
client = genai.Client()

# Send a test question
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Explain Artificial Intelligence in simple English."
)

# Display AI response
print(response.text)
