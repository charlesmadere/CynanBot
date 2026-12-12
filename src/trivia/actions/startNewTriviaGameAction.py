from typing import Final

from .absTriviaAction import AbsTriviaAction
from .triviaActionType import TriviaActionType
from ..triviaFetchOptions import TriviaFetchOptions
from ...misc import utils as utils


class StartNewTriviaGameAction(AbsTriviaAction):

    def __init__(
        self,
        isShinyTriviaEnabled: bool,
        pointsForWinning: int,
        secondsToLive: int,
        shinyMultiplier: int,
        actionId: str,
        twitchChannel: str,
        twitchChannelId: str,
        userId: str,
        userLogin: str,
        userName: str,
        triviaFetchOptions: TriviaFetchOptions,
    ):
        super().__init__(
            actionId = actionId,
        )

        if not utils.isValidBool(isShinyTriviaEnabled):
            raise TypeError(f'isShinyTriviaEnabled argument is malformed: \"{isShinyTriviaEnabled}\"')
        elif not utils.isValidInt(pointsForWinning):
            raise TypeError(f'pointsForWinning argument is malformed: \"{pointsForWinning}\"')
        elif pointsForWinning < 1 or pointsForWinning > utils.getIntMaxSafeSize():
            raise ValueError(f'pointsForWinning argument is out of bounds: {pointsForWinning}')
        elif not utils.isValidInt(secondsToLive):
            raise TypeError(f'secondsToLive argument is malformed: \"{secondsToLive}\"')
        elif secondsToLive < 1 or secondsToLive > utils.getIntMaxSafeSize():
            raise ValueError(f'secondsToLive argument is out of bounds: {secondsToLive}')
        elif not utils.isValidInt(shinyMultiplier):
            raise TypeError(f'shinyMultiplier argument is malformed: \"{shinyMultiplier}\"')
        elif shinyMultiplier < 1 or shinyMultiplier > utils.getIntMaxSafeSize():
            raise ValueError(f'shinyMultiplier argument is out of bounds: {shinyMultiplier}')
        elif not utils.isValidStr(twitchChannel):
            raise TypeError(f'twitchChannel argument is malformed: \"{twitchChannel}\"')
        elif not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')
        elif not utils.isValidStr(userId):
            raise TypeError(f'userId argument is malformed: \"{userId}\"')
        elif not utils.isValidStr(userLogin):
            raise TypeError(f'userLogin argument is malformed: \"{userLogin}\"')
        elif not utils.isValidStr(userName):
            raise TypeError(f'userName argument is malformed: \"{userName}\"')
        elif not isinstance(triviaFetchOptions, TriviaFetchOptions):
            raise TypeError(f'triviaFetchOptions argument is malformed: \"{triviaFetchOptions}\"')

        self.__isShinyTriviaEnabled: Final[bool] = isShinyTriviaEnabled
        self.__pointsForWinning: Final[int] = pointsForWinning
        self.__shinyMultiplier: Final[int] = shinyMultiplier
        self.__secondsToLive: Final[int] = secondsToLive
        self.__twitchChannel: Final[str] = twitchChannel
        self.__twitchChannelId: Final[str] = twitchChannelId
        self.__userId: Final[str] = userId
        self.__userLogin: Final[str] = userLogin
        self.__userName: Final[str] = userName
        self.__triviaFetchOptions: Final[TriviaFetchOptions] = triviaFetchOptions

    def getTwitchChannel(self) -> str:
        return self.__twitchChannel

    def getTwitchChannelId(self) -> str:
        return self.__twitchChannelId

    def getUserId(self) -> str:
        return self.__userId

    def getUserName(self) -> str:
        return self.__userName

    def isShinyTriviaEnabled(self) -> bool:
        return self.__isShinyTriviaEnabled

    @property
    def pointsForWinning(self) -> int:
        return self.__pointsForWinning

    @property
    def secondsToLive(self) -> int:
        return self.__secondsToLive

    @property
    def shinyMultiplier(self) -> int:
        return self.__shinyMultiplier

    @property
    def triviaActionType(self) -> TriviaActionType:
        return TriviaActionType.START_NEW_GAME

    @property
    def triviaFetchOptions(self) -> TriviaFetchOptions:
        return self.__triviaFetchOptions

    @property
    def userLogin(self) -> str:
        return self.__userLogin
