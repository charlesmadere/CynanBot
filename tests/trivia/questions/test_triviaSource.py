from src.trivia.questions.triviaSource import TriviaSource


class TestTriviaSource:

    def test_isLocal(self):
        results: list[bool] = list()

        for triviaSource in TriviaSource:
            results.append(triviaSource.isLocal)

        assert len(results) == len(TriviaSource)

    def test_isLocal_withBongo(self):
        result = TriviaSource.BONGO.isLocal
        assert result is False

    def test_isLocal_withFuntoon(self):
        result = TriviaSource.FUNTOON.isLocal
        assert result is False

    def test_isLocal_withGlacial(self):
        result = TriviaSource.GLACIAL.isLocal
        assert result is True

    def test_isLocal_withJService(self):
        result = TriviaSource.J_SERVICE.isLocal
        assert result is False

    def test_isLocal_withLordOfTheRings(self):
        result = TriviaSource.LORD_OF_THE_RINGS.isLocal
        assert result is True

    def test_isLocal_withMillionaire(self):
        result = TriviaSource.MILLIONAIRE.isLocal
        assert result is True

    def test_isLocal_withOpenTriviaDatabase(self):
        result = TriviaSource.OPEN_TRIVIA_DATABASE.isLocal
        assert result is False

    def test_isLocal_withOpenTriviaQa(self):
        result = TriviaSource.OPEN_TRIVIA_QA.isLocal
        assert result is True

    def test_isLocal_withPokeApi(self):
        result = TriviaSource.POKE_API.isLocal
        assert result is False

    def test_isLocal_withQuizApi(self):
        result = TriviaSource.QUIZ_API.isLocal
        assert result is False

    def test_isLocal_withTheQuestionCo(self):
        result = TriviaSource.THE_QUESTION_CO.isLocal
        assert result is True

    def test_isLocal_withTriviaDatabase(self):
        result = TriviaSource.TRIVIA_DATABASE.isLocal
        assert result is True

    def test_isLocal_withWillFryTrivia(self):
        result = TriviaSource.WILL_FRY_TRIVIA.isLocal
        assert result is False

    def test_isLocal_withWwtbam(self):
        result = TriviaSource.WWTBAM.isLocal
        assert result is True

    def test_toStr(self):
        results: set[str] = set()

        for triviaSource in TriviaSource:
            results.add(triviaSource.toStr())

        assert len(results) == len(TriviaSource)

    def test_toStr_withBongo(self):
        result = TriviaSource.BONGO.toStr()
        assert result == 'BONGO'

    def test_toStr_withFuntoon(self):
        result = TriviaSource.FUNTOON.toStr()
        assert result == 'FUNTOON'

    def test_toStr_withJService(self):
        result = TriviaSource.J_SERVICE.toStr()
        assert result == 'J_SERVICE'

    def test_toStr_withLordOfTheRings(self):
        result = TriviaSource.LORD_OF_THE_RINGS.toStr()
        assert result == 'LORD_OF_THE_RINGS'

    def test_toStr_withMillionaire(self):
        result = TriviaSource.MILLIONAIRE.toStr()
        assert result == 'MILLIONAIRE'

    def test_toStr_withOpenTriviaDatabase(self):
        result = TriviaSource.OPEN_TRIVIA_DATABASE.toStr()
        assert result == 'OPEN_TRIVIA_DATABASE'

    def test_toStr_withOpenTriviaQa(self):
        result = TriviaSource.OPEN_TRIVIA_QA.toStr()
        assert result == 'OPEN_TRIVIA_QA'

    def test_toStr_withPokeApi(self):
        result = TriviaSource.POKE_API.toStr()
        assert result == 'POKE_API'

    def test_toStr_withQuizApi(self):
        result = TriviaSource.QUIZ_API.toStr()
        assert result == 'QUIZ_API'

    def test_toStr_withTheQuestionCo(self):
        result = TriviaSource.THE_QUESTION_CO.toStr()
        assert result == 'THE_QUESTION_CO'

    def test_toStr_withWillFryTriviaApi(self):
        result = TriviaSource.WILL_FRY_TRIVIA.toStr()
        assert result == 'WILL_FRY_TRIVIA'

    def test_toStr_withWwtbam(self):
        result = TriviaSource.WWTBAM.toStr()
        assert result == 'WWTBAM'
