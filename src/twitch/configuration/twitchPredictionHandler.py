import locale
from typing import Final

from ..absTwitchPredictionHandler import AbsTwitchPredictionHandler
from ..activeChatters.activeChattersRepositoryInterface import ActiveChattersRepositoryInterface
from ..api.models.twitchWebsocketDataBundle import TwitchWebsocketDataBundle
from ..api.models.twitchWebsocketSubscriptionType import TwitchWebsocketSubscriptionType
from ..chatMessenger.twitchChatMessengerInterface import TwitchChatMessengerInterface
from ..localModels.mapper.twitchLocalModelsMapperInterface import TwitchLocalModelsMapperInterface
from ..localModels.twitchPredictionStatus import TwitchPredictionStatus
from ..twitchPredictionWebsocketUtilsInterface import TwitchPredictionWebsocketUtilsInterface
from ...misc import utils as utils
from ...soundPlayerManager.soundAlert import SoundAlert
from ...streamAlertsManager.streamAlert import StreamAlert
from ...streamAlertsManager.streamAlertsManagerInterface import StreamAlertsManagerInterface
from ...timber.timberInterface import TimberInterface
from ...tts.models.ttsEvent import TtsEvent
from ...tts.models.ttsProviderOverridableStatus import TtsProviderOverridableStatus
from ...users.userInterface import UserInterface
from ...websocketConnection.websocketConnectionServerInterface import WebsocketConnectionServerInterface
from ...websocketConnection.websocketEventType import WebsocketEventType


class TwitchPredictionHandler(AbsTwitchPredictionHandler):

    def __init__(
        self,
        activeChattersRepository: ActiveChattersRepositoryInterface,
        streamAlertsManager: StreamAlertsManagerInterface,
        timber: TimberInterface,
        twitchChatMessenger: TwitchChatMessengerInterface,
        twitchLocalModelsMapper: TwitchLocalModelsMapperInterface,
        twitchPredictionWebsocketUtils: TwitchPredictionWebsocketUtilsInterface | None,
        websocketConnectionServer: WebsocketConnectionServerInterface,
        maxTopPredictors: int = 5,
    ):
        if not isinstance(activeChattersRepository, ActiveChattersRepositoryInterface):
            raise TypeError(f'activeChattersRepository argument is malformed: \"{activeChattersRepository}\"')
        elif not isinstance(streamAlertsManager, StreamAlertsManagerInterface):
            raise TypeError(f'streamAlertsManager argument is malformed: \"{streamAlertsManager}\"')
        elif not isinstance(timber, TimberInterface):
            raise TypeError(f'timber argument is malformed: \"{timber}\"')
        elif not isinstance(twitchChatMessenger, TwitchChatMessengerInterface):
            raise TypeError(f'twitchChatMessenger argument is malformed: \"{twitchChatMessenger}\"')
        elif not isinstance(twitchLocalModelsMapper, TwitchLocalModelsMapperInterface):
            raise TypeError(f'twitchLocalModelsMapper argument is malformed: \"{twitchLocalModelsMapper}\"')
        elif twitchPredictionWebsocketUtils is not None and not isinstance(twitchPredictionWebsocketUtils, TwitchPredictionWebsocketUtilsInterface):
            raise TypeError(f'twitchPredictionWebsocketUtils argument is malformed: \"{twitchPredictionWebsocketUtils}\"')
        elif not isinstance(websocketConnectionServer, WebsocketConnectionServerInterface):
            raise TypeError(f'websocketConnectionServer argument is malformed: \"{websocketConnectionServer}\"')
        elif not utils.isValidInt(maxTopPredictors):
            raise TypeError(f'maxTopPredictors argument is malformed: \"{maxTopPredictors}\"')
        elif maxTopPredictors < 1 or maxTopPredictors > utils.getIntMaxSafeSize():
            raise ValueError(f'maxTopPredictors argument is out of bounds: {maxTopPredictors}')

        self.__activeChattersRepository: Final[ActiveChattersRepositoryInterface] = activeChattersRepository
        self.__streamAlertsManager: Final[StreamAlertsManagerInterface] = streamAlertsManager
        self.__timber: Final[TimberInterface] = timber
        self.__twitchChatMessenger: Final[TwitchChatMessengerInterface] = twitchChatMessenger
        self.__twitchLocalModelsMapper: Final[TwitchLocalModelsMapperInterface] = twitchLocalModelsMapper
        self.__twitchPredictionWebsocketUtils: Final[TwitchPredictionWebsocketUtilsInterface | None] = twitchPredictionWebsocketUtils
        self.__websocketConnectionServer: Final[WebsocketConnectionServerInterface] = websocketConnectionServer
        self.__maxTopPredictors: Final[int] = maxTopPredictors

    async def __notifyChatOfPredictionResults(self, predictionData: AbsTwitchPredictionHandler.PredictionData):
        outcomes = predictionData.outcomes
        winningOutcomeId = predictionData.winningOutcomeId
        user = predictionData.user

        if not user.isNotifyOfPredictionResultsEnabled:
            return
        elif not utils.isValidStr(winningOutcomeId):
            return
        elif predictionData.predictionStatus is not TwitchPredictionStatus.RESOLVED:
            return
        elif predictionData.subscriptionType is not TwitchWebsocketSubscriptionType.CHANNEL_PREDICTION_END:
            return

        winningOutcome = [ outcome for outcome in outcomes if outcome.outcomeId == winningOutcomeId ][0]
        topPredictorsStrings: list[str] = list()

        for topPredictor in winningOutcome.topPredictors:
            channelPointsWon = topPredictor.channelPointsWon

            if channelPointsWon is None or channelPointsWon < 1:
                continue

            channelPointsWonStr = locale.format_string("%d", channelPointsWon, grouping = True)
            topPredictorsStrings.append(f'@{topPredictor.userName} ({channelPointsWonStr})')

        if len(topPredictorsStrings) > self.__maxTopPredictors:
            topPredictorsStrings = topPredictorsStrings[:self.__maxTopPredictors]

        predictorPluralization = ''

        if len(topPredictorsStrings) >= 1:
            if len(topPredictorsStrings) == 1:
                predictorPluralization = 'Top predictor:'
            else:
                predictorPluralization = 'Top predictors:'

        messagePrefix = f'🗳️ \"{winningOutcome.title}\" is the winning outcome!'
        topPredictorsString = ', '.join(topPredictorsStrings)

        self.__twitchChatMessenger.send(
            text = f'{messagePrefix} {predictorPluralization} {topPredictorsString}',
            twitchChannelId = predictionData.twitchChannelId,
        )

    async def __notifyChatOfPredictionStart(self, predictionData: AbsTwitchPredictionHandler.PredictionData):
        user = predictionData.user

        if not user.isNotifyOfPredictionStartEnabled:
            return
        elif predictionData.subscriptionType is not TwitchWebsocketSubscriptionType.CHANNEL_PREDICTION_BEGIN:
            return

        # intentionally empty for now
        pass

    async def __notifyWebsocketOfPredictionEvent(self, predictionData: AbsTwitchPredictionHandler.PredictionData):
        if self.__twitchPredictionWebsocketUtils is None:
            return
        elif not predictionData.user.isChannelPredictionChartEnabled:
            return

        eventData = await self.__twitchPredictionWebsocketUtils.websocketEventToEventDataDictionary(
            outcomes = predictionData.outcomes,
            eventId = predictionData.eventId,
            title = predictionData.title,
            subscriptionType = predictionData.subscriptionType,
        )

        if eventData is None or len(eventData) == 0:
            return

        self.__websocketConnectionServer.submitEvent(
            twitchChannel = predictionData.user.handle,
            twitchChannelId = predictionData.twitchChannelId,
            eventType = WebsocketEventType.CHANNEL_PREDICTION,
            eventData = eventData,
        )

    async def onNewPrediction(self, predictionData: AbsTwitchPredictionHandler.PredictionData):
        if not isinstance(predictionData, AbsTwitchPredictionHandler.PredictionData):
            raise TypeError(f'predictionData argument is malformed: \"{predictionData}\"')

        await self.__processActiveChatters(predictionData)
        await self.__notifyWebsocketOfPredictionEvent(predictionData)

        if predictionData.user.isTtsEnabled:
            await self.__processTtsEvent(predictionData)

        if predictionData.user.isNotifyOfPredictionStartEnabled:
            await self.__notifyChatOfPredictionStart(predictionData)

        if predictionData.user.isNotifyOfPredictionResultsEnabled:
            await self.__notifyChatOfPredictionResults(predictionData)

    async def onNewPredictionDataBundle(
        self,
        twitchChannelId: str,
        user: UserInterface,
        dataBundle: TwitchWebsocketDataBundle,
    ):
        if not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')
        elif not isinstance(user, UserInterface):
            raise TypeError(f'user argument is malformed: \"{user}\"')
        elif not isinstance(dataBundle, TwitchWebsocketDataBundle):
            raise TypeError(f'dataBundle argument is malformed: \"{dataBundle}\"')

        event = dataBundle.requirePayload().event

        if event is None:
            self.__timber.log('TwitchPredictionHandler', f'Received a data bundle that is missing event data ({user=}) ({dataBundle=})')
            return

        outcomes = await self.__twitchLocalModelsMapper.mapOutcomes(event.outcomes)
        eventId = event.eventId
        title = event.title
        predictionStatus = await self.__twitchLocalModelsMapper.mapPredictionStatus(event.predictionStatus)
        subscriptionType = dataBundle.metadata.subscriptionType

        if len(outcomes) == 0 or not utils.isValidStr(eventId) or not utils.isValidStr(title) or subscriptionType is None:
            self.__timber.log('TwitchPredictionHandler', f'Received a data bundle that is missing crucial data: ({user=}) ({dataBundle=}) ({outcomes=}) ({eventId=}) ({title=}) ({subscriptionType=})')
            return

        predictionData = AbsTwitchPredictionHandler.PredictionData(
            outcomes = outcomes,
            eventId = eventId,
            title = title,
            twitchChannelId = twitchChannelId,
            winningOutcomeId = event.winningOutcomeId,
            predictionStatus = predictionStatus,
            subscriptionType = subscriptionType,
            user = user,
        )

        await self.onNewPrediction(
            predictionData = predictionData,
        )

    async def __processActiveChatters(self, predictionData: AbsTwitchPredictionHandler.PredictionData):
        if predictionData.subscriptionType is not TwitchWebsocketSubscriptionType.CHANNEL_PREDICTION_LOCK:
            return

        for outcome in predictionData.outcomes:
            for topPredictor in outcome.topPredictors:
                await self.__activeChattersRepository.add(
                    chatterUserId = topPredictor.userId,
                    chatterUserLogin = topPredictor.userLogin,
                    chatterUserName = topPredictor.userName,
                    twitchChannelId = predictionData.twitchChannelId,
                )

    async def __processTtsEvent(self, predictionData: AbsTwitchPredictionHandler.PredictionData):
        user = predictionData.user

        if not user.isTtsEnabled:
            return
        elif not user.isNotifyOfPredictionStartEnabled:
            return
        elif predictionData.subscriptionType is not TwitchWebsocketSubscriptionType.CHANNEL_PREDICTION_BEGIN:
            return

        self.__streamAlertsManager.submitAlert(StreamAlert(
            soundAlert = SoundAlert.PREDICTION,
            twitchChannel = user.handle,
            twitchChannelId = predictionData.twitchChannelId,
            ttsEvent = TtsEvent(
                message = f'A new prediction has begun! \"{predictionData.title}\"',
                twitchChannel = user.handle,
                twitchChannelId = predictionData.twitchChannelId,
                userId = predictionData.twitchChannelId,
                userLogin = user.handle,
                userName = user.handle,
                donation = None,
                provider = user.defaultTtsProvider,
                providerOverridableStatus = TtsProviderOverridableStatus.THIS_EVENT_DISABLED,
                raidInfo = None,
            ),
        ))
