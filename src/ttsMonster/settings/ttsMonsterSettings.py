from typing import Any, Final

from frozendict import frozendict

from .ttsMonsterSettingsInterface import TtsMonsterSettingsInterface
from ..mapper.ttsMonsterPrivateApiJsonMapperInterface import TtsMonsterPrivateApiJsonMapperInterface
from ..models.ttsMonsterDonationPrefixConfig import TtsMonsterDonationPrefixConfig
from ..models.ttsMonsterVoice import TtsMonsterVoice
from ...misc import utils as utils
from ...storage.jsonReaderInterface import JsonReaderInterface


class TtsMonsterSettings(TtsMonsterSettingsInterface):

    def __init__(
        self,
        settingsJsonReader: JsonReaderInterface,
        ttsMonsterPrivateApiJsonMapper: TtsMonsterPrivateApiJsonMapperInterface,
        defaultVoiceVolumes: frozendict[TtsMonsterVoice, int | None] = frozendict({
            TtsMonsterVoice.GLADOS: 36,
            TtsMonsterVoice.JAZZ: 28,
            TtsMonsterVoice.NARRATOR: 42,
            TtsMonsterVoice.PIRATE: 54,
            TtsMonsterVoice.SPONGEBOB: 36,
            TtsMonsterVoice.SHADOW: 36,
        }),
        defaultVoiceVolume: int | None = 62,
        defaultDonationPrefixConfig: TtsMonsterDonationPrefixConfig = TtsMonsterDonationPrefixConfig.IF_MESSAGE_IS_BLANK,
        defaultVoice: TtsMonsterVoice = TtsMonsterVoice.BRIAN,
    ):
        if not isinstance(settingsJsonReader, JsonReaderInterface):
            raise TypeError(f'settingsJsonReader argument is malformed: \"{settingsJsonReader}\"')
        elif not isinstance(ttsMonsterPrivateApiJsonMapper, TtsMonsterPrivateApiJsonMapperInterface):
            raise TypeError(f'ttsMonsterPrivateApiJsonMapper argument is malformed: \"{ttsMonsterPrivateApiJsonMapper}\"')
        elif not isinstance(defaultVoiceVolumes, frozendict):
            raise TypeError(f'defaultVoiceVolumes argument is malformed: \"{defaultVoiceVolumes}\"')
        elif defaultVoiceVolume is not None and not utils.isValidInt(defaultVoiceVolume):
            raise TypeError(f'defaultVoiceVolume argument is malformed: \"{defaultVoiceVolume}\"')
        elif defaultVoiceVolume is not None and (defaultVoiceVolume < 1 or defaultVoiceVolume > 100):
            raise ValueError(f'defaultVoiceVolume argument is out of range: {defaultVoiceVolume}')
        elif not isinstance(defaultDonationPrefixConfig, TtsMonsterDonationPrefixConfig):
            raise TypeError(f'defaultDonationPrefixConfig argument is malformed: \"{defaultDonationPrefixConfig}\"')
        elif not isinstance(defaultVoice, TtsMonsterVoice):
            raise TypeError(f'defaultVoice argument is malformed: \"{defaultVoice}\"')

        self.__settingsJsonReader: Final[JsonReaderInterface] = settingsJsonReader
        self.__ttsMonsterPrivateApiJsonMapper: Final[TtsMonsterPrivateApiJsonMapperInterface] = ttsMonsterPrivateApiJsonMapper
        self.__defaultVoiceVolumes: Final[frozendict[TtsMonsterVoice, int | None]] = defaultVoiceVolumes
        self.__defaultVoiceVolume: Final[int | None] = defaultVoiceVolume
        self.__defaultDonationPrefixConfig: Final[TtsMonsterDonationPrefixConfig] = defaultDonationPrefixConfig
        self.__defaultVoice: Final[TtsMonsterVoice] = defaultVoice

        self.__cache: dict[str, Any] | None = None

    async def clearCaches(self):
        self.__cache = None

    async def getDefaultVoice(self) -> TtsMonsterVoice:
        jsonContents = await self.__readJson()

        defaultVoiceString = utils.getStrFromDict(
            d = jsonContents,
            key = 'default_voice',
            fallback = await self.__ttsMonsterPrivateApiJsonMapper.serializeVoice(
                voice = self.__defaultVoice,
            ),
        )

        return await self.__ttsMonsterPrivateApiJsonMapper.requireVoice(
            string = defaultVoiceString,
        )

    async def getDefaultVoiceVolume(self) -> int | None:
        jsonContents = await self.__readJson()

        return utils.getIntFromDict(
            d = jsonContents,
            key = 'default_voice_volume',
            fallback = self.__defaultVoiceVolume,
        )

    async def getDonationPrefixConfig(self) -> TtsMonsterDonationPrefixConfig:
        jsonContents = await self.__readJson()

        donationPrefixConfigString = utils.getStrFromDict(
            d = jsonContents,
            key = 'donation_prefix_config',
            fallback = await self.__ttsMonsterPrivateApiJsonMapper.serializeDonationPrefixConfig(
                donationPrefixConfig = self.__defaultDonationPrefixConfig,
            ),
        )

        return await self.__ttsMonsterPrivateApiJsonMapper.requireDonationPrefixConfig(
            string = donationPrefixConfigString,
        )

    async def getFileExtension(self) -> str:
        jsonContents = await self.__readJson()

        return utils.getStrFromDict(
            d = jsonContents,
            key = 'file_extension',
            fallback = 'wav',
        )

    async def getVoiceVolumes(self) -> frozendict[TtsMonsterVoice, int | None]:
        voiceToVolume: dict[TtsMonsterVoice, int | None] = dict()
        defaultVoiceVolume = await self.getDefaultVoiceVolume()

        for voice in TtsMonsterVoice:
            voiceToVolume[voice] = defaultVoiceVolume

        for voice, volume in self.__defaultVoiceVolumes.items():
            voiceToVolume[voice] = volume

        jsonContents = await self.__readJson()
        rawVoiceToVolume: dict[str, int | None] | None = jsonContents.get('voice_volumes', None)

        if rawVoiceToVolume is not None and len(rawVoiceToVolume) >= 1:
            for voiceString, volume in rawVoiceToVolume.items():
                voice = await self.__ttsMonsterPrivateApiJsonMapper.requireVoice(
                    string = voiceString,
                )

                voiceToVolume[voice] = volume

        return frozendict(voiceToVolume)

    async def __readJson(self) -> dict[str, Any]:
        if self.__cache is not None:
            return self.__cache

        jsonContents: dict[str, Any] | None

        if await self.__settingsJsonReader.fileExistsAsync():
            jsonContents = await self.__settingsJsonReader.readJsonAsync()
        else:
            jsonContents = dict()

        if not isinstance(jsonContents, dict):
            raise IOError(f'Error reading from TTS Monster settings file: {self.__settingsJsonReader}')

        self.__cache = jsonContents
        return jsonContents
