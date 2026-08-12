from modules.ai import generate_quiz_questions
import random
import logging

logger = logging.getLogger(__name__)

class QuizGenerator:
    """Generate and manage quizzes from document content"""
    
    @staticmethod
    def create_quiz(text, question_count=8, randomize=True):
        """
        Create a quiz from text content.
        
        Args:
            text (str): Content to create quiz from
            question_count (int): Number of questions
            randomize (bool): Randomize question order
            
        Returns:
            dict: Quiz with metadata and questions
        """
        try:
            questions = generate_quiz_questions(text, question_count=question_count)
            
            if not questions:
                return {"success": False, "error": "Αδυναμία δημιουργίας ερωτήσεων"}
            
            if randomize:
                random.shuffle(questions)
            
            return {
                "success": True,
                "total_questions": len(questions),
                "questions": questions
            }
        except Exception as e:
            logger.error(f"Quiz creation error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def calculate_score(answers, questions):
        """
        Calculate quiz score.
        
        Args:
            answers (list): User's answers (list of selected indices)
            questions (list): Quiz questions
            
        Returns:
            dict: Score and detailed results
        """
        if len(answers) != len(questions):
            return {"error": "Answer count mismatch"}
        
        correct = 0
        results = []
        
        for i, (answer, question) in enumerate(zip(answers, questions)):
            is_correct = answer == question.get("correct")
            if is_correct:
                correct += 1
            
            results.append({
                "question_index": i,
                "question": question.get("question"),
                "user_answer": question["options"][answer] if 0 <= answer < len(question["options"]) else None,
                "correct_answer": question["options"][question.get("correct", 0)],
                "is_correct": is_correct,
                "explanation": question.get("explanation", "")
            })
        
        percentage = (correct / len(questions) * 100) if questions else 0
        
        return {
            "score": percentage,
            "correct_answers": correct,
            "total_questions": len(questions),
            "results": results
        }
    
    @staticmethod
    def get_performance_feedback(score):
        """
        Get feedback based on score.
        
        Args:
            score (float): Percentage score (0-100)
            
        Returns:
            dict: Feedback message and difficulty suggestion
        """
        if score >= 90:
            return {
                "feedback": "🎉 Εξαιρετικό! Κατέκτησες αυτό το θέμα!",
                "level": "advanced",
                "emoji": "🌟"
            }
        elif score >= 75:
            return {
                "feedback": "👍 Καλή δουλειά! Μπορείς να βελτιωθείς λίγο ακόμα.",
                "level": "intermediate",
                "emoji": "💪"
            }
        elif score >= 60:
            return {
                "feedback": "📚 Καλή προσπάθεια! Δοκίμασε να μελετήσεις τα εύκολα σημεία.",
                "level": "beginner",
                "emoji": "📖"
            }
        else:
            return {
                "feedback": "💡 Ας δοκιμάσουμε ξανά! Αναθεώρησε το υλικό και προσπάθησε αργότερα.",
                "level": "review",
                "emoji": "🔄"
            }

class SpacedRepetition:
    """Spaced repetition algorithm for flashcards"""
    
    @staticmethod
    def calculate_next_review(review_count, correct_count):
        """
        Calculate when flashcard should be reviewed next.
        Based on simple SM-2 algorithm concept.
        
        Args:
            review_count (int): Number of times reviewed
            correct_count (int): Number of correct answers
            
        Returns:
            int: Days until next review
        """
        if review_count == 0:
            return 1
        
        accuracy = correct_count / review_count if review_count > 0 else 0
        
        if accuracy < 0.5:
            return 1  # Review tomorrow
        elif accuracy < 0.75:
            return 3  # Review in 3 days
        elif accuracy < 0.9:
            return 7  # Review in a week
        else:
            return 14  # Review in two weeks
    
    @staticmethod
    def get_due_cards(flashcards):
        """
        Get flashcards that are due for review.
        
        Args:
            flashcards (list): List of flashcard objects
            
        Returns:
            list: Flashcards due for review
        """
        from datetime import datetime, timedelta
        
        due = []
        now = datetime.utcnow()
        
        for card in flashcards:
            if not card.last_reviewed:
                due.append(card)
            else:
                next_review = card.last_reviewed + timedelta(
                    days=SpacedRepetition.calculate_next_review(
                        card.review_count,
                        card.correct_count
                    )
                )
                if now >= next_review:
                    due.append(card)
        
        return due