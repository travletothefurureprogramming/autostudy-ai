from ollama import chat
import json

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

def generate_flashcards(text):
    try:
        prompt = f"""
            Based on the following text, create 5 to 8 study flashcards. 
            You MUST return ONLY a valid JSON array of objects. No markdown formatting, no extra text, just the raw JSON.
            Each object must have exactly two keys: "question" and "answer".
            
            Text:
            {text[:4000]}
        """
        response = chat(
            model="qwen2.5:3b",
            messages=[
                {"role": "system", "content": "You are a study assistant."},
                {"role": "user", "content": prompt}
            ],
            options={
                "num_predict": 512,
                "temperature": 0.2
            }
        )
        
        ai_output = response["message"]["content"].strip()
        
        if ai_output.startswith("```json"):
            ai_output = ai_output[7:]
        if ai_output.startswith("```"):
            ai_output = ai_output[3:]
        if ai_output.endswith("```"):
            ai_output = ai_output[:-3]
            
        flashcards = json.loads(ai_output.strip())
        return flashcards
        
    except Exception as e:
        print(f"Error generating flashcards: {e}")
        return [{"question": "Error", "answer": "Could not parse flashcards from AI output."}]