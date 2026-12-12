import locale

from dataclasses import dataclass


@dataclass(frozen = True, slots = True)
class TriviaScoreResult:
    streak: int
    superTriviaWins: int
    triviaLosses: int
    triviaWins: int
    twitchChannelId: str
    userId: str

    @property
    def absStreak(self) -> int:
        return int(abs(self.streak))

    @property
    def absStreakStr(self) -> str:
        return locale.format_string("%d", self.absStreak, grouping = True)

    @property
    def streakStr(self) -> str:
        return locale.format_string("%d", self.streak, grouping = True)

    @property
    def superTriviaWinsStr(self) -> str:
        return locale.format_string("%d", self.superTriviaWins, grouping = True)

    @property
    def total(self) -> int:
        return self.triviaLosses + self.triviaWins

    @property
    def totalStr(self) -> str:
        return locale.format_string("%d", self.total, grouping = True)

    @property
    def triviaLossesStr(self) -> str:
        return locale.format_string("%d", self.triviaLosses, grouping = True)

    @property
    def triviaWinsStr(self) -> str:
        return locale.format_string("%d", self.triviaWins, grouping = True)

    @property
    def winPercent(self) -> float:
        total = self.total

        if total == 0:
            return float(0)

        winPercent = float(self.triviaWins) / float(total)

        if winPercent < 0:
            return float(0)
        elif winPercent > 1:
            return float(1)
        else:
            return winPercent

    @property
    def winPercentStr(self) -> str:
        winPercent = round(self.winPercent * float(100), 2)
        return f'{winPercent}%'
