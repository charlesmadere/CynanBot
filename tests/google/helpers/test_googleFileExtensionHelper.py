from typing import Final

import pytest

from src.google.exceptions import GoogleVoiceAudioEncodingHasNoFileExtensionException
from src.google.helpers.googleFileExtensionHelper import GoogleFileExtensionHelper
from src.google.helpers.googleFileExtensionHelperInterface import GoogleFileExtensionHelperInterface
from src.google.models.googleVoiceAudioEncoding import GoogleVoiceAudioEncoding


class TestGoogleFileExtensionHelper:

    fileExtensionHelper: Final[GoogleFileExtensionHelperInterface] = GoogleFileExtensionHelper()

    @pytest.mark.asyncio
    async def test_getFileExtension_withAlaw(self):
        result: str | None = None

        with pytest.raises(GoogleVoiceAudioEncodingHasNoFileExtensionException):
            result = await self.fileExtensionHelper.getFileExtension(GoogleVoiceAudioEncoding.ALAW)

        assert result is None

    @pytest.mark.asyncio
    async def test_getFileExtension_withAll(self):
        fileExtensions: list[str] = list()
        exceptions: list[GoogleVoiceAudioEncodingHasNoFileExtensionException] = list()

        for audioEncoding in GoogleVoiceAudioEncoding:
            try:
                fileExtension = await self.fileExtensionHelper.getFileExtension(audioEncoding)
                fileExtensions.append(fileExtension)
            except GoogleVoiceAudioEncodingHasNoFileExtensionException as e:
                exceptions.append(e)

        assert len(fileExtensions) == 2
        assert len(exceptions) == 4

        mp3FileExtension = await self.fileExtensionHelper.getFileExtension(GoogleVoiceAudioEncoding.MP3)
        assert mp3FileExtension in fileExtensions

        oggFileExtension = await self.fileExtensionHelper.getFileExtension(GoogleVoiceAudioEncoding.OGG_OPUS)
        assert oggFileExtension in fileExtensions

        for exception in exceptions:
            assert isinstance(exception, GoogleVoiceAudioEncodingHasNoFileExtensionException)

    @pytest.mark.asyncio
    async def test_getFileExtension_withLinear16(self):
        result: str | None = None

        with pytest.raises(GoogleVoiceAudioEncodingHasNoFileExtensionException):
            result = await self.fileExtensionHelper.getFileExtension(GoogleVoiceAudioEncoding.LINEAR_16)

        assert result is None

    @pytest.mark.asyncio
    async def test_getFileExtension_withMp3(self):
        result = await self.fileExtensionHelper.getFileExtension(GoogleVoiceAudioEncoding.MP3)
        assert result == 'mp3'

    @pytest.mark.asyncio
    async def test_getFileExtension_withMulaw(self):
        result: str | None = None

        with pytest.raises(GoogleVoiceAudioEncodingHasNoFileExtensionException):
            result = await self.fileExtensionHelper.getFileExtension(GoogleVoiceAudioEncoding.MULAW)

        assert result is None

    @pytest.mark.asyncio
    async def test_getFileExtension_withOggOpus(self):
        result = await self.fileExtensionHelper.getFileExtension(GoogleVoiceAudioEncoding.OGG_OPUS)
        assert result == 'ogg'

    @pytest.mark.asyncio
    async def test_getFileExtension_withUnspecified(self):
        result: str | None = None

        with pytest.raises(GoogleVoiceAudioEncodingHasNoFileExtensionException):
            result = await self.fileExtensionHelper.getFileExtension(GoogleVoiceAudioEncoding.UNSPECIFIED)

        assert result is None

    def test_sanity(self):
        assert self.fileExtensionHelper is not None
        assert isinstance(self.fileExtensionHelper, GoogleFileExtensionHelper)
        assert isinstance(self.fileExtensionHelper, GoogleFileExtensionHelperInterface)
