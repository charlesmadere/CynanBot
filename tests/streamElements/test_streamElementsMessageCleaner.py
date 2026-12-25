from typing import Final

import pytest

from src.storage.jsonStaticReader import JsonStaticReader
from src.streamElements.streamElementsMessageCleaner import StreamElementsMessageCleaner
from src.streamElements.streamElementsMessageCleanerInterface import StreamElementsMessageCleanerInterface
from src.timber.timberInterface import TimberInterface
from src.timber.timberStub import TimberStub
from src.tts.jsonMapper.ttsJsonMapper import TtsJsonMapper
from src.tts.jsonMapper.ttsJsonMapperInterface import TtsJsonMapperInterface
from src.tts.settings.ttsSettings import TtsSettings
from src.tts.settings.ttsSettingsInterface import TtsSettingsInterface


class TestStreamElementsMessageCleaner:

    timber: Final[TimberInterface] = TimberStub()

    ttsJsonMapper: Final[TtsJsonMapperInterface] = TtsJsonMapper(
        timber = timber,
    )

    ttsSettings: Final[TtsSettingsInterface] = TtsSettings(
        settingsJsonReader = JsonStaticReader(dict()),
        ttsJsonMapper = ttsJsonMapper,
    )

    cleaner: Final[StreamElementsMessageCleanerInterface] = StreamElementsMessageCleaner(
        ttsSettings = ttsSettings,
    )

    @pytest.mark.asyncio
    async def test_clean_withEmptyString(self):
        result = await self.cleaner.clean('')
        assert result is None

    @pytest.mark.asyncio
    async def test_clean_withNone(self):
        result = await self.cleaner.clean(None)
        assert result is None

    @pytest.mark.asyncio
    async def test_clean_withSimpleMessage(self):
        result = await self.cleaner.clean('Hello, World')
        assert result == 'Hello, World'

    @pytest.mark.asyncio
    async def test_clean_withSimpleMessageAndLotsOfWhitespace(self):
        result = await self.cleaner.clean('   \n  Hello,     World!\n \n')
        assert result == 'Hello, World!'

    @pytest.mark.asyncio
    async def test_clean_withVoiceMessage(self):
        result = await self.cleaner.clean('brian: test')
        assert result == 'brian: test'

    @pytest.mark.asyncio
    async def test_clean_withWhitespaceString(self):
        result = await self.cleaner.clean(' ')
        assert result is None

    def test_sanity(self):
        assert self.cleaner is not None
        assert isinstance(self.cleaner, StreamElementsMessageCleaner)
        assert isinstance(self.cleaner, StreamElementsMessageCleanerInterface)
