from abc import ABC, abstractmethod

from .triviaScoreResult import TriviaScoreResult


class TriviaScoreRepositoryInterface(ABC):

    @abstractmethod
    async def fetchTriviaScore(
        self,
        twitchChannelId: str,
        userId: str,
    ) -> TriviaScoreResult:
        pass

    @abstractmethod
    async def incrementSuperTriviaWins(
        self,
        twitchChannelId: str,
        userId: str,
    ) -> TriviaScoreResult:
        pass

    @abstractmethod
    async def incrementTriviaLosses(
        self,
        twitchChannelId: str,
        userId: str,
    ) -> TriviaScoreResult:
        pass

    @abstractmethod
    async def incrementTriviaWins(
        self,
        twitchChannelId: str,
        userId: str,
    ) -> TriviaScoreResult:
        pass
