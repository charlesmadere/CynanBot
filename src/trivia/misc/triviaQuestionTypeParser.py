import re
from typing import Any, Collection, Final, Pattern

from frozendict import frozendict
from frozenlist import FrozenList

from .triviaQuestionTypeParserInterface import TriviaQuestionTypeParserInterface
from ..questions.triviaQuestionType import TriviaQuestionType
from ...misc import utils as utils


class TriviaQuestionTypeParser(TriviaQuestionTypeParserInterface):

    def __init__(self):
        self.__questionTypeParsers: Final[frozendict[TriviaQuestionType, Collection[Pattern]]] = self.__buildQuestionTypeParsers()

    def __buildQuestionTypeParsers(self) -> frozendict[TriviaQuestionType, Collection[Pattern]]:
        multipleChoice: FrozenList[Pattern] = FrozenList()
        multipleChoice.append(re.compile(r'^\s*multi(?:ple)?\s*$', re.IGNORECASE))
        multipleChoice.append(re.compile(r'^\s*multi(?:ple)?(?:\s+|_|-)?choice\s*$', re.IGNORECASE))
        multipleChoice.freeze()

        questionAnswer: FrozenList[Pattern] = FrozenList()
        questionAnswer.append(re.compile(r'^\s*q(?:uestion)?(?:\s+|_|-)?a(?:nswer)?\s*$', re.IGNORECASE))
        questionAnswer.freeze()

        trueFalse: FrozenList[Pattern] = FrozenList()
        trueFalse.append(re.compile(r'^\s*bool(?:ean)?\s*$', re.IGNORECASE))
        trueFalse.append(re.compile(r'^\s*t(?:rue)?(?:\s+|_|-)?f(?:alse)?\s*$', re.IGNORECASE))
        trueFalse.freeze()

        return frozendict({
            TriviaQuestionType.MULTIPLE_CHOICE: multipleChoice,
            TriviaQuestionType.QUESTION_ANSWER: questionAnswer,
            TriviaQuestionType.TRUE_FALSE: trueFalse,
        })

    async def parse(
        self,
        triviaQuestionType: str | Any | None,
    ) -> TriviaQuestionType:
        if not utils.isValidStr(triviaQuestionType):
            raise TypeError(f'triviaQuestionType argument is malformed: \"{triviaQuestionType}\"')

        for questionType, patterns in self.__questionTypeParsers.items():
            for pattern in patterns:
                if pattern.fullmatch(triviaQuestionType) is not None:
                    return questionType

        raise ValueError(f'Encountered unknown TriviaQuestionType: \"{triviaQuestionType}\"')

    async def serialize(
        self,
        triviaQuestionType: TriviaQuestionType,
    ) -> str:
        if not isinstance(triviaQuestionType, TriviaQuestionType):
            raise TypeError(f'triviaQuestionType argument is malformed: \"{triviaQuestionType}\"')

        match triviaQuestionType:
            case TriviaQuestionType.MULTIPLE_CHOICE: return 'multiple-choice'
            case TriviaQuestionType.QUESTION_ANSWER: return 'question-answer'
            case TriviaQuestionType.TRUE_FALSE: return 'true-false'
            case _: raise ValueError(f'Encountered unknown TriviaQuestionType: \"{triviaQuestionType}\"')
