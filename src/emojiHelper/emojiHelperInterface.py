from abc import ABC, abstractmethod

from .emojiData import EmojiData


class EmojiHelperInterface(ABC):

    @abstractmethod
    async def getAllFoodAndDrinkEmoji(self) -> frozenset[EmojiData]:
        pass

    @abstractmethod
    async def getHumanNameForEmoji(self, emoji: str | None) -> str | None:
        pass

    @abstractmethod
    async def getRandomAnimalEmoji(self) -> EmojiData:
        pass

    @abstractmethod
    async def getRandomFoodAndDrinkEmoji(self) -> EmojiData:
        pass

    @abstractmethod
    async def getRandomSadEmoji(self) -> EmojiData:
        pass

    @abstractmethod
    async def replaceEmojisWithHumanNames(self, text: str) -> str:
        pass
