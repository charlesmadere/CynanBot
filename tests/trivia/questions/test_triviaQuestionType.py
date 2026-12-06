from src.trivia.questions.triviaQuestionType import TriviaQuestionType


class TestTriviaQuestionType:

    def test_toStr_withAll(self):
        results: set[str] = set()

        for triviaQuestionType in TriviaQuestionType:
            results.add(triviaQuestionType.toStr())

        assert len(results) == len(TriviaQuestionType)

    def test_toStr_withMultipleChoice(self):
        result = TriviaQuestionType.MULTIPLE_CHOICE.toStr()
        assert result == 'multiple-choice'

    def test_toStr_withQuestionAnswer(self):
        result = TriviaQuestionType.QUESTION_ANSWER.toStr()
        assert result == 'question-answer'

    def test_toStr_withTrueFalse(self):
        result = TriviaQuestionType.TRUE_FALSE.toStr()
        assert result == 'true-false'
