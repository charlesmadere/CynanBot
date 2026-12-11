from src.twitch.localModels.twitchHypeTrainType import TwitchHypeTrainType


class TestTwitchHypeTrainType:

    def test_humanName_withAll(self):
        results: set[str] = set()

        for hypeTrainType in TwitchHypeTrainType:
            results.add(hypeTrainType.humanName)

        assert len(results) == len(TwitchHypeTrainType)

    def test_humanName_withGoldenKappa(self):
        result = TwitchHypeTrainType.GOLDEN_KAPPA.humanName
        assert result == 'Golden Kappa'

    def test_humanName_withMythic(self):
        result = TwitchHypeTrainType.MYTHIC.humanName
        assert result == 'Mythic'

    def test_humanName_withRegular(self):
        result = TwitchHypeTrainType.REGULAR.humanName
        assert result == 'Regular'

    def test_humanName_withTreasure(self):
        result = TwitchHypeTrainType.TREASURE.humanName
        assert result == 'Treasure'
