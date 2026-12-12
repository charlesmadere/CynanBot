from typing import Final

from .triviaTwitchEmoteHelperInterface import TriviaTwitchEmoteHelperInterface
from ....emojiHelper.emojiHelperInterface import EmojiHelperInterface
from ....trollmoji.trollmojiHelperInterface import TrollmojiHelperInterface


class TriviaTwitchEmoteHelper(TriviaTwitchEmoteHelperInterface):

    def __init__(
        self,
        emojiHelper: EmojiHelperInterface,
        trollmojiHelper: TrollmojiHelperInterface,
    ):
        if not isinstance(emojiHelper, EmojiHelperInterface):
            raise TypeError(f'emojiHelper argument is malformed: \"{emojiHelper}\"')
        if not isinstance(trollmojiHelper, TrollmojiHelperInterface):
            raise TypeError(f'trollmojiHelper argument is malformed: \"{trollmojiHelper}\"')

        self.__emojiHelper: Final[EmojiHelperInterface] = emojiHelper
        self.__trollmojiHelper: Final[TrollmojiHelperInterface] = trollmojiHelper

    async def getCelebratoryEmote(self) -> str | None:
        return await self.__trollmojiHelper.getHypeEmote()

    async def getOutOfTimeEmote(self) -> str | None:
        return await self.__trollmojiHelper.getShrugEmote()

    async def getWrongAnswerEmote(self) -> str:
        trollmojiEmote = await self.__trollmojiHelper.getThumbsDownEmote()

        if trollmojiEmote is not None:
            return trollmojiEmote

        emojiData = await self.__emojiHelper.getRandomSadEmoji()
        return emojiData.emoji
