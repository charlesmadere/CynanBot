from typing import Any, Final

from .googleSettingsRepositoryInterface import GoogleSettingsRepositoryInterface
from ..jsonMapper.googleJsonMapperInterface import GoogleJsonMapperInterface
from ..models.googleVoiceAudioEncoding import GoogleVoiceAudioEncoding
from ...misc import utils as utils
from ...storage.jsonReaderInterface import JsonReaderInterface


class GoogleSettingsRepository(GoogleSettingsRepositoryInterface):

    def __init__(
        self,
        googleJsonMapper: GoogleJsonMapperInterface,
        settingsJsonReader: JsonReaderInterface,
        defaultChirp3VoicesEnabled: bool = True,
        defaultVoiceAudioEncoding: GoogleVoiceAudioEncoding = GoogleVoiceAudioEncoding.MP3,
        defaultMaxConsecutiveEmojis: int = 8,
        defaultMediaPlayerVolume: int = 46,
    ):
        if not isinstance(googleJsonMapper, GoogleJsonMapperInterface):
            raise TypeError(f'googleJsonMapper argument is malformed: \"{googleJsonMapper}\"')
        elif not isinstance(settingsJsonReader, JsonReaderInterface):
            raise TypeError(f'settingsJsonReader argument is malformed: \"{settingsJsonReader}\"')
        elif not isinstance(defaultVoiceAudioEncoding, GoogleVoiceAudioEncoding):
            raise TypeError(f'defaultVoiceAudioEncoding argument is malformed: \"{defaultVoiceAudioEncoding}\"')
        elif not utils.isValidBool(defaultChirp3VoicesEnabled):
            raise TypeError(f'defaultChirp3VoicesEnabled argument is malformed: \"{defaultChirp3VoicesEnabled}\"')
        elif not utils.isValidInt(defaultMaxConsecutiveEmojis):
            raise TypeError(f'defaultMaxConsecutiveEmojis argument is malformed: \"{defaultMaxConsecutiveEmojis}\"')
        elif defaultMaxConsecutiveEmojis < 3 or defaultMaxConsecutiveEmojis > utils.getIntMaxSafeSize():
            raise ValueError(f'defaultMaxConsecutiveEmojis argument is out of bounds: {defaultMaxConsecutiveEmojis}')
        elif not utils.isValidInt(defaultMediaPlayerVolume):
            raise TypeError(f'defaultMediaPlayerVolume argument is malformed: \"{defaultMediaPlayerVolume}\"')
        elif defaultMediaPlayerVolume < 1 or defaultMediaPlayerVolume > 100:
            raise ValueError(f'defaultMediaPlayerVolume argument is out of bounds: {defaultMediaPlayerVolume}')

        self.__googleJsonMapper: Final[GoogleJsonMapperInterface] = googleJsonMapper
        self.__settingsJsonReader: Final[JsonReaderInterface] = settingsJsonReader
        self.__defaultChirp3VoicesEnabled: Final[bool] = defaultChirp3VoicesEnabled
        self.__defaultVoiceAudioEncoding: Final[GoogleVoiceAudioEncoding] = defaultVoiceAudioEncoding
        self.__defaultMaxConsecutiveEmojis: Final[int] = defaultMaxConsecutiveEmojis
        self.__defaultMediaPlayerVolume: Final[int] = defaultMediaPlayerVolume

        self.__cache: dict[str, Any] | None = None

    async def areChirp3VoicesEnabled(self) -> bool:
        jsonContents = await self.__readJson()

        return utils.getBoolFromDict(
            d = jsonContents,
            key = 'chirp3VoicesEnabled',
            fallback = self.__defaultChirp3VoicesEnabled,
        )

    async def clearCaches(self):
        self.__cache = None

    async def getMaxConsecutiveEmojis(self) -> int:
        jsonContents = await self.__readJson()

        return utils.getIntFromDict(
            d = jsonContents,
            key = 'maxConsecutiveEmojis',
            fallback = self.__defaultMaxConsecutiveEmojis,
        )

    async def getMediaPlayerVolume(self) -> int | None:
        jsonContents = await self.__readJson()

        return utils.getIntFromDict(
            d = jsonContents,
            key = 'mediaPlayerVolume',
            fallback = self.__defaultMediaPlayerVolume,
        )

    async def getVoiceAudioEncoding(self) -> GoogleVoiceAudioEncoding:
        jsonContents = await self.__readJson()

        defaultAudioEncoding = await self.__googleJsonMapper.serializeVoiceAudioEncoding(
            voiceAudioEncoding = self.__defaultVoiceAudioEncoding,
        )

        audioEncodingString = utils.getStrFromDict(
            d = jsonContents,
            key = 'googleVoiceAudioEncoding',
            fallback = defaultAudioEncoding,
        )

        return await self.__googleJsonMapper.requireVoiceAudioEncoding(
            jsonString = audioEncodingString
        )

    async def getVolumeGainDb(self) -> float | None:
        jsonContents = await self.__readJson()

        volumeGainDb: float | None = None
        if 'volumeGainDb' in jsonContents and utils.isValidNum(jsonContents.get('volumeGainDb')):
            volumeGainDb = utils.getFloatFromDict(jsonContents, 'volumeGainDb')

        return volumeGainDb

    async def __readJson(self) -> dict[str, Any]:
        if self.__cache is not None:
            return self.__cache

        jsonContents: dict[str, Any] | None

        if await self.__settingsJsonReader.fileExistsAsync():
            jsonContents = await self.__settingsJsonReader.readJsonAsync()
        else:
            jsonContents = dict()

        if not isinstance(jsonContents, dict):
            raise IOError(f'Error reading from Google settings file: {self.__settingsJsonReader}')

        self.__cache = jsonContents
        return jsonContents

    async def useDonationPrefix(self) -> bool:
        jsonContents = await self.__readJson()

        return utils.getBoolFromDict(
            d = jsonContents,
            key = 'useDonationPrefix',
            fallback = True,
        )
