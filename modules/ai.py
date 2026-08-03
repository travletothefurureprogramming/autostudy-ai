# ai.py
from ollama import chat

def explain(text):
    try:
        response = chat(
            model="qwen2.5:3b",
            messages=[
                {
                    "role": "user",
                    "content": f"""You are a study assistant. Read the following PDF text and provide 5 key points in English. Ignore technical details like file size, bytes, PDF version, and metadata.

PDF Text:
{text}

Provide only:
- 5 key points
- Short sentences
- In English"""
                }
            ],
            options={
                "num_predict": 512,
                "temperature": 0.2
            }
        )
        return response["message"]["content"]
    except Exception as e:
        return f"❌ AI Error: {str(e)}"