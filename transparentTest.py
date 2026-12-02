import asyncio
from asyncio import AbstractEventLoop
from typing import Final

from src.language.languagesRepository import LanguagesRepository
from src.language.languagesRepositoryInterface import LanguagesRepositoryInterface
from src.location.timeZoneRepository import TimeZoneRepository
from src.location.timeZoneRepositoryInterface import TimeZoneRepositoryInterface
from src.misc.randomUtils import RandomUtils
from src.misc.randomUtilsInterface import RandomUtilsInterface
from src.network.aioHttp.aioHttpClientProvider import AioHttpClientProvider
from src.network.aioHttp.aioHttpCookieJarProvider import AioHttpCookieJarProvider
from src.network.networkClientProvider import NetworkClientProvider
from src.timber.timberInterface import TimberInterface
from src.timber.timberStub import TimberStub
from src.transparent.transparentApiService import TransparentApiService
from src.transparent.transparentApiServiceInterface import TransparentApiServiceInterface
from src.transparent.transparentXmlMapper import TransparentXmlMapper
from src.transparent.transparentXmlMapperInterface import TransparentXmlMapperInterface

eventLoop: Final[AbstractEventLoop] = asyncio.new_event_loop()
asyncio.set_event_loop(eventLoop)

timber: Final[TimberInterface] = TimberStub()

randomUtils: Final[RandomUtilsInterface] = RandomUtils()

languagesRepository: Final[LanguagesRepositoryInterface] = LanguagesRepository(
    randomUtils = randomUtils,
)

timeZoneRepository: TimeZoneRepositoryInterface = TimeZoneRepository()

transparentXmlMapper: TransparentXmlMapperInterface = TransparentXmlMapper(
    timeZoneRepository = timeZoneRepository
)

aioHttpCookieJarProvider = AioHttpCookieJarProvider(
    eventLoop = eventLoop
)

networkClientProvider: NetworkClientProvider = AioHttpClientProvider(
    eventLoop = eventLoop,
    cookieJarProvider = aioHttpCookieJarProvider,
    timber = timber
)

transparentApiService: TransparentApiServiceInterface = TransparentApiService(
    networkClientProvider = networkClientProvider,
    timber = timber,
    transparentXmlMapper = transparentXmlMapper
)

async def main():
    pass

    targetLanguage = await languagesRepository.requireLanguageForCommand('spanish')

    response = await transparentApiService.fetchWordOfTheDay(
        targetLanguage = targetLanguage
    )

    print(response)


eventLoop.run_until_complete(main())
