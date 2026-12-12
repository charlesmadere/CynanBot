from typing import Any, Final

from .absTriviaAction import AbsTriviaAction
from .triviaActionType import TriviaActionType
from ...misc import utils as utils


class CheckSuperAnswerTriviaAction(AbsTriviaAction):

    def __init__(
        self,
        actionId: str,
        answer: str | None,
        twitchChannel: str,
        twitchChannelId: str,
        twitchChatMessageId: str | None,
        userId: str,
        userLogin: str,
        userName: str,
    ):
        super().__init__(
            actionId = actionId,
        )

        if answer is not None and not isinstance(answer, str):
            raise TypeError(f'answer argument is malformed: \"{answer}\"')
        elif not utils.isValidStr(twitchChannel):
            raise TypeError(f'twitchChannel argument is malformed: \"{twitchChannel}\"')
        elif not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')
        elif twitchChatMessageId is not None and not utils.isValidStr(twitchChatMessageId):
            raise TypeError(f'twitchChatMessageId argument is malformed: \"{twitchChatMessageId}\"')
        elif not utils.isValidStr(userId):
            raise TypeError(f'userId argument is malformed: \"{userId}\"')
        elif not utils.isValidStr(userLogin):
            raise TypeError(f'userLogin argument is malformed: \"{userLogin}\"')
        elif not utils.isValidStr(userName):
            raise TypeError(f'userName argument is malformed: \"{userName}\"')

        self.__answer: Final[str | None] = answer
        self.__twitchChannel: Final[str] = twitchChannel
        self.__twitchChannelId: Final[str] = twitchChannelId
        self.__twitchChatMessageId: Final[str | None] = twitchChatMessageId
        self.__userId: Final[str] = userId
        self.__userLogin: Final[str] = userLogin
        self.__userName: Final[str] = userName

    @property
    def answer(self) -> str | None:
        return self.__answer

    def requireAnswer(self) -> str:
        answer = self.__answer

        if not utils.isValidStr(answer):
            raise ValueError(f'no answer value is available: \"{answer}\"')

        return answer

    def toDictionary(self) -> dict[str, Any]:
        return {
            'actionId': self.actionId,
            'answer': self.__answer,
            'triviaActionType': self.triviaActionType,
            'twitchChannel': self.__twitchChannel,
            'twitchChannelId': self.__twitchChannelId,
            'twitchChatMessageId': self.__twitchChatMessageId,
            'userId': self.__userId,
            'userLogin': self.__userLogin,
            'userName': self.__userName,
        }

    @property
    def triviaActionType(self) -> TriviaActionType:
        return TriviaActionType.CHECK_SUPER_ANSWER

    @property
    def twitchChannel(self) -> str:
        return self.__twitchChannel

    @property
    def twitchChannelId(self) -> str:
        return self.__twitchChannelId

    @property
    def twitchChatMessageId(self) -> str | None:
        return self.__twitchChatMessageId

    @property
    def userId(self) -> str:
        return self.__userId

    @property
    def userLogin(self) -> str:
        return self.__userLogin

    @property
    def userName(self) -> str:
        return self.__userName
