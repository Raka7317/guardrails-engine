from google import genai

client = genai.Client(api_key="")

try:
    response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Hello"
)
    print(response.text)
except Exception as e:
    print(e)