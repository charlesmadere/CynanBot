from .googleFileExtensionHelperInterface import GoogleFileExtensionHelperInterface
from ..exceptions import GoogleVoiceAudioEncodingHasNoFileExtensionException
from ..models.googleVoiceAudioEncoding import GoogleVoiceAudioEncoding


class GoogleFileExtensionHelper(GoogleFileExtensionHelperInterface):

    async def getFileExtension(self, audioEncoding: GoogleVoiceAudioEncoding) -> str:
        if not isinstance(audioEncoding, GoogleVoiceAudioEncoding):
            raise TypeError(f'audioEncoding argument is malformed: \"{audioEncoding}\"')

        match audioEncoding:
            case GoogleVoiceAudioEncoding.MP3: return 'mp3'
            case GoogleVoiceAudioEncoding.OGG_OPUS: return 'ogg'
            case _: raise GoogleVoiceAudioEncodingHasNoFileExtensionException(f'The given audio encoding does not have a corresponding file extension ({audioEncoding=})')
