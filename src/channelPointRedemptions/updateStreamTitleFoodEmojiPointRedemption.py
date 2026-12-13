import traceback
from dataclasses import dataclass
from typing import Collection, Final

import emoji
from emoji import Token
from frozenlist import FrozenList

from .absChannelPointsRedemption import AbsChannelPointRedemption
from .pointsRedemptionResult import PointsRedemptionResult
from ..emojiHelper.emojiData import EmojiData
from ..emojiHelper.emojiHelperInterface import EmojiHelperInterface
from ..misc import utils as utils
from ..misc.randomUtilsInterface import RandomUtilsInterface
from ..timber.timberInterface import TimberInterface
from ..twitch.channelInformationHelper.twitchChannelInformationHelperInterface import \
    TwitchChannelInformationHelperInterface
from ..twitch.chatMessenger.twitchChatMessengerInterface import TwitchChatMessengerInterface
from ..twitch.localModels.twitchChannelPointsRedemption import TwitchChannelPointsRedemption
from ..users.userInterface import UserInterface


class UpdateStreamTitleFoodEmojiPointRedemption(AbsChannelPointRedemption):

    @dataclass(frozen = True, slots = True)
    class TitleAndEmoji:
        oldTitleEmojis: Collection[Token]
        newChosenEmoji: EmojiData
        randomizerAttempts: int
        newChosenTitle: str

    def __init__(
        self,
        emojiHelper: EmojiHelperInterface,
        randomUtils: RandomUtilsInterface,
        timber: TimberInterface,
        twitchChannelInformationHelper: TwitchChannelInformationHelperInterface,
        twitchChatMessenger: TwitchChatMessengerInterface,
    ):
        if not isinstance(emojiHelper, EmojiHelperInterface):
            raise TypeError(f'emojiHelper argument is malformed: \"{emojiHelper}\"')
        elif not isinstance(randomUtils, RandomUtilsInterface):
            raise TypeError(f'randomUtils argument is malformed: \"{randomUtils}\"')
        elif not isinstance(timber, TimberInterface):
            raise TypeError(f'timber argument is malformed: \"{timber}\"')
        elif not isinstance(twitchChannelInformationHelper, TwitchChannelInformationHelperInterface):
            raise TypeError(f'twitchChannelInformationHelper argument is malformed: \"{twitchChannelInformationHelper}\"')
        elif not isinstance(twitchChatMessenger, TwitchChatMessengerInterface):
            raise TypeError(f'twitchChatMessenger argument is malformed: \"{twitchChatMessenger}\"')

        self.__emojiHelper: Final[EmojiHelperInterface] = emojiHelper
        self.__randomUtils: Final[RandomUtilsInterface] = randomUtils
        self.__timber: Final[TimberInterface] = timber
        self.__twitchChannelInformationHelper: Final[TwitchChannelInformationHelperInterface] = twitchChannelInformationHelper
        self.__twitchChatMessenger: Final[TwitchChatMessengerInterface] = twitchChatMessenger

    async def __determineNextTitleAndEmoji(self, currentTitle: str) -> TitleAndEmoji:
        allFoodAndDrinkEmoji = await self.__emojiHelper.getAllFoodAndDrinkEmoji()

        allFoodAndDrinkEmojiChars: set[str] = set()
        for foodAndDrinkEmoji in allFoodAndDrinkEmoji:
            allFoodAndDrinkEmojiChars.add(foodAndDrinkEmoji.emoji)

        newChosenEmoji = self.__randomUtils.choice(allFoodAndDrinkEmoji)
        randomizerAttempts = 0
        newChosenTitle: str

        currentTitleEmojis: FrozenList[Token] = FrozenList(emoji.analyze(currentTitle))
        currentTitleEmojis.freeze()

        currentTitleFoodAndDrinkEmojis: list[Token] = list()

        for currentTitleEmoji in currentTitleEmojis:
            if currentTitleEmoji.value.emoji in allFoodAndDrinkEmojiChars:
                currentTitleFoodAndDrinkEmojis.append(currentTitleEmoji)

        if len(currentTitleFoodAndDrinkEmojis) >= 1:
            existingEmoji = currentTitleEmojis[0]

            while newChosenEmoji.emoji == existingEmoji.value.emoji:
                newChosenEmoji = self.__randomUtils.choice(allFoodAndDrinkEmoji)
                randomizerAttempts += 1

            newChosenTitle = f'{currentTitle[0:existingEmoji.value.start]}{newChosenEmoji.emoji}{currentTitle[existingEmoji.value.end:]}'
        else:
            newChosenTitle = f'{newChosenEmoji.emoji} {currentTitle}'

        return UpdateStreamTitleFoodEmojiPointRedemption.TitleAndEmoji(
            oldTitleEmojis = currentTitleEmojis,
            newChosenEmoji = newChosenEmoji,
            randomizerAttempts = randomizerAttempts,
            newChosenTitle = newChosenTitle,
        )

    async def handlePointsRedemption(
        self,
        pointsRedemption: TwitchChannelPointsRedemption,
    ) -> PointsRedemptionResult:
        try:
            oldTitle = await self.__twitchChannelInformationHelper.requireTitle(
                twitchChannelId = pointsRedemption.twitchChannelId,
            )
        except Exception as e:
            self.__timber.log(self.pointsRedemptionName, f'Failed to fetch current stream title ({pointsRedemption=})', e, traceback.format_exc())
            self.__twitchChatMessenger.send(
                text = f'⚠ Failed to fetch current stream title',
                twitchChannelId = pointsRedemption.twitchChannelId,
            )
            return PointsRedemptionResult.CONSUMED

        nextTitleAndEmoji = await self.__determineNextTitleAndEmoji(
            currentTitle = oldTitle,
        )

        try:
            newTitle = await self.__twitchChannelInformationHelper.setTitle(
                title = nextTitleAndEmoji.newChosenTitle,
                twitchChannelId = pointsRedemption.twitchChannelId,
            )
        except Exception as e:
            self.__timber.log(self.pointsRedemptionName, f'Failed to set new stream title ({nextTitleAndEmoji=}) ({pointsRedemption=})', e, traceback.format_exc())
            self.__twitchChatMessenger.send(
                text = f'⚠ Failed to set new stream title',
                twitchChannelId = pointsRedemption.twitchChannelId,
            )
            return PointsRedemptionResult.CONSUMED

        self.__twitchChatMessenger.send(
            text = f'ⓘ New stream title food emoji is {nextTitleAndEmoji.newChosenEmoji.emoji} {nextTitleAndEmoji.newChosenEmoji.name}',
            twitchChannelId = pointsRedemption.twitchChannelId,
        )

        self.__timber.log(self.pointsRedemptionName, f'Redeemed ({newTitle=}) ({nextTitleAndEmoji=}) ({oldTitle=}) ({pointsRedemption=})')
        return PointsRedemptionResult.CONSUMED

    @property
    def pointsRedemptionName(self) -> str:
        return 'UpdateStreamTitleFoodEmojiPointRedemption'

    def relevantRewardIds(
        self,
        twitchUser: UserInterface,
    ) -> frozenset[str]:
        rewardId = twitchUser.updateStreamTitleFoodEmojiRewardId

        if utils.isValidStr(rewardId):
            return frozenset({ rewardId })
        else:
            return frozenset()
