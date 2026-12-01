from abc import ABC, abstractmethod

from ..models.googleVoicePreset import GoogleVoicePreset
from ...language.languageEntry import LanguageEntry


class GoogleTtsVoicesHelperInterface(ABC):

    @abstractmethod
    async def getChirp3VoicesForLanguage(
        self,
        languageEntry: LanguageEntry,
    ) -> frozenset[GoogleVoicePreset]:
        pass

    @abstractmethod
    async def getEnglishVoice(self) -> GoogleVoicePreset:
        pass

    @abstractmethod
    async def getJapaneseVoice(self) -> GoogleVoicePreset:
        pass

    @abstractmethod
    async def getVoiceForLanguage(
        self,
        languageEntry: LanguageEntry,
    ) -> GoogleVoicePreset | None:
        pass

    @abstractmethod
    async def getVoicesForLanguage(
        self,
        languageEntry: LanguageEntry,
    ) -> frozenset[GoogleVoicePreset]:
        pass
