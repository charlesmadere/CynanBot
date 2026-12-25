from typing import Any, Final

from .microsoftSamMessageCleanerInterface import MicrosoftSamMessageCleanerInterface
from ..misc import utils as utils
from ..tts.settings.ttsSettingsInterface import TtsSettingsInterface


class MicrosoftSamMessageCleaner(MicrosoftSamMessageCleanerInterface):

    def __init__(
        self,
        ttsSettings: TtsSettingsInterface,
    ):
        if not isinstance(ttsSettings, TtsSettingsInterface):
            raise TypeError(f'ttsSettings argument is malformed: \"{ttsSettings}\"')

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

        return message
