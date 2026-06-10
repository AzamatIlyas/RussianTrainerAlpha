
from app.db.repo.question import QuestionDAO
from app.schema.question import SQuestionRequest, SQuestionUpdate

class QuestionService:

    @classmethod
    async def get_test_questions(cls, test_id: int):
        return await QuestionDAO.get_test_questions(test_id=test_id)
    

    @classmethod
    async def create_test_question(cls, test_id: int, question: SQuestionRequest):
        return await QuestionDAO.create(
            test_id=test_id, 
            word_id=question.word_id, 
            question_text=question.question_text, 
            correct_answer=question.correct_answer
        )
    
    @classmethod
    async def update_test_question(cls, test_id: int, question_id: int, data: SQuestionUpdate):
        return await QuestionDAO.update_test_question(test_id=test_id, question_id=question_id, data=data)


    # @classmethod
    # async def answer_question():
