import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
print(f"Key loaded: {api_key[:10]}...")

genai.configure(api_key=api_key)

try:
    print("Testing Embedding...")
    result = genai.embed_content(
        model="models/embedding-001",
        content="Hello world",
        task_type="retrieval_document",
        title="Test"
    )
    print("Embedding Success!")
    print(f"Vector length: {len(result['embedding'])}")
except Exception as e:
    print("Embedding Failed!")
    print(e)
    import traceback
    traceback.print_exc()

try:
    print("\nTesting Chat...")
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content("Hello")
    print(f"Chat Response: {response.text}")
except Exception as e:
    print("Chat Failed!")
    print(e)
