import queue
from collections import defaultdict
from typing import Final

from frozenlist import FrozenList

from .queuedTriviaGameStoreInterface import QueuedTriviaGameStoreInterface
from ..actions.startNewSuperTriviaGameAction import StartNewSuperTriviaGameAction
from ..addQueuedGamesResult import AddQueuedGamesResult
from ..clearQueuedGamesResult import ClearQueuedGamesResult
from ..settings.triviaSettingsInterface import TriviaSettingsInterface
from ..triviaIdGeneratorInterface import TriviaIdGeneratorInterface
from ...location.timeZoneRepositoryInterface import TimeZoneRepositoryInterface
from ...misc import utils as utils
from ...misc.randomUtilsInterface import RandomUtilsInterface
from ...timber.timberInterface import TimberInterface


class QueuedTriviaGameStore(QueuedTriviaGameStoreInterface):

    def __init__(
        self,
        randomUtils: RandomUtilsInterface,
        timber: TimberInterface,
        timeZoneRepository: TimeZoneRepositoryInterface,
        triviaIdGenerator: TriviaIdGeneratorInterface,
        triviaSettings: TriviaSettingsInterface,
    ):
        if not isinstance(randomUtils, RandomUtilsInterface):
            raise TypeError(f'randomUtils argument is malformed: \"{randomUtils}\"')
        elif not isinstance(timber, TimberInterface):
            raise TypeError(f'timber argument is malformed: \"{timber}\"')
        elif not isinstance(timeZoneRepository, TimeZoneRepositoryInterface):
            raise TypeError(f'timeZoneRepository argument is malformed: \"{timeZoneRepository}\"')
        elif not isinstance(triviaIdGenerator, TriviaIdGeneratorInterface):
            raise TypeError(f'triviaIdGenerator argument is malformed: \"{triviaIdGenerator}\"')
        elif not isinstance(triviaSettings, TriviaSettingsInterface):
            raise TypeError(f'triviaSettings argument is malformed: \"{triviaSettings}\"')

        self.__randomUtils: Final[RandomUtilsInterface] = randomUtils
        self.__timber: Final[TimberInterface] = timber
        self.__timeZoneRepository: Final[TimeZoneRepositoryInterface] = timeZoneRepository
        self.__triviaIdGenerator: Final[TriviaIdGeneratorInterface] = triviaIdGenerator
        self.__triviaSettings: Final[TriviaSettingsInterface] = triviaSettings

        self.__queuedSuperGames: Final[dict[str, list[StartNewSuperTriviaGameAction]]] = defaultdict(lambda: list())

    async def addSuperGames(
        self,
        isSuperTriviaGameCurrentlyInProgress: bool,
        action: StartNewSuperTriviaGameAction,
    ) -> AddQueuedGamesResult:
        if not utils.isValidBool(isSuperTriviaGameCurrentlyInProgress):
            raise TypeError(f'isSuperTriviaGameCurrentlyInProgress argument is malformed: \"{isSuperTriviaGameCurrentlyInProgress}\"')
        elif not isinstance(action, StartNewSuperTriviaGameAction):
            raise TypeError(f'action argument is malformed: \"{action}\"')

        queuedSuperGames = self.__queuedSuperGames[action.getTwitchChannelId()]
        oldQueueSize = len(queuedSuperGames)

        if action.isQueueActionConsumed:
            return AddQueuedGamesResult(
                amountAdded = 0,
                newQueueSize = oldQueueSize,
                oldQueueSize = oldQueueSize,
            )

        action.consumeQueueAction()
        maxSuperTriviaGameQueueSize = await self.__triviaSettings.getMaxSuperTriviaGameQueueSize()

        if maxSuperTriviaGameQueueSize < 1:
            return AddQueuedGamesResult(
                amountAdded = 0,
                newQueueSize = oldQueueSize,
                oldQueueSize = oldQueueSize,
            )

        numberOfGames = action.numberOfGames

        if not isSuperTriviaGameCurrentlyInProgress:
            numberOfGames = numberOfGames - 1

            if numberOfGames < 1:
                return AddQueuedGamesResult(
                    amountAdded = 0,
                    newQueueSize = oldQueueSize,
                    oldQueueSize = oldQueueSize,
                )

        creationTime = self.__timeZoneRepository.getNow()
        amountAdded = 0

        for _ in range(numberOfGames):
            if len(queuedSuperGames) < maxSuperTriviaGameQueueSize:
                queuedSuperGames.append(StartNewSuperTriviaGameAction(
                    isQueueActionConsumed = True,
                    isShinyTriviaEnabled = action.isShinyTriviaEnabled,
                    isToxicTriviaEnabled = action.isToxicTriviaEnabled,
                    creationTime = creationTime,
                    numberOfGames = 1,
                    perUserAttempts = action.perUserAttempts,
                    pointsForWinning = action.pointsForWinning,
                    regularTriviaPointsForWinning = action.regularTriviaPointsForWinning,
                    secondsToLive = action.secondsToLive,
                    shinyMultiplier = action.shinyMultiplier,
                    toxicMultiplier = action.toxicMultiplier,
                    toxicTriviaPunishmentMultiplier = action.toxicTriviaPunishmentMultiplier,
                    actionId = await self.__triviaIdGenerator.generateActionId(),
                    twitchChannel = action.getTwitchChannel(),
                    twitchChannelId = action.getTwitchChannelId(),
                    triviaFetchOptions = action.triviaFetchOptions,
                ))

                amountAdded += 1
            else:
                break

        def shouldShuffle() -> bool:
            for item in queuedSuperGames:
                if item.triviaFetchOptions.requiredTriviaSource is not None:
                    return True

            return False

        if shouldShuffle() and oldQueueSize >= 1:
            self.__randomUtils.shuffle(queuedSuperGames)

        return AddQueuedGamesResult(
            amountAdded = amountAdded,
            newQueueSize = len(queuedSuperGames),
            oldQueueSize = oldQueueSize,
        )

    async def clearQueuedSuperGames(
        self,
        twitchChannelId: str,
    ) -> ClearQueuedGamesResult:
        if not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')

        queuedSuperGames = self.__queuedSuperGames[twitchChannelId]
        oldQueueSize = len(queuedSuperGames)
        queuedSuperGames.clear()
        amountRemoved = oldQueueSize

        return ClearQueuedGamesResult(
            amountRemoved = amountRemoved,
            oldQueueSize = oldQueueSize,
        )

    async def getQueuedSuperGamesSize(
        self,
        twitchChannelId: str,
    ) -> int:
        if not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')

        if twitchChannelId in self.__queuedSuperGames:
            return len(self.__queuedSuperGames[twitchChannelId])
        else:
            return 0

    async def popQueuedSuperGames(
        self,
        activeChannelIds: set[str],
    ) -> FrozenList[StartNewSuperTriviaGameAction]:
        superGames: FrozenList[StartNewSuperTriviaGameAction] = FrozenList()

        for twitchChannelId, queuedSuperGames in self.__queuedSuperGames.items():
            if twitchChannelId in activeChannelIds:
                continue
            elif len(queuedSuperGames) == 0:
                continue

            try:
                superGames.append(queuedSuperGames.pop(0))
            except queue.Empty as e:
                self.__timber.log('QueuedTriviaGameStore', f'Unable to get queued super game for \"{twitchChannelId}\" (queue size: {len(queuedSuperGames)}): {e}', e)

        superGames.freeze()
        return superGames
