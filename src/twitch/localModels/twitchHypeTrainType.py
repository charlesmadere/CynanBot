from enum import Enum, auto


class TwitchHypeTrainType(Enum):

    GOLDEN_KAPPA = auto()
    MYTHIC = auto()
    REGULAR = auto()
    TREASURE = auto()

    @property
    def humanName(self) -> str:
        match self:
            case TwitchHypeTrainType.GOLDEN_KAPPA: return 'Golden Kappa'
            case TwitchHypeTrainType.MYTHIC: return 'Mythic'
            case TwitchHypeTrainType.REGULAR: return 'Regular'
            case TwitchHypeTrainType.TREASURE: return 'Treasure'
