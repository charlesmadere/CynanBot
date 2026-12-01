import re
from typing import Any, Final, Match, Pattern

from .chatterInventoryMapperInterface import ChatterInventoryMapperInterface
from .itemRequestMessageParserInterface import ItemRequestMessageParserInterface
from ..models.chatterItemType import ChatterItemType
from ...misc import utils as utils


class ItemRequestMessageParser(ItemRequestMessageParserInterface):

    def __init__(
        self,
        chatterInventoryMapper: ChatterInventoryMapperInterface,
    ):
        if not isinstance(chatterInventoryMapper, ChatterInventoryMapperInterface):
            raise TypeError(f'chatterInventoryMapper argument is malformed: \"{chatterInventoryMapper}\"')

        self.__chatterInventoryMapper: Final[ChatterInventoryMapperInterface] = chatterInventoryMapper

        # meant to match various item type style commands: !airstrike, !grenade, etc
        self.__itemTypeCommandRegEx: Final[Pattern] = re.compile(r'^\s*!\s*([\w_-]+)\b', re.IGNORECASE)

        # meant to match: !open
        self.__openCommandRegEx: Final[Pattern] = re.compile(r'^\s*!\s*open\b$', re.IGNORECASE)

        # meant to match: !open grenade, !open airstrike, etc
        self.__openCommandOneWordRegEx: Final[Pattern] = re.compile(r'^\s*(?:!\s*open\s+)?([\w_-]+)\b', re.IGNORECASE)

        # meant to match: !open air strike, !use banana peel, etc
        self.__openCommandTwoWordsRegEx: Final[Pattern] = re.compile(r'^\s*(?:!\s*open\s+)?([\w_-]+\s+[\w_-]+)\b', re.IGNORECASE)

        # meant to match: !use grenade, !use airstrike, etc
        self.__useCommandOneWordRegEx: Final[Pattern] = re.compile(r'^\s*(?:!\s*use\s+)?([\w_-]+)\b', re.IGNORECASE)

        # meant to match: !use air strike, !use banana peel, etc
        self.__useCommandTwoWordsRegEx: Final[Pattern] = re.compile(r'^\s*(?:!\s*use\s+)?([\w_-]+\s+[\w_-]+)\b', re.IGNORECASE)

    async def parse(
        self,
        chatMessage: str | Any | None,
    ) -> ItemRequestMessageParserInterface.Result | None:
        if not utils.isValidStr(chatMessage):
            return None

        chatMessage = utils.cleanStr(chatMessage)
        if not utils.isValidStr(chatMessage):
            return None

        match = self.__itemTypeCommandRegEx.match(chatMessage)
        result = await self.__parseMatch(match = match, chatMessage = chatMessage)
        if result is not None:
            return result

        match = self.__useCommandTwoWordsRegEx.match(chatMessage)
        result = await self.__parseMatch(match = match, chatMessage = chatMessage)
        if result is not None:
            return result

        match = self.__useCommandOneWordRegEx.match(chatMessage)
        result = await self.__parseMatch(match = match, chatMessage = chatMessage)
        if result is not None:
            return result

        match = self.__openCommandTwoWordsRegEx.match(chatMessage)
        result = await self.__parseMatch(match = match, chatMessage = chatMessage)
        if result is not None:
            return result

        match = self.__openCommandOneWordRegEx.match(chatMessage)
        result = await self.__parseMatch(match = match, chatMessage = chatMessage)
        if result is not None:
            return result

        wildcardMatch = self.__openCommandRegEx.fullmatch(chatMessage)
        if wildcardMatch is not None:
            return ItemRequestMessageParserInterface.Result(
                itemType = ChatterItemType.GASHAPON,
                argument = None,
                originalChatMessage = chatMessage,
            )

        return None

    async def __parseMatch(
        self,
        match: Match[str] | None,
        chatMessage: str,
    ) -> ItemRequestMessageParserInterface.Result | None:
        if match is None:
            return None

        itemType = await self.__chatterInventoryMapper.parseItemType(match.group(1))
        if itemType is None:
            return None

        argument: str | None = None
        if utils.isValidStr(utils.cleanStr(chatMessage[match.end(1):])):
            argument = utils.cleanStr(chatMessage[match.end(1):])

        return ItemRequestMessageParserInterface.Result(
            itemType = itemType,
            argument = argument,
            originalChatMessage = chatMessage,
        )
