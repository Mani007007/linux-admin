
from dotenv import load_dotenv
from google import genai
import time

load_dotenv()

client = genai.Client()

print("Sending request to Gemini...")

start = time.time()

try:
    response = client.models.generate_content(
model="gemini-3.5-flash-lite",
        contents="You are a Linux administrator assistant. Reply with: Gemini is ready!",
    )

    print("Response:", response.text)
    print(f"Duration: {time.time() - start:.2f} seconds")

except Exception as exc:
    print("Error:", type(exc).__name__, str(exc))
