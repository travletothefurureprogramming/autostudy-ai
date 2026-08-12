from ollama import chat
import json
import logging

logger = logging.getLogger(__name__)

class AIError(Exception):
    """Custom exception for AI errors"""
    pass

def explain(text, model="qwen2.5:3b", tone="balanced", points_count=5):
    """
    Generate summary with key points.
    
    Args:
        text (str): Content to summarize
        model (str): Ollama model to use
        tone (str): Summary tone - "casual", "academic", "technical", "balanced"
        points_count (int): Number of key points (3-10)
        
    Returns:
        str: Summary with key points
    """
    if not text or not text.strip():
        return "❌ Σφάλμα: Δεν δόθηκε κείμενο για ανάλυση"
    
    tone_instructions = {
        "casual": "Make it conversational and easy to understand",
        "academic": "Use formal academic language",
        "technical": "Focus on technical details and specifications",
        "balanced": "Provide a balanced overview"
    }
    
    tone_text = tone_instructions.get(tone, tone_instructions["balanced"])
    
    try:
        prompt = f"""You are a study assistant. Read the following text and provide {points_count} key points in English.
Tone: {tone_text}
Ignore technical details like file size, bytes, PDF version, and metadata.

Text:
{text[:4000]}

Provide only:
- {points_count} key points
- Short sentences (1-2 lines each)
- In English
- Clear and concise"""

        response = chat(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            options={
                "num_predict": 512,
                "temperature": 0.2
            }
        )
        
        result = response.get("message", {}).get("content", "")
        if not result:
            return "❌ Αδυναμία λήψης απάντησης από το AI"
        
        return result
        
    except Exception as e:
        logger.error(f"AI explain error: {str(e)}")
        return f"❌ AI Error: {str(e)}"

def generate_flashcards(text, model="qwen2.5:3b", card_count=7):
    """
    Generate flashcards from text.
    
    Args:
        text (str): Content to create flashcards from
        model (str): Ollama model to use
        card_count (int): Number of flashcards to generate (5-15)
        
    Returns:
        list: List of flashcard dicts with "question" and "answer"
    """
    if not text or not text.strip():
        return []
    
    card_count = max(5, min(card_count, 15))  # Clamp between 5-15
    
    try:
        prompt = f"""Based on the following text, create {card_count} study flashcards.
You MUST return ONLY a valid JSON array of objects. No markdown formatting, no extra text, just the raw JSON.
Each object must have exactly two keys: "question" and "answer".
Questions should be clear and specific.
Answers should be concise but complete.

Text:
{text[:4000]}"""

        response = chat(
            model=model,
            messages=[
                {"role": "system", "content": "You are a study assistant that creates educational flashcards."},
                {"role": "user", "content": prompt}
            ],
            options={
                "num_predict": 1024,
                "temperature": 0.2
            }
        )
        
        ai_output = response.get("message", {}).get("content", "").strip()
        
        # Clean markdown code blocks
        if ai_output.startswith("```json"):
            ai_output = ai_output[7:]
        if ai_output.startswith("```"):
            ai_output = ai_output[3:]
        if ai_output.endswith("```"):
            ai_output = ai_output[:-3]
        
        ai_output = ai_output.strip()
        
        # Parse JSON
        flashcards = json.loads(ai_output)
        
        # Validate format
        if not isinstance(flashcards, list):
            raise ValueError("Response is not a list")
        
        # Clean and validate each flashcard
        cleaned = []
        for card in flashcards:
            if isinstance(card, dict) and "question" in card and "answer" in card:
                cleaned.append({
                    "question": str(card["question"]).strip(),
                    "answer": str(card["answer"]).strip(),
                    "difficulty": "medium"
                })
        
        return cleaned if cleaned else default_flashcards()
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing error in flashcards: {str(e)}")
        return default_flashcards()
    except Exception as e:
        logger.error(f"Error generating flashcards: {str(e)}")
        return default_flashcards()

def default_flashcards():
    """Return default flashcard if generation fails"""
    return [{
        "question": "Πώς χρησιμοποιώ το AutoStudy AI;",
        "answer": "Ανέβασε ένα PDF, και το AI θα δημιουργήσει summaries και flashcards αυτόματα.",
        "difficulty": "easy"
    }]

def generate_quiz_questions(text, model="qwen2.5:3b", question_count=8):
    """
    Generate multiple choice quiz questions.
    
    Args:
        text (str): Content to create quiz from
        model (str): Ollama model to use
        question_count (int): Number of questions (5-20)
        
    Returns:
        list: List of quiz question dicts
    """
    if not text or not text.strip():
        return []
    
    question_count = max(5, min(question_count, 20))
    
    try:
        prompt = f"""Based on the following text, create {question_count} multiple choice quiz questions.
Return ONLY valid JSON array. No other text.
Each question object must have:
- "question": the question text
- "options": array of 4 answer options
- "correct": index of correct option (0-3)
- "explanation": why this is correct

Text:
{text[:5000]}"""

        response = chat(
            model=model,
            messages=[
                {"role": "system", "content": "You create educational multiple choice quiz questions."},
                {"role": "user", "content": prompt}
            ],
            options={
                "num_predict": 2000,
                "temperature": 0.3
            }
        )
        
        ai_output = response.get("message", {}).get("content", "").strip()
        
        # Clean markdown
        if ai_output.startswith("```json"):
            ai_output = ai_output[7:]
        if ai_output.startswith("```"):
            ai_output = ai_output[3:]
        if ai_output.endswith("```"):
            ai_output = ai_output[:-3]
        
        questions = json.loads(ai_output.strip())
        
        # Validate
        validated = []
        for q in questions:
            if all(k in q for k in ["question", "options", "correct", "explanation"]):
                if len(q["options"]) == 4 and 0 <= q["correct"] <= 3:
                    validated.append(q)
        
        return validated
        
    except Exception as e:
        logger.error(f"Error generating quiz questions: {str(e)}")
        return []