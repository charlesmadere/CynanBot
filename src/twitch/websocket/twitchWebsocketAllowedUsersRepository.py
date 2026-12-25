from dataclasses import dataclass
from enum import Enum, auto
from typing import Collection, Final

from .twitchWebsocketAllowedUsersRepositoryInterface import TwitchWebsocketAllowedUsersRepositoryInterface
from .twitchWebsocketUser import TwitchWebsocketUser
from ..tokens.twitchTokensRepositoryInterface import TwitchTokensRepositoryInterface
from ..userIds.twitchUserIdsHelperInterface import TwitchUserIdsHelperInterface
from ...misc import utils as utils
from ...timber.timberInterface import TimberInterface
from ...users.usersRepositoryInterface import UsersRepositoryInterface


class TwitchWebsocketAllowedUsersRepository(TwitchWebsocketAllowedUsersRepositoryInterface):

    class DisabledUserReason(Enum):
        FAILED_FETCHING_USER_DATA = auto()
        IS_DISABLED = auto()
        NO_TWITCH_ACCESS_TOKEN = auto()

    @dataclass(frozen = True, slots = True)
    class DisabledUser:
        userHandle: str
        reason: TwitchWebsocketAllowedUsersRepository.DisabledUserReason

    def __init__(
        self,
        timber: TimberInterface,
        twitchTokensRepository: TwitchTokensRepositoryInterface,
        twitchUserIdsHelper: TwitchUserIdsHelperInterface,
        usersRepository: UsersRepositoryInterface
    ):
        if not isinstance(timber, TimberInterface):
            raise TypeError(f'timber argument is malformed: \"{timber}\"')
        elif not isinstance(twitchTokensRepository, TwitchTokensRepositoryInterface):
            raise TypeError(f'twitchTokensRepository argument is malformed: \"{twitchTokensRepository}\"')
        elif not isinstance(twitchUserIdsHelper, TwitchUserIdsHelperInterface):
            raise TypeError(f'twitchUserIdsHelper argument is malformed: \"{twitchUserIdsHelper}\"')
        elif not isinstance(usersRepository, UsersRepositoryInterface):
            raise TypeError(f'usersRepository argument is malformed: \"{usersRepository}\"')

        self.__timber: Final[TimberInterface] = timber
        self.__twitchTokensRepository: Final[TwitchTokensRepositoryInterface] = twitchTokensRepository
        self.__twitchUserIdsHelper: Final[TwitchUserIdsHelperInterface] = twitchUserIdsHelper
        self.__usersRepository: Final[UsersRepositoryInterface] = usersRepository

    async def getUsers(self) -> Collection[TwitchWebsocketUser]:
        allUsers = await self.__usersRepository.getUsersAsync()
        enabledUsers: set[TwitchWebsocketUser] = set()
        disabledUsers: set[TwitchWebsocketAllowedUsersRepository.DisabledUser] = set()

        for user in allUsers:
            if not user.isEnabled:
                disabledUsers.add(TwitchWebsocketAllowedUsersRepository.DisabledUser(
                    userHandle = user.handle,
                    reason = TwitchWebsocketAllowedUsersRepository.DisabledUserReason.IS_DISABLED,
                ))
                continue

            twitchAccessToken = await self.__twitchTokensRepository.getAccessToken(
                twitchChannel = user.handle,
            )

            if not utils.isValidStr(twitchAccessToken):
                disabledUsers.add(TwitchWebsocketAllowedUsersRepository.DisabledUser(
                    userHandle = user.handle,
                    reason = TwitchWebsocketAllowedUsersRepository.DisabledUserReason.NO_TWITCH_ACCESS_TOKEN,
                ))
                continue

            userData = await self.__twitchUserIdsHelper.getByLoginOrName(
                userLoginOrName = user.handle,
                twitchAccessToken = twitchAccessToken,
            )

            if userData is None:
                disabledUsers.add(TwitchWebsocketAllowedUsersRepository.DisabledUser(
                    userHandle = user.handle,
                    reason = TwitchWebsocketAllowedUsersRepository.DisabledUserReason.FAILED_FETCHING_USER_DATA,
                ))
                continue

            enabledUsers.add(TwitchWebsocketUser(
                userId = userData.userId,
                userLogin = userData.userLogin,
                userName = userData.userName,
            ))

        self.__timber.log('TwitchWebsocketAllowedUsersRepository', f'Finished building up Twitch websocket user(s) ({len(enabledUsers)=}) ({enabledUsers=}) ({len(disabledUsers)=}) ({disabledUsers=})')
        return frozenset(enabledUsers)
