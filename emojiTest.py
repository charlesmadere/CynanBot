import asyncio
from asyncio import AbstractEventLoop
from dataclasses import dataclass
from typing import Collection, Final

import emoji
from emoji import Token
from frozenlist import FrozenList

from src.emojiHelper.emojiData import EmojiData
from src.emojiHelper.emojiHelper import EmojiHelper
from src.emojiHelper.emojiHelperInterface import EmojiHelperInterface
from src.emojiHelper.emojiRepository import EmojiRepository
from src.emojiHelper.emojiRepositoryInterface import EmojiRepositoryInterface
from src.misc.randomUtils import RandomUtils
from src.misc.randomUtilsInterface import RandomUtilsInterface
from src.storage.jsonFileReader import JsonFileReader
from src.timber.timberInterface import TimberInterface
from src.timber.timberStub import TimberStub

eventLoop: Final[AbstractEventLoop] = asyncio.new_event_loop()
asyncio.set_event_loop(eventLoop)

timber: Final[TimberInterface] = TimberStub()

randomUtils: Final[RandomUtilsInterface] = RandomUtils()

emojiRepository: Final[EmojiRepositoryInterface] = EmojiRepository(
    emojiJsonReader = JsonFileReader(
        eventLoop = eventLoop,
        fileName = 'emojiRepository.json',
    ),
    timber = timber,
)

emojiHelper: Final[EmojiHelperInterface] = EmojiHelper(
    emojiRepository = emojiRepository,
    randomUtils = randomUtils,
)

@dataclass(frozen = True, slots = True)
class TitleAndEmoji:
    oldTitleEmojis: Collection[Token]
    newChosenEmoji: EmojiData
    randomizerAttempts: int
    newChosenTitle: str

async def determineNextTitleAndEmoji(currentTitle: str) -> TitleAndEmoji:
    allFoodAndDrinkEmoji = await emojiHelper.getAllFoodAndDrinkEmoji()

    allFoodAndDrinkEmojiChars: set[str] = set()
    for foodAndDrinkEmoji in allFoodAndDrinkEmoji:
        allFoodAndDrinkEmojiChars.add(foodAndDrinkEmoji.emoji)

    newChosenEmoji = randomUtils.choice(allFoodAndDrinkEmoji)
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
            newChosenEmoji = randomUtils.choice(allFoodAndDrinkEmoji)
            randomizerAttempts += 1

        newChosenTitle = f'{currentTitle[0:existingEmoji.value.start]}{newChosenEmoji.emoji}{currentTitle[existingEmoji.value.end:]}'
    else:
        newChosenTitle = f'{newChosenEmoji.emoji} {currentTitle}'

    return TitleAndEmoji(
        oldTitleEmojis = currentTitleEmojis,
        newChosenEmoji = newChosenEmoji,
        randomizerAttempts = randomizerAttempts,
        newChosenTitle = newChosenTitle,
    )

async def main():
    pass

    randomEmoji = await emojiHelper.getRandomAnimalEmoji()
    print(f'{randomEmoji=}')

    allFoodAndDrinkEmoji = await emojiHelper.getAllFoodAndDrinkEmoji()
    print(f'{allFoodAndDrinkEmoji=}')

    x = await determineNextTitleAndEmoji('🥄 🦕 some Python dev for a little bit, then any% PRKD 🍔')
    print(f'{x=}')

    pass

eventLoop.run_until_complete(main())
