from enum import Enum, auto

from ...misc import utils as utils


class TriviaQuestionType(Enum):

    MULTIPLE_CHOICE = auto()
    QUESTION_ANSWER = auto()
    TRUE_FALSE = auto()

    def toStr(self) -> str:
        match self:
            case TriviaQuestionType.MULTIPLE_CHOICE: return 'multiple-choice'
            case TriviaQuestionType.QUESTION_ANSWER: return 'question-answer'
            case TriviaQuestionType.TRUE_FALSE: return 'true-false'
            case _: raise RuntimeError(f'unknown TriviaQuestionType: \"{self}\"')
