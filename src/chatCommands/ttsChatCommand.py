import random
import re
import traceback
from dataclasses import dataclass
from typing import Collection, Final, Pattern

from .absChatCommand import AbsChatCommand
from .chatCommandResult import ChatCommandResult
from ..misc import utils as utils
from ..misc.administratorProviderInterface import AdministratorProviderInterface
from ..streamAlertsManager.streamAlert import StreamAlert
from ..streamAlertsManager.streamAlertsManagerInterface import StreamAlertsManagerInterface
from ..timber.timberInterface import TimberInterface
from ..tts.jsonMapper.ttsJsonMapperInterface import TtsJsonMapperInterface
from ..tts.models.ttsEvent import TtsEvent
from ..tts.models.ttsProvider import TtsProvider
from ..tts.models.ttsProviderOverridableStatus import TtsProviderOverridableStatus
from ..twitch.channelEditors.twitchChannelEditorsRepositoryInterface import TwitchChannelEditorsRepositoryInterface
from ..twitch.chatMessenger.twitchChatMessengerInterface import TwitchChatMessengerInterface
from ..twitch.localModels.twitchChatMessage import TwitchChatMessage
from ..users.userInterface import UserInterface


class TtsChatCommand(AbsChatCommand):

    class EmptyTtsMessageException(Exception):

        def __init__(self, message: str):
            super().__init__(message)

    @dataclass(frozen = True, slots = True)
    class ParsedTtsMessage:
        messageText: str
        ttsProvider: TtsProvider

    def __init__(
        self,
        administratorProvider: AdministratorProviderInterface,
        streamAlertsManager: StreamAlertsManagerInterface,
        timber: TimberInterface,
        ttsJsonMapper: TtsJsonMapperInterface,
        twitchChannelEditorsRepository: TwitchChannelEditorsRepositoryInterface,
        twitchChatMessenger: TwitchChatMessengerInterface,
    ):
        if not isinstance(administratorProvider, AdministratorProviderInterface):
            raise TypeError(f'administratorProvider argument is malformed: \"{administratorProvider}\"')
        elif not isinstance(streamAlertsManager, StreamAlertsManagerInterface):
            raise TypeError(f'streamAlertsManager argument is malformed: \"{streamAlertsManager}\"')
        elif not isinstance(timber, TimberInterface):
            raise TypeError(f'timber argument is malformed: \"{timber}\"')
        elif not isinstance(ttsJsonMapper, TtsJsonMapperInterface):
            raise TypeError(f'ttsJsonMapper argument is malformed: \"{ttsJsonMapper}\"')
        elif not isinstance(twitchChannelEditorsRepository, TwitchChannelEditorsRepositoryInterface):
            raise TypeError(f'twitchChannelEditorsRepository argument is malformed: \"{twitchChannelEditorsRepository}\"')
        elif not isinstance(twitchChatMessenger, TwitchChatMessengerInterface):
            raise TypeError(f'twitchChatMessenger argument is malformed: \"{twitchChatMessenger}\"')

        self.__administratorProvider: Final[AdministratorProviderInterface] = administratorProvider
        self.__streamAlertsManager: Final[StreamAlertsManagerInterface] = streamAlertsManager
        self.__timber: Final[TimberInterface] = timber
        self.__ttsJsonMapper: Final[TtsJsonMapperInterface] = ttsJsonMapper
        self.__twitchChannelEditorsRepository: Final[TwitchChannelEditorsRepositoryInterface] = twitchChannelEditorsRepository
        self.__twitchChatMessenger: Final[TwitchChatMessengerInterface] = twitchChatMessenger

        self.__commandPatterns: Final[Collection[Pattern]] = frozenset({
            re.compile(r'^\s*!text(?:\s+|_|-)?to(?:\s+|_|-)?speech\b', re.IGNORECASE),
            re.compile(r'^\s*!tts\b', re.IGNORECASE),
        })

        self.__ttsProviderRegEx: Final[Pattern] = re.compile(r'^--?(\w[\w\-_]*)$', re.IGNORECASE)

    @property
    def commandName(self) -> str:
        return 'TtsChatCommand'

    @property
    def commandPatterns(self) -> Collection[Pattern]:
        return self.__commandPatterns

    async def __displayTtsCheerAmounts(self, chatMessage: TwitchChatMessage):
        cheerAmountStrings = await self.__getTtsCheerAmountStrings(chatMessage.twitchUser)

        if len(cheerAmountStrings) == 0:
            self.__twitchChatMessenger.send(
                text = f'ⓘ TTS cheers have not been set up for this channel',
                twitchChannelId = chatMessage.twitchChannelId,
                replyMessageId = chatMessage.twitchChatMessageId,
            )
        else:
            cheerAmountString = ', '.join(cheerAmountStrings)

            self.__twitchChatMessenger.send(
                text = f'ⓘ TTS cheer information — {cheerAmountString}',
                twitchChannelId = chatMessage.twitchChannelId,
                replyMessageId = chatMessage.twitchChatMessageId,
            )

    async def __getTtsCheerAmountStrings(self, user: UserInterface) -> list[str]:
        ttsBoosterPacks = user.ttsBoosterPacks
        strings: list[str] = list()

        if ttsBoosterPacks is None or len(ttsBoosterPacks) == 0:
            return strings

        for ttsBoosterPack in ttsBoosterPacks:
            if not ttsBoosterPack.isEnabled:
                continue

            bitsString: str

            if ttsBoosterPack.cheerAmount == 1:
                bitsString = 'bit'
            else:
                bitsString = 'bits'

            string = f'{ttsBoosterPack.cheerAmountStr} {bitsString} or more for {ttsBoosterPack.ttsProvider.humanName}'
            strings.append(string)

        return strings

    async def __getTtsProviderStrings(self) -> list[str]:
        strings: list[str] = list()

        for ttsProvider in TtsProvider:
            strings.append(await self.__ttsJsonMapper.asyncSerializeProvider(ttsProvider))

        strings.sort(key = lambda ttsProvider: ttsProvider.casefold())
        return strings

    async def handleChatCommand(self, chatMessage: TwitchChatMessage) -> ChatCommandResult:
        if not chatMessage.twitchUser.isTtsEnabled:
            return ChatCommandResult.IGNORED
        elif not await self.__hasPermissions(chatMessage):
            await self.__displayTtsCheerAmounts(chatMessage)
            self.__timber.log(self.commandName, f'Consumed ({chatMessage=})')
            return ChatCommandResult.CONSUMED

        splits = utils.getCleanedSplits(chatMessage.text)
        if len(splits) < 2:
            await self.__displayTtsCheerAmounts(chatMessage)
            return ChatCommandResult.CONSUMED

        messageText = ' '.join(splits[1:])
        if not utils.isValidStr(messageText):
            await self.__displayTtsCheerAmounts(chatMessage)
            return ChatCommandResult.CONSUMED

        try:
            parsedTtsMessage = await self.__parseTtsMessage(
                messageText = messageText,
                chatMessage = chatMessage,
            )
        except TtsChatCommand.EmptyTtsMessageException as e:
            self.__timber.log(self.commandName, f'The given TTS message is empty ({messageText=}) ({chatMessage=})', e, traceback.format_exc())

            self.__twitchChatMessenger.send(
                text = f'⚠ You can\'t send a blank TTS message',
                twitchChannelId = chatMessage.twitchChannelId,
                replyMessageId = chatMessage.twitchChatMessageId,
            )

            return ChatCommandResult.CONSUMED
        except ValueError as e:
            self.__timber.log(self.commandName, f'Failed to determine TTS provider ({messageText=}) ({chatMessage=})', e, traceback.format_exc())

            ttsProviderStrings = await self.__getTtsProviderStrings()
            ttsProviderString = ', '.join(ttsProviderStrings)

            self.__twitchChatMessenger.send(
                text = f'⚠ TTS provider argument is malformed! Available TTS provider(s): {ttsProviderString}. Example: !tts --{random.choice(ttsProviderStrings)} Hello, World!',
                twitchChannelId = chatMessage.twitchChannelId,
                replyMessageId = chatMessage.twitchChatMessageId,
            )

            return ChatCommandResult.CONSUMED

        self.__streamAlertsManager.submitAlert(StreamAlert(
            soundAlert = None,
            twitchChannel = chatMessage.twitchChannel,
            twitchChannelId = chatMessage.twitchChannelId,
            ttsEvent = TtsEvent(
                message = parsedTtsMessage.messageText,
                twitchChannel = chatMessage.twitchChannel,
                twitchChannelId = chatMessage.twitchChannelId,
                userId = chatMessage.chatterUserId,
                userLogin = chatMessage.chatterUserLogin,
                userName = chatMessage.chatterUserName,
                donation = None,
                provider = parsedTtsMessage.ttsProvider,
                providerOverridableStatus = TtsProviderOverridableStatus.THIS_EVENT_DISABLED,
                raidInfo = None,
            ),
        ))

        self.__twitchChatMessenger.send(
            text = f'ⓘ Submitted TTS message using {parsedTtsMessage.ttsProvider.humanName}…',
            twitchChannelId = chatMessage.twitchChannelId,
            replyMessageId = chatMessage.twitchChatMessageId,
        )

        self.__timber.log(self.commandName, f'Consumed ({parsedTtsMessage=}) ({chatMessage=})')
        return ChatCommandResult.CONSUMED

    async def __hasPermissions(self, chatMessage: TwitchChatMessage) -> bool:
        isStreamer = chatMessage.chatterUserId == chatMessage.twitchChannelId

        isAdministrator = chatMessage.chatterUserId == await self.__administratorProvider.getAdministratorUserId()

        isEditor = await self.__twitchChannelEditorsRepository.isEditor(
            chatterUserId = chatMessage.chatterUserId,
            twitchChannelId = chatMessage.twitchChannelId,
        )

        return isStreamer or isAdministrator or isEditor

    async def __parseTtsMessage(
        self,
        messageText: str,
        chatMessage: TwitchChatMessage,
    ) -> ParsedTtsMessage:
        ttsProviderMatch = self.__ttsProviderRegEx.fullmatch(messageText.split()[0])

        if ttsProviderMatch is None:
            return TtsChatCommand.ParsedTtsMessage(
                messageText = messageText,
                ttsProvider = chatMessage.twitchUser.defaultTtsProvider,
            )

        ttsProvider = await self.__ttsJsonMapper.asyncRequireProvider(
            ttsProvider = ttsProviderMatch.group(1),
        )

        parsedMessageText = messageText[ttsProviderMatch.end():].strip()

        if not utils.isValidStr(parsedMessageText):
            raise TtsChatCommand.EmptyTtsMessageException(f'The parsed TTS message is empty ({parsedMessageText=}) ({ttsProvider=}) ({messageText=})')

        return TtsChatCommand.ParsedTtsMessage(
            messageText = parsedMessageText,
            ttsProvider = ttsProvider,
        )
