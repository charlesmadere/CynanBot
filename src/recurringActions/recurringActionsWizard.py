from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Final

from .actions.recurringActionType import RecurringActionType
from .recurringActionsWizardInterface import RecurringActionsWizardInterface
from .wizards.absWizard import AbsWizard
from .wizards.cuteness.cutenessWizard import CutenessWizard
from .wizards.superTrivia.superTriviaWizard import SuperTriviaWizard
from .wizards.weather.weatherWizard import WeatherWizard
from .wizards.wordOfTheDay.wordOfTheDayWizard import WordOfTheDayWizard
from ..location.timeZoneRepositoryInterface import TimeZoneRepositoryInterface
from ..misc import utils as utils
from ..timber.timberInterface import TimberInterface


class RecurringActionsWizard(RecurringActionsWizardInterface):

    @dataclass(frozen = True, slots = True)
    class WizardEntry:
        wizard: AbsWizard
        startDateTime: datetime
        twitchChannelId: str

    def __init__(
        self,
        timber: TimberInterface,
        timeZoneRepository: TimeZoneRepositoryInterface,
        timePerStep: timedelta = timedelta(minutes = 1, seconds = 30),
    ):
        if not isinstance(timber, TimberInterface):
            raise TypeError(f'timber argument is malformed: \"{timber}\"')
        elif not isinstance(timeZoneRepository, TimeZoneRepositoryInterface):
            raise TypeError(f'timeZoneRepository argument is malformed: \"{timeZoneRepository}\"')
        elif not isinstance(timePerStep, timedelta):
            raise TypeError(f'timePerStep argument is malformed: \"{timePerStep}\"')

        self.__timber: Final[TimberInterface] = timber
        self.__timeZoneRepository: Final[TimeZoneRepositoryInterface] = timeZoneRepository
        self.__timePerStep: Final[timedelta] = timePerStep

        self.__wizards: Final[dict[str, RecurringActionsWizard.WizardEntry | None]] = dict()

    async def complete(self, twitchChannelId: str):
        if not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')

        self.__wizards.pop(twitchChannelId, None)

    async def get(self, twitchChannelId: str) -> AbsWizard | None:
        if not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')

        wizardEntry = self.__wizards.get(twitchChannelId, None)

        if wizardEntry is None:
            return None

        now = self.__timeZoneRepository.getNow()

        if wizardEntry.startDateTime + self.__timePerStep >= now:
            return wizardEntry.wizard
        else:
            self.__wizards.pop(twitchChannelId, None)
            return None

    async def start(
        self,
        recurringActionType: RecurringActionType,
        twitchChannel: str,
        twitchChannelId: str,
    ) -> AbsWizard:
        if not isinstance(recurringActionType, RecurringActionType):
            raise TypeError(f'recurringActionType argument is malformed: \"{recurringActionType}\"')
        elif not utils.isValidStr(twitchChannel):
            raise TypeError(f'twitchChannel argument is malformed: \"{twitchChannel}\"')
        elif not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')

        existingWizard = await self.get(
            twitchChannelId = twitchChannelId,
        )

        if existingWizard is not None:
            self.__timber.log('RecurringActionsWizard', f'Starting a new wizard, which will clobber an existing wizard ({existingWizard=}) ({recurringActionType=}) ({twitchChannel=}) ({twitchChannelId=})')

        match recurringActionType:
            case RecurringActionType.CUTENESS:
                return await self.__startNewCutenessWizard(
                    twitchChannel = twitchChannel,
                    twitchChannelId = twitchChannelId,
                )

            case RecurringActionType.SUPER_TRIVIA:
                return await self.__startNewSuperTriviaWizard(
                    twitchChannel = twitchChannel,
                    twitchChannelId = twitchChannelId,
                )

            case RecurringActionType.WEATHER:
                return await self.__startNewWeatherWizard(
                    twitchChannel = twitchChannel,
                    twitchChannelId = twitchChannelId,
                )

            case RecurringActionType.WORD_OF_THE_DAY:
                return await self.__startNewWordOfTheDayWizard(
                    twitchChannel = twitchChannel,
                    twitchChannelId = twitchChannelId,
                )

            case _:
                raise RuntimeError(f'unknown RecurringActionType: \"{recurringActionType}\"')

    async def __startNewCutenessWizard(
        self,
        twitchChannel: str,
        twitchChannelId: str,
    ) -> CutenessWizard:
        if not utils.isValidStr(twitchChannel):
            raise TypeError(f'twitchChannel argument is malformed: \"{twitchChannel}\"')
        elif not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')

        wizard = CutenessWizard(
            twitchChannel = twitchChannel,
            twitchChannelId = twitchChannelId,
        )

        wizardEntry = RecurringActionsWizard.WizardEntry(
            wizard = wizard,
            startDateTime = self.__timeZoneRepository.getNow(),
            twitchChannelId = twitchChannelId,
        )

        self.__wizards[twitchChannelId] = wizardEntry
        self.__timber.log('RecurringActionsWizard', f'Started new Cuteness wizard ({wizardEntry=}) ({twitchChannelId=})')

        return wizard

    async def __startNewSuperTriviaWizard(
        self,
        twitchChannel: str,
        twitchChannelId: str,
    ) -> SuperTriviaWizard:
        if not utils.isValidStr(twitchChannel):
            raise TypeError(f'twitchChannel argument is malformed: \"{twitchChannel}\"')
        elif not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')

        wizard = SuperTriviaWizard(
            twitchChannel = twitchChannel,
            twitchChannelId = twitchChannelId,
        )

        wizardEntry = RecurringActionsWizard.WizardEntry(
            wizard = wizard,
            startDateTime = self.__timeZoneRepository.getNow(),
            twitchChannelId = twitchChannelId,
        )

        self.__wizards[twitchChannelId] = wizardEntry
        self.__timber.log('RecurringActionsWizard', f'Started new Super Trivia wizard ({wizardEntry=}) ({twitchChannelId=})')

        return wizard

    async def __startNewWeatherWizard(
        self,
        twitchChannel: str,
        twitchChannelId: str,
    ) -> WeatherWizard:
        if not utils.isValidStr(twitchChannel):
            raise TypeError(f'twitchChannel argument is malformed: \"{twitchChannel}\"')
        elif not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')

        wizard = WeatherWizard(
            twitchChannel = twitchChannel,
            twitchChannelId = twitchChannelId,
        )

        wizardEntry = RecurringActionsWizard.WizardEntry(
            wizard = wizard,
            startDateTime = self.__timeZoneRepository.getNow(),
            twitchChannelId = twitchChannelId,
        )

        self.__wizards[twitchChannelId] = wizardEntry
        self.__timber.log('RecurringActionsWizard', f'Started new Weather wizard ({wizardEntry=}) ({twitchChannelId=})')

        return wizard

    async def __startNewWordOfTheDayWizard(
        self,
        twitchChannel: str,
        twitchChannelId: str,
    ) -> WordOfTheDayWizard:
        if not utils.isValidStr(twitchChannel):
            raise TypeError(f'twitchChannel argument is malformed: \"{twitchChannel}\"')
        elif not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')

        wizard = WordOfTheDayWizard(
            twitchChannel = twitchChannel,
            twitchChannelId = twitchChannelId,
        )

        wizardEntry = RecurringActionsWizard.WizardEntry(
            wizard = wizard,
            startDateTime = self.__timeZoneRepository.getNow(),
            twitchChannelId = twitchChannelId,
        )

        self.__wizards[twitchChannelId] = wizardEntry
        self.__timber.log('RecurringActionsWizard', f'Started new Word of the Day wizard ({wizardEntry=}) ({twitchChannelId=})')

        return wizard
