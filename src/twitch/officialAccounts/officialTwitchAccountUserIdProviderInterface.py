from abc import ABC, abstractmethod


class OfficialTwitchAccountUserIdProviderInterface(ABC):

    @abstractmethod
    async def getAllUserIds(self) -> frozenset[str]:
        pass

    @abstractmethod
    async def getBeeblyBoopBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getBlerpUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getBoatWaifuUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getCynanBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getCynanBotTtsUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getDisappointBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getFossaBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getFrostyToolsDotComUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getFuntoonUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getGigaScamBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getGuwuBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getKazekiiBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getKiawaBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getKofiStreamBot(self) -> str | None:
        pass

    @abstractmethod
    async def getMandooBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getMarvelRivalsUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getMinecraftUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getMoobotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getNightbotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getOathyBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getPokemonCommunityGameUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getPuptimeUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getSeryBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getSoundAlertsUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getSteineBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getStreamElementsUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getStreamLabsUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getStreamStickersUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getTangiaBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getTeaTalkUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getTheBinchBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getTheCatComputerUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getTheRunBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getTwitchAccountUserId(self) -> str:
        pass

    @abstractmethod
    async def getTwitchAnonymousGifterUserId(self) -> str:
        pass

    @abstractmethod
    async def getValorantUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getWizeBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getZeldoBotUserId(self) -> str | None:
        pass

    @abstractmethod
    async def getZoiiBotUserId(self) -> str | None:
        pass
