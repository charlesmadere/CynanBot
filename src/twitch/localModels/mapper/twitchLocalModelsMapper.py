from typing import Collection

from frozenlist import FrozenList

from .twitchLocalModelsMapperInterface import TwitchLocalModelsMapperInterface
from ..twitchBitsUseType import TwitchBitsUseType as LocalBitsUseType
from ..twitchChatMessageFragment import TwitchChatMessageFragment as LocalChatMessageFragment
from ..twitchChatMessageFragmentCheermote import TwitchChatMessageFragmentCheermote as LocalChatMessageFragmentCheermote
from ..twitchChatMessageFragmentEmote import TwitchChatMessageFragmentEmote as LocalChatMessageFragmentEmote
from ..twitchChatMessageFragmentGif import TwitchChatMessageFragmentGif as LocalChatMessageFragmentGif
from ..twitchChatMessageFragmentMention import TwitchChatMessageFragmentMention as LocalChatMessageFragmentMention
from ..twitchChatMessageFragmentType import TwitchChatMessageFragmentType as LocalChatMessageFragmentType
from ..twitchCheerMetadata import TwitchCheerMetadata as LocalCheerMetadata
from ..twitchCommunitySubGift import TwitchCommunitySubGift as LocalCommunitySubGift
from ..twitchCustomPowerUp import TwitchCustomPowerUp as LocalCustomPowerUp
from ..twitchCustomPowerUpData import TwitchCustomPowerUpData as LocalCustomPowerUpData
from ..twitchEmoteImageFormat import TwitchEmoteImageFormat as LocalEmoteImageFormat
from ..twitchHypeTrainState import TwitchHypeTrainState as LocalHypeTrainState
from ..twitchHypeTrainType import TwitchHypeTrainType as LocalHypeTrainType
from ..twitchOutcome import TwitchOutcome as LocalOutcome
from ..twitchOutcomeColor import TwitchOutcomeColor as LocalOutcomeColor
from ..twitchOutcomePredictor import TwitchOutcomePredictor as LocalOutcomePredictor
from ..twitchPollChoice import TwitchPollChoice as LocalPollChoice
from ..twitchPredictionStatus import TwitchPredictionStatus as LocalPredictionStatus
from ..twitchResub import TwitchResub as LocalResub
from ..twitchResubscriptionMessage import TwitchResubscriptionMessage as LocalResubscriptionMessage
from ..twitchResubscriptionMessageEmote import TwitchResubscriptionMessageEmote as LocalResubscriptionMessageEmote
from ..twitchSubGift import TwitchSubGift as LocalSubGift
from ..twitchSubscriberTier import TwitchSubscriberTier as LocalSubscriberTier
from ..twitchWatchStreak import TwitchWatchStreak as LocalWatchStreak
from ...api.models.twitchBitsUseType import TwitchBitsUseType as ApiBitsUseType
from ...api.models.twitchChatMessageFragment import TwitchChatMessageFragment as ApiChatMessageFragment
from ...api.models.twitchChatMessageFragmentCheermote import \
    TwitchChatMessageFragmentCheermote as ApiChatMessageFragmentCheermote
from ...api.models.twitchChatMessageFragmentEmote import TwitchChatMessageFragmentEmote as ApiChatMessageFragmentEmote
from ...api.models.twitchChatMessageFragmentGif import TwitchChatMessageFragmentGif as ApiChatMessageFragmentGif
from ...api.models.twitchChatMessageFragmentMention import \
    TwitchChatMessageFragmentMention as ApiChatMessageFragmentMention
from ...api.models.twitchChatMessageFragmentType import TwitchChatMessageFragmentType as ApiChatMessageFragmentType
from ...api.models.twitchCheerMetadata import TwitchCheerMetadata as ApiCheerMetadata
from ...api.models.twitchCommunitySubGift import TwitchCommunitySubGift as ApiCommunitySubGift
from ...api.models.twitchCustomPowerUp import TwitchCustomPowerUp as ApiCustomPowerUp
from ...api.models.twitchCustomPowerUpData import TwitchCustomPowerUpData as ApiCustomPowerUpData
from ...api.models.twitchEmoteImageFormat import TwitchEmoteImageFormat as ApiEmoteImageFormat
from ...api.models.twitchHypeTrainType import TwitchHypeTrainType as ApiHypeTrainType
from ...api.models.twitchOutcome import TwitchOutcome as ApiOutcome
from ...api.models.twitchOutcomeColor import TwitchOutcomeColor as ApiOutcomeColor
from ...api.models.twitchOutcomePredictor import TwitchOutcomePredictor as ApiOutcomePredictor
from ...api.models.twitchPollChoice import TwitchPollChoice as ApiPollChoice
from ...api.models.twitchPredictionStatus import TwitchPredictionStatus as ApiPredictionStatus
from ...api.models.twitchResub import TwitchResub as ApiResub
from ...api.models.twitchResubscriptionMessage import TwitchResubscriptionMessage as ApiResubscriptionMessage
from ...api.models.twitchResubscriptionMessageEmote import \
    TwitchResubscriptionMessageEmote as ApiResubscriptionMessageEmote
from ...api.models.twitchSubGift import TwitchSubGift as ApiSubGift
from ...api.models.twitchSubscriberTier import TwitchSubscriberTier as ApiSubscriberTier
from ...api.models.twitchWatchStreak import TwitchWatchStreak as ApiWatchStreak
from ...api.models.twitchWebsocketSubscriptionType import \
    TwitchWebsocketSubscriptionType as ApiWebsocketSubscriptionType


class TwitchLocalModelsMapper(TwitchLocalModelsMapperInterface):

    async def mapBitsUseType(
        self,
        bitsUseType: ApiBitsUseType | None,
    ) -> LocalBitsUseType | None:
        if bitsUseType is None:
            return None

        match bitsUseType:
            case ApiBitsUseType.CHEER: return LocalBitsUseType.CHEER
            case ApiBitsUseType.CUSTOM_POWER_UP: return LocalBitsUseType.CUSTOM_POWER_UP
            case ApiBitsUseType.POWER_UP: return LocalBitsUseType.POWER_UP

    async def mapChatMessageFragment(
        self,
        chatMessageFragment: ApiChatMessageFragment | None,
    ) -> LocalChatMessageFragment | None:
        if chatMessageFragment is None:
            return None

        cheermote = await self.mapChatMessageFragmentCheermote(chatMessageFragment.cheermote)
        emote = await self.mapChatMessageFragmentEmote(chatMessageFragment.emote)
        gif = await self.mapChatMessageFragmentGif(chatMessageFragment.gif)
        mention = await self.mapChatMessageFragmentMention(chatMessageFragment.mention)
        fragmentType = await self.requireChatMessageFragmentType(chatMessageFragment.fragmentType)

        return LocalChatMessageFragment(
            text = chatMessageFragment.text,
            cheermote = cheermote,
            emote = emote,
            gif = gif,
            mention = mention,
            fragmentType = fragmentType,
        )

    async def mapChatMessageFragments(
        self,
        chatMessageFragments: Collection[ApiChatMessageFragment] | None,
    ) -> FrozenList[LocalChatMessageFragment]:
        fragments: FrozenList[LocalChatMessageFragment] = FrozenList()

        if chatMessageFragments is not None:
            for chatMessageFragment in chatMessageFragments:
                fragment = await self.requireChatMessageFragment(chatMessageFragment)
                fragments.append(fragment)

        fragments.freeze()
        return fragments

    async def mapChatMessageFragmentCheermote(
        self,
        chatMessageFragmentCheermote: ApiChatMessageFragmentCheermote | None,
    ) -> LocalChatMessageFragmentCheermote | None:
        if chatMessageFragmentCheermote is None:
            return None

        return LocalChatMessageFragmentCheermote(
            bits = chatMessageFragmentCheermote.bits,
            tier = chatMessageFragmentCheermote.tier,
            prefix = chatMessageFragmentCheermote.prefix,
        )

    async def mapChatMessageFragmentEmote(
        self,
        chatMessageFragmentEmote: ApiChatMessageFragmentEmote | None,
    ) -> LocalChatMessageFragmentEmote | None:
        if chatMessageFragmentEmote is None:
            return None

        imageFormats: set[LocalEmoteImageFormat] = set()

        for apiImageFormat in chatMessageFragmentEmote.imageFormats:
            imageFormat = await self.requireEmoteImageFormat(apiImageFormat)
            imageFormats.add(imageFormat)

        return LocalChatMessageFragmentEmote(
            imageFormats = frozenset(imageFormats),
            emoteId = chatMessageFragmentEmote.emoteId,
            emoteSetId = chatMessageFragmentEmote.emoteSetId,
            ownerId = chatMessageFragmentEmote.ownerId,
        )

    async def mapChatMessageFragmentMention(
        self,
        chatMessageFragmentMention: ApiChatMessageFragmentMention | None,
    ) -> LocalChatMessageFragmentMention | None:
        if chatMessageFragmentMention is None:
            return None

        return LocalChatMessageFragmentMention(
            userId = chatMessageFragmentMention.userId,
            userLogin = chatMessageFragmentMention.userLogin,
            userName = chatMessageFragmentMention.userName,
        )

    async def mapChatMessageFragmentGif(
        self,
        chatMessageFragmentGif: ApiChatMessageFragmentGif | None,
    ) -> LocalChatMessageFragmentGif | None:
        if chatMessageFragmentGif is None:
            return None

        return LocalChatMessageFragmentGif(
            gifId = chatMessageFragmentGif.gifId,
            url = chatMessageFragmentGif.url,
        )

    async def mapChatMessageFragmentType(
        self,
        chatMessageFragmentType: ApiChatMessageFragmentType | None,
    ) -> LocalChatMessageFragmentType | None:
        if chatMessageFragmentType is None:
            return None

        match chatMessageFragmentType:
            case ApiChatMessageFragmentType.CHEERMOTE: return LocalChatMessageFragmentType.CHEERMOTE
            case ApiChatMessageFragmentType.EMOTE: return LocalChatMessageFragmentType.EMOTE
            case ApiChatMessageFragmentType.GIF: return LocalChatMessageFragmentType.GIF
            case ApiChatMessageFragmentType.MENTION: return LocalChatMessageFragmentType.MENTION
            case ApiChatMessageFragmentType.TEXT: return LocalChatMessageFragmentType.TEXT

    async def mapCheerMetadata(
        self,
        cheerMetadata: ApiCheerMetadata | None,
    ) -> LocalCheerMetadata | None:
        if cheerMetadata is None:
            return None

        return LocalCheerMetadata(
            bits = cheerMetadata.bits,
        )

    async def mapCommunitySubGift(
        self,
        communitySubGift: ApiCommunitySubGift | None,
    ) -> LocalCommunitySubGift | None:
        if communitySubGift is None:
            return None

        subTier = await self.requireSubscriberTier(communitySubGift.subTier)

        return LocalCommunitySubGift(
            cumulativeTotal = communitySubGift.cumulativeTotal,
            total = communitySubGift.total,
            communitySubGiftId = communitySubGift.communitySubGiftId,
            subTier = subTier,
        )

    async def mapCustomPowerUp(
        self,
        customPowerUp: ApiCustomPowerUp | None,
    ) -> LocalCustomPowerUp | None:
        if customPowerUp is None:
            return None

        return LocalCustomPowerUp(
            bits = customPowerUp.bits,
            powerUpId = customPowerUp.powerUpId,
            prompt = customPowerUp.prompt,
            title = customPowerUp.title,
        )

    async def mapCustomPowerUpData(
        self,
        customPowerUpData: ApiCustomPowerUpData | None,
    ) -> LocalCustomPowerUpData | None:
        if customPowerUpData is None:
            return None

        return LocalCustomPowerUpData(
            rewardId = customPowerUpData.rewardId,
            title = customPowerUpData.title,
        )

    async def mapEmoteImageFormat(
        self,
        emoteImageFormat: ApiEmoteImageFormat | None,
    ) -> LocalEmoteImageFormat | None:
        if emoteImageFormat is None:
            return None

        match emoteImageFormat:
            case ApiEmoteImageFormat.ANIMATED: return LocalEmoteImageFormat.ANIMATED
            case ApiEmoteImageFormat.STATIC: return LocalEmoteImageFormat.STATIC

    async def mapHypeTrainState(
        self,
        websocketSubscriptionType: ApiWebsocketSubscriptionType | None,
    ) -> LocalHypeTrainState | None:
        if websocketSubscriptionType is None:
            return None

        match websocketSubscriptionType:
            case ApiWebsocketSubscriptionType.CHANNEL_HYPE_TRAIN_BEGIN: return LocalHypeTrainState.BEGIN
            case ApiWebsocketSubscriptionType.CHANNEL_HYPE_TRAIN_END: return LocalHypeTrainState.END
            case ApiWebsocketSubscriptionType.CHANNEL_HYPE_TRAIN_PROGRESS: return LocalHypeTrainState.PROGRESS
            case _: return None

    async def mapHypeTrainType(
        self,
        hypeTrainType: ApiHypeTrainType | None,
    ) -> LocalHypeTrainType | None:
        if hypeTrainType is None:
            return None

        match hypeTrainType:
            case ApiHypeTrainType.GOLDEN_KAPPA: return LocalHypeTrainType.GOLDEN_KAPPA
            case ApiHypeTrainType.MYTHIC: return LocalHypeTrainType.MYTHIC
            case ApiHypeTrainType.REGULAR: return LocalHypeTrainType.REGULAR
            case ApiHypeTrainType.TREASURE: return LocalHypeTrainType.TREASURE

    async def mapOutcome(
        self,
        outcome: ApiOutcome | None,
    ) -> LocalOutcome | None:
        if outcome is None:
            return None

        topPredictors = await self.mapOutcomePredictors(outcome.topPredictors)
        color = await self.requireOutcomeColor(outcome.color)

        return LocalOutcome(
            topPredictors = topPredictors,
            channelPoints = outcome.channelPoints,
            users = outcome.users,
            outcomeId = outcome.outcomeId,
            title = outcome.title,
            color = color,
        )

    async def mapOutcomes(
        self,
        outcomes: Collection[ApiOutcome] | None,
    ) -> FrozenList[LocalOutcome]:
        frozenOutcomes: FrozenList[LocalOutcome] = FrozenList()

        if outcomes is not None:
            for outcome in outcomes:
                localOutcome = await self.requireOutcome(outcome)
                frozenOutcomes.append(localOutcome)

        frozenOutcomes.freeze()
        return frozenOutcomes

    async def mapOutcomeColor(
        self,
        outcomeColor: ApiOutcomeColor | None,
    ) -> LocalOutcomeColor | None:
        if outcomeColor is None:
            return None

        match outcomeColor:
            case ApiOutcomeColor.BLUE: return LocalOutcomeColor.BLUE
            case ApiOutcomeColor.PINK: return LocalOutcomeColor.PINK

    async def mapOutcomePredictor(
        self,
        outcomePredictor: ApiOutcomePredictor | None,
    ) -> LocalOutcomePredictor | None:
        if outcomePredictor is None:
            return None

        return LocalOutcomePredictor(
            channelPointsUsed = outcomePredictor.channelPointsUsed,
            channelPointsWon = outcomePredictor.channelPointsWon,
            userId = outcomePredictor.userId,
            userLogin = outcomePredictor.userLogin,
            userName = outcomePredictor.userName,
        )

    async def mapOutcomePredictors(
        self,
        outcomePredictors: Collection[ApiOutcomePredictor] | None,
    ) -> FrozenList[LocalOutcomePredictor]:
        frozenOutcomePredictors: FrozenList[LocalOutcomePredictor] = FrozenList()

        if outcomePredictors is not None:
            for outcomePredictor in outcomePredictors:
                localOutcomePredictor = await self.requireOutcomePredictor(outcomePredictor)
                frozenOutcomePredictors.append(localOutcomePredictor)

        frozenOutcomePredictors.freeze()
        return frozenOutcomePredictors

    async def mapPollChoice(
        self,
        pollChoice: ApiPollChoice | None,
    ) -> LocalPollChoice | None:
        if pollChoice is None:
            return None

        return LocalPollChoice(
            channelPointsVotes = pollChoice.channelPointsVotes,
            votes = pollChoice.votes,
            choiceId = pollChoice.choiceId,
            title = pollChoice.title,
        )

    async def mapPollChoices(
        self,
        pollChoices: Collection[ApiPollChoice] | None,
    ) -> FrozenList[LocalPollChoice]:
        choices: FrozenList[LocalPollChoice] = FrozenList()

        if pollChoices is not None:
            for pollChoice in pollChoices:
                choice = await self.requirePollChoice(pollChoice)
                choices.append(choice)

        choices.freeze()
        return choices

    async def mapPredictionStatus(
        self,
        predictionStatus: ApiPredictionStatus | None,
    ) -> LocalPredictionStatus | None:
        if predictionStatus is None:
            return None

        match predictionStatus:
            case ApiPredictionStatus.ACTIVE: return LocalPredictionStatus.ACTIVE
            case ApiPredictionStatus.CANCELED: return LocalPredictionStatus.CANCELED
            case ApiPredictionStatus.LOCKED: return LocalPredictionStatus.LOCKED
            case ApiPredictionStatus.RESOLVED: return LocalPredictionStatus.RESOLVED

    async def mapResub(
        self,
        resub: ApiResub | None,
    ) -> LocalResub | None:
        if resub is None:
            return None

        subTier = await self.requireSubscriberTier(resub.subTier)

        return LocalResub(
            gifterIsAnonymous = resub.gifterIsAnonymous,
            isGift = resub.isGift,
            isPrime = resub.isPrime,
            cumulativeMonths = resub.cumulativeMonths,
            durationMonths = resub.durationMonths,
            streakMonths = resub.streakMonths,
            gifterUserId = resub.gifterUserId,
            gifterUserLogin = resub.gifterUserLogin,
            gifterUserName = resub.gifterUserName,
            subTier = subTier,
        )

    async def mapResubscriptionMessage(
        self,
        resubscriptionMessage: ApiResubscriptionMessage | None,
    ) -> LocalResubscriptionMessage | None:
        if resubscriptionMessage is None:
            return None

        emotes: FrozenList[LocalResubscriptionMessageEmote] = FrozenList()

        for resubscriptionMessageEmote in resubscriptionMessage.emotes:
            emote = await self.requireResubscriptionMessageEmote(resubscriptionMessageEmote)
            emotes.append(emote)

        emotes.freeze()

        return LocalResubscriptionMessage(
            emotes = emotes,
            text = resubscriptionMessage.text,
        )

    async def mapResubscriptionMessageEmote(
        self,
        resubscriptionMessageEmote: ApiResubscriptionMessageEmote | None,
    ) -> LocalResubscriptionMessageEmote | None:
        if resubscriptionMessageEmote is None:
            return None

        return LocalResubscriptionMessageEmote(
            begin = resubscriptionMessageEmote.begin,
            end = resubscriptionMessageEmote.end,
            emoteId = resubscriptionMessageEmote.emoteId,
        )

    async def mapSubGift(
        self,
        subGift: ApiSubGift | None,
    ) -> LocalSubGift | None:
        if subGift is None:
            return None

        subTier = await self.requireSubscriberTier(subGift.subTier)

        return LocalSubGift(
            cumulativeTotal = subGift.cumulativeTotal,
            durationMonths = subGift.durationMonths,
            communityGiftId = subGift.communityGiftId,
            recipientUserId = subGift.recipientUserId,
            recipientUserLogin = subGift.recipientUserLogin,
            recipientUserName = subGift.recipientUserName,
            subTier = subTier,
        )

    async def mapSubscriberTier(
        self,
        subscriberTier: ApiSubscriberTier | None,
    ) -> LocalSubscriberTier | None:
        if subscriberTier is None:
            return None

        match subscriberTier:
            case ApiSubscriberTier.PRIME: return LocalSubscriberTier.PRIME
            case ApiSubscriberTier.TIER_ONE: return LocalSubscriberTier.TIER_ONE
            case ApiSubscriberTier.TIER_TWO: return LocalSubscriberTier.TIER_TWO
            case ApiSubscriberTier.TIER_THREE: return LocalSubscriberTier.TIER_THREE

    async def mapWatchStreak(
        self,
        watchStreak: ApiWatchStreak | None,
    ) -> LocalWatchStreak | None:
        if watchStreak is None:
            return None

        return LocalWatchStreak(
            channelPointsAwarded = watchStreak.channelPointsAwarded,
            streakCount = watchStreak.streakCount,
        )

    async def requireChatMessageFragment(
        self,
        chatMessageFragment: ApiChatMessageFragment | None,
    ) -> LocalChatMessageFragment:
        result = await self.mapChatMessageFragment(
            chatMessageFragment = chatMessageFragment,
        )

        if result is None:
            raise ValueError(f'Unable to map \"{chatMessageFragment}\" into LocalChatMessageFragment')

        return result

    async def requireChatMessageFragmentType(
        self,
        chatMessageFragmentType: ApiChatMessageFragmentType | None,
    ) -> LocalChatMessageFragmentType:
        result = await self.mapChatMessageFragmentType(
            chatMessageFragmentType = chatMessageFragmentType,
        )

        if result is None:
            raise ValueError(f'Unable to map \"{chatMessageFragmentType}\" into LocalChatMessageFragmentType')

        return result

    async def requireEmoteImageFormat(
        self,
        emoteImageFormat: ApiEmoteImageFormat | None,
    ) -> LocalEmoteImageFormat:
        result = await self.mapEmoteImageFormat(
            emoteImageFormat = emoteImageFormat,
        )

        if result is None:
            raise ValueError(f'Unable to map \"{emoteImageFormat}\" into LocalEmoteImageFormat')

        return result

    async def requireOutcome(
        self,
        outcome: ApiOutcome | None,
    ) -> LocalOutcome:
        result = await self.mapOutcome(
            outcome = outcome,
        )

        if result is None:
            raise ValueError(f'Unable to map \"{outcome}\" into LocalOutcome')

        return result

    async def requireOutcomeColor(
        self,
        outcomeColor: ApiOutcomeColor | None,
    ) -> LocalOutcomeColor:
        result = await self.mapOutcomeColor(
            outcomeColor = outcomeColor,
        )

        if result is None:
            raise ValueError(f'Unable to map \"{outcomeColor}\" into LocalOutcomeColor')

        return result

    async def requireOutcomePredictor(
        self,
        outcomePredictor: ApiOutcomePredictor | None,
    ) -> LocalOutcomePredictor:
        result = await self.mapOutcomePredictor(
            outcomePredictor = outcomePredictor,
        )

        if result is None:
            raise ValueError(f'Unable to map \"{outcomePredictor}\" into LocalOutcomePredictor')

        return result

    async def requirePollChoice(
        self,
        pollChoice: ApiPollChoice | None,
    ) -> LocalPollChoice:
        result = await self.mapPollChoice(
            pollChoice = pollChoice,
        )

        if result is None:
            raise ValueError(f'Unable to map \"{pollChoice}\" into LocalPollChoice')

        return result

    async def requireResubscriptionMessageEmote(
        self,
        resubscriptionMessageEmote: ApiResubscriptionMessageEmote | None,
    ) -> LocalResubscriptionMessageEmote:
        result = await self.mapResubscriptionMessageEmote(
            resubscriptionMessageEmote = resubscriptionMessageEmote,
        )

        if result is None:
            raise ValueError(f'Unable to map \"{resubscriptionMessageEmote}\" into LocalResubscriptionMessageEmote')

        return result

    async def requireSubscriberTier(
        self,
        subscriberTier: ApiSubscriberTier | None,
    ) -> LocalSubscriberTier:
        result = await self.mapSubscriberTier(
            subscriberTier = subscriberTier,
        )

        if result is None:
            raise ValueError(f'Unable to map \"{subscriberTier}\" into LocalSubscriberTier')

        return result
