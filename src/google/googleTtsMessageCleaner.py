from typing import Any, Final

import emoji

from .googleTtsMessageCleanerInterface import GoogleTtsMessageCleanerInterface
from .settings.googleSettingsInterface import GoogleSettingsInterface
from ..misc import utils as utils
from ..tts.settings.ttsSettingsInterface import TtsSettingsInterface


class GoogleTtsMessageCleaner(GoogleTtsMessageCleanerInterface):

    def __init__(
        self,
        googleSettings: GoogleSettingsInterface,
        ttsSettings: TtsSettingsInterface,
    ):
        if not isinstance(googleSettings, GoogleSettingsInterface):
            raise TypeError(f'googleSettings argument is malformed: \"{googleSettings}\"')
        elif not isinstance(ttsSettings, TtsSettingsInterface):
            raise TypeError(f'ttsSettings argument is malformed: \"{ttsSettings}\"')

        self.__googleSettings: Final[GoogleSettingsInterface] = googleSettings
        self.__ttsSettings: Final[TtsSettingsInterface] = ttsSettings

    async def clean(self, message: str | Any | None) -> str | None:
        if not utils.isValidStr(message):
            return None

        message = utils.cleanStr(message)

        # this shouldn't be necessary but Python sux at type checking
        if not utils.isValidStr(message):
            return None

        maximumMessageSize = await self.__ttsSettings.getMaximumMessageSize()

        if len(message) > maximumMessageSize:
            message = message[0:maximumMessageSize].strip()

        # this shouldn't be necessary but Python sux at type checking
        if not utils.isValidStr(message):
            return None

        message = await self.__limitEmojiSequences(message)

        # this shouldn't be necessary but Python sux at type checking
        if not utils.isValidStr(message):
            return None

        return message

    async def __limitEmojiSequences(
        self,
        message: str | None,
    ) -> str | None:
        if not utils.isValidStr(message):
            return None

        emojisList = emoji.emoji_list(message)

        if emojisList is None or len(emojisList) == 0:
            return message

        maxConsecutiveEmojis = await self.__googleSettings.getMaxConsecutiveEmojis()

        result: list[str] = list()
        lastEnd = 0
        consecutiveCount = 0

        for e in emojisList:
            start = e['match_start']
            end = e['match_end']

            betweenText = message[lastEnd:start]

            if betweenText.strip():
                consecutiveCount = 0

            result.append(betweenText)

            consecutiveCount += 1
            if consecutiveCount <= maxConsecutiveEmojis:
                result.append(e['emoji'])

            lastEnd = end

        result.append(message[lastEnd:])
        return utils.cleanStr(''.join(result))
