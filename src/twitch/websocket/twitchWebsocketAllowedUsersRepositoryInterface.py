from abc import ABC, abstractmethod
from typing import Collection

from .twitchWebsocketUser import TwitchWebsocketUser


class TwitchWebsocketAllowedUsersRepositoryInterface(ABC):

    @abstractmethod
    async def getUsers(self) -> Collection[TwitchWebsocketUser]:
        pass
