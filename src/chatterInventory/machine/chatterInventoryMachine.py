import asyncio
import queue
import traceback
from dataclasses import dataclass
from queue import SimpleQueue
from typing import Final

from frozenlist import FrozenList

from .chatterInventoryMachineInterface import ChatterInventoryMachineInterface
from ..exceptions import CassetteTapeFeatureIsDisabledException, CassetteTapeMessageHasNoTargetException, \
    CassetteTapeTargetIsNotFollowingException, CrowdMicrophoneAlreadyStartedException, \
    UnknownChatterItemTypeException, VoicemailMessageIsEmptyException, \
    VoicemailTargetIsOriginatingUserException, VoicemailTargetIsStreamerException
from ..helpers.crowdMicrophoneHelperInterface import CrowdMicrophoneHelperInterface
from ..idGenerator.chatterInventoryIdGeneratorInterface import ChatterInventoryIdGeneratorInterface
from ..listeners.chatterItemEventListener import ChatterItemEventListener
from ..models.absChatterItemAction import AbsChatterItemAction
from ..models.chatterInventoryData import ChatterInventoryData
from ..models.chatterItemType import ChatterItemType
from ..models.events.absChatterItemEvent import AbsChatterItemEvent
from ..models.events.animalPetChatterItemEvent import AnimalPetChatterItemEvent
from ..models.events.cassetteTapeMessageHasNoTargetChatterItemEvent import \
    CassetteTapeMessageHasNoTargetChatterItemEvent
from ..models.events.cassetteTapeTargetIsNotFollowingChatterItemEvent import \
    CassetteTapeTargetIsNotFollowingChatterItemEvent
from ..models.events.crowdMicAlreadyStartedItemEvent import CrowdMicAlreadyStartedItemEvent
from ..models.events.crowdMicEndedItemEvent import CrowdMicEndedItemEvent
from ..models.events.crowdMicStartedItemEvent import CrowdMicStartedItemEvent
from ..models.events.disabledFeatureChatterItemEvent import DisabledFeatureChatterItemEvent
from ..models.events.disabledItemTypeChatterItemEvent import DisabledItemTypeChatterItemEvent
from ..models.events.gashaponNotRewardedItemDisabledChatterItemEvent import \
    GashaponNotRewardedItemDisabledChatterItemEvent
from ..models.events.gashaponNotRewardedNotFollowingChatterItemEvent import \
    GashaponNotRewardedNotFollowingChatterItemEvent
from ..models.events.gashaponNotRewardedNotReadyChatterItemEvent import \
    GashaponNotRewardedNotReadyChatterItemEvent
from ..models.events.gashaponNotRewardedNotSubscribedChatterItemEvent import \
    GashaponNotRewardedNotSubscribedChatterItemEvent
from ..models.events.gashaponResultsChatterItemEvent import GashaponResultsChatterItemEvent
from ..models.events.gashaponRewardedChatterItemEvent import GashaponRewardedChatterItemEvent
from ..models.events.giveChatterItemEvent import GiveChatterItemEvent
from ..models.events.noGashaponResultsChatterItemEvent import NoGashaponResultsChatterItemEvent
from ..models.events.notEnoughInventoryChatterItemEvent import NotEnoughInventoryChatterItemEvent
from ..models.events.tm36DudChatterItemEvent import Tm36DudChatterItemEvent
from ..models.events.tradeChatterItemEvent import TradeChatterItemEvent
from ..models.events.tradeChatterItemTypeDisabledItemEvent import TradeChatterItemTypeDisabledItemEvent
from ..models.events.tradeChatterNotEnoughInventoryItemEvent import TradeChatterNotEnoughInventoryItemEvent
from ..models.events.useAirStrikeChatterItemEvent import UseAirStrikeChatterItemEvent
from ..models.events.useBananaChatterItemEvent import UseBananaChatterItemEvent
from ..models.events.useCassetteTapeChatterItemEvent import UseCassetteTapeChatterItemEvent
from ..models.events.useGrenadeChatterItemEvent import UseGrenadeChatterItemEvent
from ..models.events.useTm36ChatterItemEvent import UseTm36ChatterItemEvent
from ..models.events.useVoreChatterItemEvent import UseVoreChatterItemEvent
from ..models.events.voicemailMessageIsEmptyChatterItemEvent import VoicemailMessageIsEmptyChatterItemEvent
from ..models.events.voicemailTargetIsOriginatingUserChatterItemEvent import \
    VoicemailTargetIsOriginatingUserChatterItemEvent
from ..models.events.voicemailTargetIsStreamerChatterItemEvent import VoicemailTargetIsStreamerChatterItemEvent
from ..models.events.watchStreakRewardedChatterItemEvent import WatchStreakRewardedChatterItemEvent
from ..models.giveChatterItemAction import GiveChatterItemAction
from ..models.requestGashaponRewardAction import RequestGashaponRewardAction
from ..models.requestWatchStreakRewardAction import RequestWatchStreakRewardAction
from ..models.tradeChatterItemAction import TradeChatterItemAction
from ..models.useChatterItemAction import UseChatterItemAction
from ..repositories.chatterInventoryRepositoryInterface import ChatterInventoryRepositoryInterface
from ..settings.chatterInventorySettingsInterface import ChatterInventorySettingsInterface
from ..useCases.cassetteTapeItemUseCaseInterface import CassetteTapeItemUseCaseInterface
from ..useCases.gashaponItemUseCaseInterface import GashaponItemUseCaseInterface
from ..useCases.gashaponRewardUseCaseInterface import GashaponRewardUseCaseInterface
from ..useCases.refreshCrowdMicrophonesUseCaseInterface import RefreshCrowdMicrophonesUseCaseInterface
from ..useCases.requestWatchStreakRewardUseCaseInterface import RequestWatchStreakRewardUseCaseInterface
from ..useCases.tm36SpecialEffectUseCaseInterface import Tm36SpecialEffectUseCaseInterface
from ...emojiHelper.emojiHelperInterface import EmojiHelperInterface
from ...misc import utils as utils
from ...misc.backgroundTaskHelperInterface import BackgroundTaskHelperInterface
from ...timber.timberInterface import TimberInterface
from ...timeout.idGenerator.timeoutIdGeneratorInterface import TimeoutIdGeneratorInterface
from ...timeout.machine.timeoutActionMachineInterface import TimeoutActionMachineInterface
from ...timeout.models.absTimeoutDuration import AbsTimeoutDuration
from ...timeout.models.actions.airStrikeTimeoutAction import AirStrikeTimeoutAction
from ...timeout.models.actions.bananaTimeoutAction import BananaTimeoutAction
from ...timeout.models.actions.grenadeTimeoutAction import GrenadeTimeoutAction
from ...timeout.models.actions.tm36TimeoutAction import Tm36TimeoutAction
from ...timeout.models.actions.voreTimeoutAction import VoreTimeoutAction
from ...timeout.models.exactTimeoutDuration import ExactTimeoutDuration
from ...timeout.models.randomLinearTimeoutDuration import RandomLinearTimeoutDuration
from ...timeout.models.timeoutStreamStatusRequirement import TimeoutStreamStatusRequirement
from ...trollmoji.trollmojiHelperInterface import TrollmojiHelperInterface
from ...twitch.handleProvider.twitchHandleProviderInterface import TwitchHandleProviderInterface
from ...twitch.tokens.twitchTokensRepositoryInterface import TwitchTokensRepositoryInterface
from ...twitch.tokens.twitchTokensUtilsInterface import TwitchTokensUtilsInterface
from ...twitch.userIds.twitchUserIdsHelperInterface import TwitchUserIdsHelperInterface


class ChatterInventoryMachine(ChatterInventoryMachineInterface):

    @dataclass(frozen = True, slots = True)
    class TokensAndDetails:
        moderatorTwitchAccessToken: str
        moderatorUserId: str
        userTwitchAccessToken: str

    def __init__(
        self,
        backgroundTaskHelper: BackgroundTaskHelperInterface,
        cassetteTapeItemUseCase: CassetteTapeItemUseCaseInterface,
        chatterInventoryIdGenerator: ChatterInventoryIdGeneratorInterface,
        chatterInventoryRepository: ChatterInventoryRepositoryInterface,
        chatterInventorySettings: ChatterInventorySettingsInterface,
        chatterItemEventListener: ChatterItemEventListener,
        crowdMicrophoneHelper: CrowdMicrophoneHelperInterface,
        emojiHelper: EmojiHelperInterface,
        gashaponItemUseCase: GashaponItemUseCaseInterface,
        gashaponRewardUseCase: GashaponRewardUseCaseInterface,
        refreshCrowdMicrophonesUseCase: RefreshCrowdMicrophonesUseCaseInterface,
        requestWatchStreakRewardUseCase: RequestWatchStreakRewardUseCaseInterface,
        timber: TimberInterface,
        timeoutActionMachine: TimeoutActionMachineInterface,
        timeoutIdGenerator: TimeoutIdGeneratorInterface,
        tm36SpecialEffectUseCase: Tm36SpecialEffectUseCaseInterface,
        trollmojiHelper: TrollmojiHelperInterface,
        twitchHandleProvider: TwitchHandleProviderInterface,
        twitchTokensRepository: TwitchTokensRepositoryInterface,
        twitchTokensUtils: TwitchTokensUtilsInterface,
        twitchUserIdsHelper: TwitchUserIdsHelperInterface,
        sleepTimeSeconds: float = 0.5,
        queueTimeoutSeconds: int = 3,
    ):
        if not isinstance(backgroundTaskHelper, BackgroundTaskHelperInterface):
            raise TypeError(f'backgroundTaskHelper argument is malformed: \"{backgroundTaskHelper}\"')
        elif not isinstance(cassetteTapeItemUseCase, CassetteTapeItemUseCaseInterface):
            raise TypeError(f'cassetteTapeItemUseCase argument is malformed: \"{cassetteTapeItemUseCase}\"')
        elif not isinstance(chatterInventoryIdGenerator, ChatterInventoryIdGeneratorInterface):
            raise TypeError(f'chatterInventoryIdGenerator argument is malformed: \"{chatterInventoryIdGenerator}\"')
        elif not isinstance(chatterInventoryRepository, ChatterInventoryRepositoryInterface):
            raise TypeError(f'chatterInventoryRepository argument is malformed: \"{chatterInventoryRepository}\"')
        elif not isinstance(chatterInventorySettings, ChatterInventorySettingsInterface):
            raise TypeError(f'chatterInventorySettings argument is malformed: \"{chatterInventorySettings}\"')
        elif not isinstance(chatterItemEventListener, ChatterItemEventListener):
            raise TypeError(f'chatterItemEventListener argument is malformed: \"{chatterItemEventListener}\"')
        elif not isinstance(crowdMicrophoneHelper, CrowdMicrophoneHelperInterface):
            raise TypeError(f'crowdMicrophoneHelper argument is malformed: \"{crowdMicrophoneHelper}\"')
        elif not isinstance(emojiHelper, EmojiHelperInterface):
            raise TypeError(f'emojiHelper argument is malformed: \"{emojiHelper}\"')
        elif not isinstance(gashaponItemUseCase, GashaponItemUseCaseInterface):
            raise TypeError(f'gashaponItemUseCase argument is malformed: \"{gashaponItemUseCase}\"')
        elif not isinstance(gashaponRewardUseCase, GashaponRewardUseCaseInterface):
            raise TypeError(f'gashaponRewardUseCase argument is malformed: \"{gashaponRewardUseCase}\"')
        elif not isinstance(refreshCrowdMicrophonesUseCase, RefreshCrowdMicrophonesUseCaseInterface):
            raise TypeError(f'refreshCrowdMicrophonesUseCase argument is malformed: \"{refreshCrowdMicrophonesUseCase}\"')
        elif not isinstance(requestWatchStreakRewardUseCase, RequestWatchStreakRewardUseCaseInterface):
            raise TypeError(f'requestWatchStreakRewardUseCase argument is malformed: \"{requestWatchStreakRewardUseCase}\"')
        elif not isinstance(timber, TimberInterface):
            raise TypeError(f'timber argument is malformed: \"{timber}\"')
        elif not isinstance(timeoutActionMachine, TimeoutActionMachineInterface):
            raise TypeError(f'timeoutActionMachine argument is malformed: \"{timeoutActionMachine}\"')
        elif not isinstance(timeoutIdGenerator, TimeoutIdGeneratorInterface):
            raise TypeError(f'timeoutIdGenerator argument is malformed: \"{timeoutIdGenerator}\"')
        elif not isinstance(tm36SpecialEffectUseCase, Tm36SpecialEffectUseCaseInterface):
            raise TypeError(f'tm36SpecialEffectUseCase argument is malformed: \"{tm36SpecialEffectUseCase}\"')
        elif not isinstance(trollmojiHelper, TrollmojiHelperInterface):
            raise TypeError(f'trollmojiHelper argument is malformed: \"{trollmojiHelper}\"')
        elif not isinstance(twitchHandleProvider, TwitchHandleProviderInterface):
            raise TypeError(f'twitchHandleProvider argument is malformed: \"{twitchHandleProvider}\"')
        elif not isinstance(twitchTokensRepository, TwitchTokensRepositoryInterface):
            raise TypeError(f'twitchTokensRepository argument is malformed: \"{twitchTokensRepository}\"')
        elif not isinstance(twitchTokensUtils, TwitchTokensUtilsInterface):
            raise TypeError(f'twitchTokensUtils argument is malformed: \"{twitchTokensUtils}\"')
        elif not isinstance(twitchUserIdsHelper, TwitchUserIdsHelperInterface):
            raise TypeError(f'twitchUserIdsHelper argument is malformed: \"{twitchUserIdsHelper}\"')
        elif not utils.isValidNum(sleepTimeSeconds):
            raise TypeError(f'sleepTimeSeconds argument is malformed: \"{sleepTimeSeconds}\"')
        elif sleepTimeSeconds < 0.25 or sleepTimeSeconds > 3:
            raise ValueError(f'sleepTimeSeconds argument is out of bounds: {sleepTimeSeconds}')
        elif not utils.isValidInt(queueTimeoutSeconds):
            raise TypeError(f'queueTimeoutSeconds argument is malformed: \"{queueTimeoutSeconds}\"')
        elif queueTimeoutSeconds < 1 or queueTimeoutSeconds > 5:
            raise ValueError(f'queueTimeoutSeconds argument is out of bounds: {queueTimeoutSeconds}')

        self.__backgroundTaskHelper: Final[BackgroundTaskHelperInterface] = backgroundTaskHelper
        self.__cassetteTapeItemUseCase: Final[CassetteTapeItemUseCaseInterface] = cassetteTapeItemUseCase
        self.__chatterInventoryIdGenerator: Final[ChatterInventoryIdGeneratorInterface] = chatterInventoryIdGenerator
        self.__chatterInventoryRepository: Final[ChatterInventoryRepositoryInterface] = chatterInventoryRepository
        self.__chatterInventorySettings: Final[ChatterInventorySettingsInterface] = chatterInventorySettings
        self.__chatterItemEventListener: Final[ChatterItemEventListener] = chatterItemEventListener
        self.__crowdMicrophoneHelper: Final[CrowdMicrophoneHelperInterface] = crowdMicrophoneHelper
        self.__emojiHelper: Final[EmojiHelperInterface] = emojiHelper
        self.__gashaponItemUseCase: Final[GashaponItemUseCaseInterface] = gashaponItemUseCase
        self.__gashaponRewardUseCase: Final[GashaponRewardUseCaseInterface] = gashaponRewardUseCase
        self.__refreshCrowdMicrophonesUseCase: Final[RefreshCrowdMicrophonesUseCaseInterface] = refreshCrowdMicrophonesUseCase
        self.__requestWatchStreakRewardUseCase: Final[RequestWatchStreakRewardUseCaseInterface] = requestWatchStreakRewardUseCase
        self.__timber: Final[TimberInterface] = timber
        self.__timeoutActionMachine: Final[TimeoutActionMachineInterface] = timeoutActionMachine
        self.__timeoutIdGenerator: Final[TimeoutIdGeneratorInterface] = timeoutIdGenerator
        self.__tm36SpecialEffectUseCase: Final[Tm36SpecialEffectUseCaseInterface] = tm36SpecialEffectUseCase
        self.__trollmojiHelper: Final[TrollmojiHelperInterface] = trollmojiHelper
        self.__twitchHandleProvider: Final[TwitchHandleProviderInterface] = twitchHandleProvider
        self.__twitchTokensRepository: Final[TwitchTokensRepositoryInterface] = twitchTokensRepository
        self.__twitchTokensUtils: Final[TwitchTokensUtilsInterface] = twitchTokensUtils
        self.__twitchUserIdsHelper: Final[TwitchUserIdsHelperInterface] = twitchUserIdsHelper
        self.__sleepTimeSeconds: Final[float] = sleepTimeSeconds
        self.__queueTimeoutSeconds: Final[int] = queueTimeoutSeconds

        self.__isStarted: bool = False
        self.__actionQueue: Final[SimpleQueue[AbsChatterItemAction]] = SimpleQueue()
        self.__eventQueue: Final[SimpleQueue[AbsChatterItemEvent]] = SimpleQueue()

    async def __fetchTokensAndDetails(
        self,
        twitchChannelId: str,
    ) -> TokensAndDetails:
        userTwitchAccessToken = await self.__twitchTokensRepository.requireAccessTokenById(
            twitchChannelId = twitchChannelId,
        )

        selfUserId = await self.__twitchUserIdsHelper.requireIdByLoginOrName(
            userLoginOrName = await self.__twitchHandleProvider.getTwitchHandle(),
            twitchAccessToken = userTwitchAccessToken,
        )

        selfTwitchAccessToken = await self.__twitchTokensRepository.requireAccessTokenById(
            twitchChannelId = selfUserId,
        )

        return ChatterInventoryMachine.TokensAndDetails(
            moderatorTwitchAccessToken = selfTwitchAccessToken,
            moderatorUserId = selfUserId,
            userTwitchAccessToken = userTwitchAccessToken,
        )

    async def __handleAirStrikeItemAction(
        self,
        chatterInventory: ChatterInventoryData | None,
        action: UseChatterItemAction,
    ):
        itemDetails = await self.__chatterInventorySettings.getAirStrikeItemDetails()

        timeoutDuration: Final[AbsTimeoutDuration] = RandomLinearTimeoutDuration(
            maximumSeconds = itemDetails.maxDurationSeconds,
            minimumSeconds = itemDetails.minDurationSeconds,
        )

        tokensAndDetails = await self.__fetchTokensAndDetails(
            twitchChannelId = action.twitchChannelId,
        )

        self.__timeoutActionMachine.submitAction(AirStrikeTimeoutAction(
            timeoutDuration = timeoutDuration,
            ignoreInventory = action.ignoreInventory,
            bits = action.bits,
            maxTimeoutTargets = itemDetails.maxTargets,
            minTimeoutTargets = itemDetails.minTargets,
            actionId = await self.__timeoutIdGenerator.generateActionId(),
            instigatorUserId = action.chatterUserId,
            moderatorTwitchAccessToken = tokensAndDetails.moderatorTwitchAccessToken,
            moderatorUserId = tokensAndDetails.moderatorUserId,
            twitchChannelId = action.twitchChannelId,
            twitchChatMessageId = action.twitchChatMessageId,
            userTwitchAccessToken = tokensAndDetails.userTwitchAccessToken,
            streamStatusRequirement = TimeoutStreamStatusRequirement.ANY,
            user = action.user,
        ))

        await self.__submitEvent(UseAirStrikeChatterItemEvent(
            itemDetails = itemDetails,
            eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            originatingAction = action,
        ))

    async def __handleAnimalPetItemAction(
        self,
        chatterInventory: ChatterInventoryData | None,
        action: UseChatterItemAction,
    ):
        itemDetails = await self.__chatterInventorySettings.getAnimalPetItemDetails()

        updatedInventory: ChatterInventoryData | None = None

        if not action.ignoreInventory:
            updatedInventory = await self.__chatterInventoryRepository.update(
                itemType = ChatterItemType.ANIMAL_PET,
                changeAmount = -1,
                chatterUserId = action.chatterUserId,
                twitchChannelId = action.twitchChannelId,
            )

        await self.__submitEvent(AnimalPetChatterItemEvent(
            itemDetails = itemDetails,
            updatedInventory = updatedInventory,
            animalEmoji = await self.__emojiHelper.getRandomAnimalEmoji(),
            eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            originatingAction = action,
        ))

    async def __handleBananaItemAction(
        self,
        chatterInventory: ChatterInventoryData | None,
        action: UseChatterItemAction,
    ):
        itemDetails = await self.__chatterInventorySettings.getBananaItemDetails()

        timeoutDuration: Final[AbsTimeoutDuration] = ExactTimeoutDuration(
            seconds = itemDetails.durationSeconds,
        )

        tokensAndDetails = await self.__fetchTokensAndDetails(
            twitchChannelId = action.twitchChannelId,
        )

        self.__timeoutActionMachine.submitAction(BananaTimeoutAction(
            timeoutDuration = timeoutDuration,
            ignoreInventory = action.ignoreInventory,
            isRandomChanceEnabled = itemDetails.randomChanceEnabled,
            useDiceRoll = await self.__chatterInventorySettings.areDiceRollsEnabled(),
            bits = action.bits,
            actionId = await self.__timeoutIdGenerator.generateActionId(),
            chatMessage = action.chatMessage,
            instigatorUserId = action.chatterUserId,
            moderatorTwitchAccessToken = tokensAndDetails.moderatorTwitchAccessToken,
            moderatorUserId = tokensAndDetails.moderatorUserId,
            twitchChannelId = action.twitchChannelId,
            twitchChatMessageId = action.twitchChatMessageId,
            userTwitchAccessToken = tokensAndDetails.userTwitchAccessToken,
            streamStatusRequirement = TimeoutStreamStatusRequirement.ANY,
            user = action.user,
        ))

        await self.__submitEvent(UseBananaChatterItemEvent(
            itemDetails = itemDetails,
            eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            originatingAction = action,
        ))

    async def __handleCassetteTapeItemAction(
        self,
        chatterInventory: ChatterInventoryData | None,
        action: UseChatterItemAction,
    ):
        tokensAndDetails = await self.__fetchTokensAndDetails(
            twitchChannelId = action.twitchChannelId,
        )

        chatterUserData = await self.__twitchUserIdsHelper.requireById(
            userId = action.chatterUserId,
            twitchAccessToken = await self.__twitchTokensUtils.getAccessTokenByIdOrFallback(
                twitchChannelId = action.twitchChannelId,
            ),
        )

        try:
            result = await self.__cassetteTapeItemUseCase.invoke(
                twitchAccessToken = tokensAndDetails.userTwitchAccessToken,
                action = action,
            )
        except CassetteTapeFeatureIsDisabledException:
            await self.__submitEvent(DisabledFeatureChatterItemEvent(
                originatingAction = action,
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            ))
            return
        except CassetteTapeMessageHasNoTargetException:
            await self.__submitEvent(CassetteTapeMessageHasNoTargetChatterItemEvent(
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                chatterUserData = chatterUserData,
                originatingAction = action,
            ))
            return
        except CassetteTapeTargetIsNotFollowingException as e:
            await self.__submitEvent(CassetteTapeTargetIsNotFollowingChatterItemEvent(
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                chatterUserData = chatterUserData,
                targetUserData = e.targetUserData,
                originatingAction = action,
            ))
            return
        except VoicemailMessageIsEmptyException:
            await self.__submitEvent(VoicemailMessageIsEmptyChatterItemEvent(
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                chatterUserData = chatterUserData,
                originatingAction = action,
            ))
            return
        except VoicemailTargetIsOriginatingUserException:
            await self.__submitEvent(VoicemailTargetIsOriginatingUserChatterItemEvent(
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                chatterUserData = chatterUserData,
                originatingAction = action,
            ))
            return
        except VoicemailTargetIsStreamerException:
            await self.__submitEvent(VoicemailTargetIsStreamerChatterItemEvent(
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                chatterUserData = chatterUserData,
                originatingAction = action,
            ))
            return

        updatedInventory: ChatterInventoryData | None = None

        if not action.ignoreInventory:
            updatedInventory = await self.__chatterInventoryRepository.update(
                itemType = ChatterItemType.CASSETTE_TAPE,
                changeAmount = -1,
                chatterUserId = action.chatterUserId,
                twitchChannelId = action.twitchChannelId,
            )

        await self.__submitEvent(UseCassetteTapeChatterItemEvent(
            addVoicemailResult = result.addVoicemailResult,
            updatedInventory = updatedInventory,
            eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            targetUserData = result.targetUserData,
            originatingAction = action,
        ))

    async def __handleCrowdMicItemAction(
        self,
        chatterInventory: ChatterInventoryData | None,
        action: UseChatterItemAction,
    ):
        itemDetails = await self.__chatterInventorySettings.getCrowdMicItemDetails()
        updatedInventory: ChatterInventoryData | None = None

        try:
            microphone = await self.__crowdMicrophoneHelper.startMicrophone(
                durationSeconds = itemDetails.durationSeconds,
                originatingAction = action,
            )
        except CrowdMicrophoneAlreadyStartedException as e:
            self.__timber.log('ChatterInventoryMachine', f'Failed starting new crowd microphone as one is already in progress ({action=})', e, traceback.format_exc())

            if action.bits >= 1:
                updatedInventory = await self.__chatterInventoryRepository.update(
                    itemType = ChatterItemType.CROWD_MIC,
                    changeAmount = 1,
                    chatterUserId = action.chatterUserId,
                    twitchChannelId = action.twitchChannelId,
                )

            await self.__submitEvent(CrowdMicAlreadyStartedItemEvent(
                itemDetails = itemDetails,
                microphone = e.currentMicrophone,
                updatedInventory = updatedInventory,
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                originatingAction = action,
            ))
            return

        if not action.ignoreInventory:
            updatedInventory = await self.__chatterInventoryRepository.update(
                itemType = ChatterItemType.CROWD_MIC,
                changeAmount = -1,
                chatterUserId = action.chatterUserId,
                twitchChannelId = action.twitchChannelId,
            )

        await self.__submitEvent(CrowdMicStartedItemEvent(
            itemDetails = itemDetails,
            microphone = microphone,
            updatedInventory = updatedInventory,
            eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            singingEmoji = await self.__trollmojiHelper.getSingingEmoteOrBackup(),
            originatingAction = action,
        ))

    async def __handleGashaponItemAction(
        self,
        chatterInventory: ChatterInventoryData | None,
        action: UseChatterItemAction,
    ):
        if action.ignoreInventory or chatterInventory is None:
            # this item type just doesn't make any sense in the context of a disabled/ignored inventory
            await self.__submitEvent(DisabledItemTypeChatterItemEvent(
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                originatingAction = action,
            ))
            return

        tokensDetails = await self.__fetchTokensAndDetails(
            twitchChannelId = action.twitchChannelId,
        )

        result = await self.__gashaponItemUseCase.invoke(
            chatterInventory = chatterInventory,
            twitchAccessToken = tokensDetails.userTwitchAccessToken,
            action = action,
        )

        if isinstance(result, GashaponItemUseCaseInterface.GashaponItemDisabledResult):
            await self.__submitEvent(DisabledItemTypeChatterItemEvent(
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                originatingAction = action,
            ))

        elif isinstance(result, GashaponItemUseCaseInterface.ItemsReceivedResult):
            await self.__submitEvent(GashaponResultsChatterItemEvent(
                updatedInventory = result.updatedInventory,
                awardedItems = result.awardedItems,
                gashaponTier = result.gashaponTier,
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                hypeEmote = result.hypeEmote,
                originatingAction = action,
            ))

        elif isinstance(result, GashaponItemUseCaseInterface.NoItemsReceivedResult):
            await self.__submitEvent(NoGashaponResultsChatterItemEvent(
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                ripBozoEmote = result.ripBozoEmote,
                originatingAction = action,
            ))

        else:
            raise ValueError(f'Encountered unknown GashaponItemUseCaseInterface.AbsResult ({result=}) ({action=})')

    async def __handleGiveItemAction(
        self,
        action: GiveChatterItemAction,
    ):
        if not isinstance(action, GiveChatterItemAction):
            raise TypeError(f'action argument is malformed: \"{action}\"')

        updatedInventory = await self.__chatterInventoryRepository.update(
            itemType = action.itemType,
            changeAmount = action.changeAmount,
            chatterUserId = action.chatterUserId,
            twitchChannelId = action.twitchChannelId,
        )

        chatterUserData = await self.__twitchUserIdsHelper.requireById(
            userId = action.chatterUserId,
            twitchAccessToken = await self.__twitchTokensUtils.getAccessTokenByIdOrFallback(
                twitchChannelId = action.twitchChannelId,
            ),
        )

        emote: str

        if action.changeAmount > 0:
            emote = await self.__trollmojiHelper.getThumbsUpEmoteOrBackup()
        else:
            emote = await self.__trollmojiHelper.getThumbsDownEmoteOrBackup()

        await self.__submitEvent(GiveChatterItemEvent(
            updatedInventory = updatedInventory,
            changeAmount = action.changeAmount,
            emote = emote,
            eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            chatterUserData = chatterUserData,
            originatingAction = action,
        ))

    async def __handleGrenadeItemAction(
        self,
        chatterInventory: ChatterInventoryData | None,
        action: UseChatterItemAction,
    ):
        itemDetails = await self.__chatterInventorySettings.getGrenadeItemDetails()

        timeoutDuration: Final[AbsTimeoutDuration] = RandomLinearTimeoutDuration(
            maximumSeconds = itemDetails.maxDurationSeconds,
            minimumSeconds = itemDetails.minDurationSeconds,
        )

        tokensAndDetails = await self.__fetchTokensAndDetails(
            twitchChannelId = action.twitchChannelId,
        )

        self.__timeoutActionMachine.submitAction(GrenadeTimeoutAction(
            timeoutDuration = timeoutDuration,
            ignoreInventory = action.ignoreInventory,
            bits = action.bits,
            actionId = await self.__timeoutIdGenerator.generateActionId(),
            instigatorUserId = action.chatterUserId,
            moderatorTwitchAccessToken = tokensAndDetails.moderatorTwitchAccessToken,
            moderatorUserId = tokensAndDetails.moderatorUserId,
            twitchChannelId = action.twitchChannelId,
            twitchChatMessageId = action.twitchChatMessageId,
            userTwitchAccessToken = tokensAndDetails.userTwitchAccessToken,
            streamStatusRequirement = TimeoutStreamStatusRequirement.ANY,
            user = action.user,
        ))

        await self.__submitEvent(UseGrenadeChatterItemEvent(
            itemDetails = itemDetails,
            eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            originatingAction = action,
        ))

    async def __handleItemAction(self, action: AbsChatterItemAction):
        if not isinstance(action, AbsChatterItemAction):
            raise TypeError(f'action argument is malformed: \"{action}\"')

        if not await self.__chatterInventorySettings.isEnabled():
            await self.__submitEvent(DisabledFeatureChatterItemEvent(
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                originatingAction = action,
            ))

        elif isinstance(action, GiveChatterItemAction):
            await self.__handleGiveItemAction(
                action = action,
            )

        elif isinstance(action, RequestGashaponRewardAction):
            await self.__handleRequestGashaponRewardAction(
                action = action,
            )

        elif isinstance(action, RequestWatchStreakRewardAction):
            await self.__handleRequestWatchStreakRewardAction(
                action = action,
            )

        elif isinstance(action, TradeChatterItemAction):
            await self.__handleTradeItemAction(
                action = action,
            )

        elif isinstance(action, UseChatterItemAction):
            await self.__handleUseItemAction(
                action = action,
            )

        else:
            raise ValueError(f'Encountered unknown AbsChatterItemAction: \"{action}\"')

    async def __handleRequestGashaponRewardAction(
        self,
        action: RequestGashaponRewardAction,
    ):
        tokensAndDetails = await self.__fetchTokensAndDetails(
            twitchChannelId = action.twitchChannelId,
        )

        result = await self.__gashaponRewardUseCase.invoke(
            twitchAccessToken = tokensAndDetails.userTwitchAccessToken,
            action = action,
        )

        if isinstance(result, GashaponRewardUseCaseInterface.ItemNotEnabledResult):
            await self.__submitEvent(GashaponNotRewardedItemDisabledChatterItemEvent(
                originatingAction = action,
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            ))

        elif isinstance(result, GashaponRewardUseCaseInterface.NotFollowingResult):
            await self.__submitEvent(GashaponNotRewardedNotFollowingChatterItemEvent(
                originatingAction = action,
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            ))

        elif isinstance(result, GashaponRewardUseCaseInterface.NotReadyResult):
            await self.__submitEvent(GashaponNotRewardedNotReadyChatterItemEvent(
                nextGashaponAvailability = result.nextGashaponAvailability,
                originatingAction = action,
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            ))

        elif isinstance(result, GashaponRewardUseCaseInterface.NotSubscribedResult):
            await self.__submitEvent(GashaponNotRewardedNotSubscribedChatterItemEvent(
                originatingAction = action,
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            ))

        elif isinstance(result, GashaponRewardUseCaseInterface.RewardedResult):
            await self.__submitEvent(GashaponRewardedChatterItemEvent(
                chatterInventory = result.chatterInventory,
                originatingAction = action,
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                hypeEmote = result.hypeEmote,
            ))

        else:
            raise ValueError(f'Encountered unknown GashaponRewardUseCaseInterface.AbsResult ({result=}) ({action=})')

    async def __handleRequestWatchStreakRewardAction(
        self,
        action: RequestWatchStreakRewardAction,
    ):
        tokensAndDetails = await self.__fetchTokensAndDetails(
            twitchChannelId = action.twitchChannelId,
        )

        result = await self.__requestWatchStreakRewardUseCase.invoke(
            action = action,
            twitchAccessToken = tokensAndDetails.userTwitchAccessToken,
        )

        if isinstance(result, RequestWatchStreakRewardUseCaseInterface.NoRewardResult):
            # this result type is currently intentionally ignored
            pass

        elif isinstance(result, RequestWatchStreakRewardUseCaseInterface.NotEnabledResult):
            # this result type is currently intentionally ignored
            pass

        elif isinstance(result, RequestWatchStreakRewardUseCaseInterface.RewardedResult):
            await self.__submitEvent(WatchStreakRewardedChatterItemEvent(
                updatedInventory = result.updatedInventory,
                gashaponsRewarded = result.gashaponsRewarded,
                originatingAction = action,
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                hypeEmote = result.hypeEmote,
            ))

        else:
            raise ValueError(f'Encountered unknown RequestWatchStreakRewardUseCaseInterface.AbsResult ({result=}) ({action=})')

    async def __handleTm36ItemAction(
        self,
        chatterInventory: ChatterInventoryData | None,
        action: UseChatterItemAction,
    ):
        itemDetails = await self.__chatterInventorySettings.getTm36ItemDetails()

        timeoutDuration: Final[AbsTimeoutDuration] = RandomLinearTimeoutDuration(
            maximumSeconds = itemDetails.maxDurationSeconds,
            minimumSeconds = itemDetails.minDurationSeconds,
        )

        tokensAndDetails = await self.__fetchTokensAndDetails(
            twitchChannelId = action.twitchChannelId,
        )

        specialEffect = await self.__tm36SpecialEffectUseCase.invoke(
            twitchAccessToken = tokensAndDetails.userTwitchAccessToken,
            action = action,
        )

        if isinstance(specialEffect, Tm36SpecialEffectUseCaseInterface.DudSpecialEffect):
            await self.__submitEvent(Tm36DudChatterItemEvent(
                chatterInventory = specialEffect.updatedInventory,
                dudSpecialEffectChance = specialEffect.dudSpecialEffectChance,
                eventId = await self.__timeoutIdGenerator.generateEventId(),
                gottemEmote = specialEffect.gottemEmote,
                originatingAction = action,
            ))

        elif isinstance(specialEffect, Tm36SpecialEffectUseCaseInterface.NoSpecialEffect):
            self.__timeoutActionMachine.submitAction(Tm36TimeoutAction(
                timeoutDuration = timeoutDuration,
                ignoreInventory = action.ignoreInventory,
                actionId = await self.__timeoutIdGenerator.generateActionId(),
                moderatorTwitchAccessToken = tokensAndDetails.moderatorTwitchAccessToken,
                moderatorUserId = tokensAndDetails.moderatorUserId,
                targetUserId = action.chatterUserId,
                twitchChannelId = action.twitchChannelId,
                twitchChatMessageId = action.twitchChatMessageId,
                userTwitchAccessToken = tokensAndDetails.userTwitchAccessToken,
                streamStatusRequirement = TimeoutStreamStatusRequirement.ANY,
                user = action.user,
            ))

            await self.__submitEvent(UseTm36ChatterItemEvent(
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                itemDetails = itemDetails,
                originatingAction = action,
            ))

        else:
            raise ValueError(f'Encountered unknown Tm36SpecialEffectUseCaseInterface.AbsSpecialEffect ({specialEffect=}) ({action=})')

    async def __handleTradeItemAction(self, action: TradeChatterItemAction):
        if not isinstance(action, TradeChatterItemAction):
            raise TypeError(f'action argument is malformed: \"{action}\"')

        if action.itemType not in await self.__chatterInventorySettings.getEnabledItemTypes():
            await self.__submitEvent(TradeChatterItemTypeDisabledItemEvent(
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                originatingAction = action,
            ))
            return

        fromChatterUserData = await self.__twitchUserIdsHelper.requireById(
            userId = action.fromChatterUserId,
            twitchAccessToken = await self.__twitchTokensUtils.getAccessTokenByIdOrFallback(
                twitchChannelId = action.twitchChannelId,
            ),
        )

        toChatterUserData = await self.__twitchUserIdsHelper.requireById(
            userId = action.toChatterUserId,
            twitchAccessToken = await self.__twitchTokensUtils.getAccessTokenByIdOrFallback(
                twitchChannelId = action.twitchChannelId,
            ),
        )

        fromChatterCurrentInventory = await self.__chatterInventoryRepository.get(
            chatterUserId = action.fromChatterUserId,
            twitchChannelId = action.twitchChannelId,
        )

        # There is a lot of room for exploitation without this fairly obtuse line. We
        # really, really don't want to allow for anyone to sneak in trade amounts that
        # could cause item duplications, maybe cause people to be ripped off, or for
        # people to end up with negative inventory amounts.
        #
        # This line intends to normalize/handle all of these potentially weird
        # interactions by forcing us down to a tradeAmount of 0.
        tradeAmount = int(max(min(action.tradeAmount, fromChatterCurrentInventory[action.itemType]), 0))

        if tradeAmount < 1:
            await self.__submitEvent(TradeChatterNotEnoughInventoryItemEvent(
                tradeAmount = tradeAmount,
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                originatingAction = action,
                fromChatterUserData = fromChatterUserData,
                toChatterUserData = toChatterUserData,
            ))
            return

        toChatterInventory = await self.__chatterInventoryRepository.update(
            itemType = action.itemType,
            changeAmount = tradeAmount,
            chatterUserId = action.toChatterUserId,
            twitchChannelId = action.twitchChannelId,
        )

        fromChatterInventory = await self.__chatterInventoryRepository.update(
            itemType = action.itemType,
            changeAmount = tradeAmount * -1,
            chatterUserId = action.fromChatterUserId,
            twitchChannelId = action.twitchChannelId,
        )

        await self.__submitEvent(TradeChatterItemEvent(
            fromChatterInventory = fromChatterInventory,
            toChatterInventory = toChatterInventory,
            tradeAmount = tradeAmount,
            eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            originatingAction = action,
            fromChatterUserData = fromChatterUserData,
            toChatterUserData = toChatterUserData,
        ))

    async def __handleUseItemAction(self, action: UseChatterItemAction):
        if not isinstance(action, UseChatterItemAction):
            raise TypeError(f'action argument is malformed: \"{action}\"')

        if action.itemType not in await self.__chatterInventorySettings.getEnabledItemTypes():
            await self.__submitEvent(DisabledItemTypeChatterItemEvent(
                eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                originatingAction = action,
            ))
            return

        chatterInventory: ChatterInventoryData | None = None

        if not action.ignoreInventory:
            chatterInventory = await self.__chatterInventoryRepository.get(
                chatterUserId = action.chatterUserId,
                twitchChannelId = action.twitchChannelId,
            )

            if chatterInventory[action.itemType] < 1:
                await self.__submitEvent(NotEnoughInventoryChatterItemEvent(
                    chatterInventory = chatterInventory,
                    eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
                    originatingAction = action,
                ))
                return

        match action.itemType:
            case ChatterItemType.AIR_STRIKE:
                await self.__handleAirStrikeItemAction(
                    chatterInventory = chatterInventory,
                    action = action,
                )

            case ChatterItemType.ANIMAL_PET:
                await self.__handleAnimalPetItemAction(
                    chatterInventory = chatterInventory,
                    action = action,
                )

            case ChatterItemType.BANANA:
                await self.__handleBananaItemAction(
                    chatterInventory = chatterInventory,
                    action = action,
                )

            case ChatterItemType.CASSETTE_TAPE:
                await self.__handleCassetteTapeItemAction(
                    chatterInventory = chatterInventory,
                    action = action,
                )

            case ChatterItemType.CROWD_MIC:
                await self.__handleCrowdMicItemAction(
                    chatterInventory = chatterInventory,
                    action = action,
                )

            case ChatterItemType.GASHAPON:
                await self.__handleGashaponItemAction(
                    chatterInventory = chatterInventory,
                    action = action,
                )

            case ChatterItemType.GRENADE:
                await self.__handleGrenadeItemAction(
                    chatterInventory = chatterInventory,
                    action = action,
                )

            case ChatterItemType.TM_36:
                await self.__handleTm36ItemAction(
                    chatterInventory = chatterInventory,
                    action = action,
                )

            case ChatterItemType.VORE:
                await self.__handleVoreItemAction(
                    chatterInventory = chatterInventory,
                    action = action,
                )

            case _:
                raise UnknownChatterItemTypeException(f'Encountered unknown ChatterItemType: \"{action}\"')

    async def __handleVoreItemAction(
        self,
        chatterInventory: ChatterInventoryData | None,
        action: UseChatterItemAction,
    ):
        itemDetails = await self.__chatterInventorySettings.getVoreItemDetails()

        timeoutDuration: Final[AbsTimeoutDuration] = ExactTimeoutDuration(
            seconds = itemDetails.timeoutDurationSeconds,
        )

        tokensAndDetails = await self.__fetchTokensAndDetails(
            twitchChannelId = action.twitchChannelId,
        )

        self.__timeoutActionMachine.submitAction(VoreTimeoutAction(
            timeoutDuration = timeoutDuration,
            ignoreInventory = action.ignoreInventory,
            bits = action.bits,
            actionId = await self.__timeoutIdGenerator.generateActionId(),
            chatMessage = action.chatMessage,
            instigatorUserId = action.chatterUserId,
            moderatorTwitchAccessToken = tokensAndDetails.moderatorTwitchAccessToken,
            moderatorUserId = tokensAndDetails.moderatorUserId,
            twitchChannelId = action.twitchChannelId,
            twitchChatMessageId = action.twitchChatMessageId,
            userTwitchAccessToken = tokensAndDetails.userTwitchAccessToken,
            streamStatusRequirement = TimeoutStreamStatusRequirement.ANY,
            user = action.user,
        ))

        await self.__submitEvent(UseVoreChatterItemEvent(
            eventId = await self.__chatterInventoryIdGenerator.generateEventId(),
            originatingAction = action,
            itemDetails = itemDetails,
        ))

    async def __refreshCrowdMicrophones(self):
        result = await self.__refreshCrowdMicrophonesUseCase.invoke()

        for deadMicrophone in result.deadMicrophones:
            await self.__submitEvent(CrowdMicEndedItemEvent(
                deadMicrophone = deadMicrophone,
                eventId = await self.__timeoutIdGenerator.generateEventId(),
                singingEmote = await self.__trollmojiHelper.getSingingEmoteOrBackup(),
                originatingAction = deadMicrophone.originatingAction,
            ))

    def start(self):
        if self.__isStarted:
            self.__timber.log('ChatterInventoryMachine', 'Not starting ChatterInventoryMachine as it has already been started')
            return

        self.__isStarted = True
        self.__timber.log('ChatterInventoryMachine', 'Starting ChatterInventoryMachine...')
        self.__backgroundTaskHelper.createTask(self.__startActionLoop())
        self.__backgroundTaskHelper.createTask(self.__startEventLoop())

    async def __startActionLoop(self):
        while True:
            actions: FrozenList[AbsChatterItemAction] = FrozenList()

            try:
                while not self.__actionQueue.empty():
                    action = self.__actionQueue.get_nowait()
                    actions.append(action)
            except queue.Empty as e:
                self.__timber.log('ChatterInventoryMachine', f'Encountered queue.Empty when building up actions list (queue size: {self.__actionQueue.qsize()}) ({len(actions)=})', e, traceback.format_exc())

            actions.freeze()

            for index, action in enumerate(actions):
                try:
                    await self.__handleItemAction(action)
                except Exception as e:
                    self.__timber.log('ChatterInventoryMachine', f'Encountered unknown Exception when looping through actions (queue size: {self.__actionQueue.qsize()}) ({len(actions)=}) ({index=}) ({action=})', e, traceback.format_exc())

            await self.__refreshCrowdMicrophones()
            await asyncio.sleep(self.__sleepTimeSeconds)

    async def __startEventLoop(self):
        while True:
            events: FrozenList[AbsChatterItemEvent] = FrozenList()

            try:
                while not self.__eventQueue.empty():
                    event = self.__eventQueue.get_nowait()
                    events.append(event)
            except queue.Empty as e:
                self.__timber.log('ChatterInventoryMachine', f'Encountered queue.Empty when building up events list (queue size: {self.__eventQueue.qsize()}) ({len(events)=}) ({events=})', e, traceback.format_exc())

            events.freeze()

            for index, event in enumerate(events):
                try:
                    await self.__chatterItemEventListener.onNewChatterItemEvent(event)
                except Exception as e:
                    self.__timber.log('ChatterInventoryMachine', f'Encountered unknown Exception when looping through events (queue size: {self.__eventQueue.qsize()}) ({len(events)=}) ({index=}) ({event=})', e, traceback.format_exc())

            await asyncio.sleep(self.__sleepTimeSeconds)

    def submitAction(self, action: AbsChatterItemAction):
        if not isinstance(action, AbsChatterItemAction):
            raise TypeError(f'action argument is malformed: \"{action}\"')

        try:
            self.__actionQueue.put(action, block = True, timeout = self.__queueTimeoutSeconds)
        except queue.Full as e:
            self.__timber.log('ChatterInventoryMachine', f'Encountered queue.Full when submitting a new action ({action}) into the action queue (queue size: {self.__actionQueue.qsize()})', e, traceback.format_exc())

    async def __submitEvent(self, event: AbsChatterItemEvent):
        if not isinstance(event, AbsChatterItemEvent):
            raise TypeError(f'event argument is malformed: \"{event}\"')

        try:
            self.__eventQueue.put(event, block = True, timeout = self.__queueTimeoutSeconds)
        except queue.Full as e:
            self.__timber.log('ChatterInventoryMachine', f'Encountered queue.Full when submitting a new event ({event}) into the event queue (queue size: {self.__eventQueue.qsize()})', e, traceback.format_exc())
