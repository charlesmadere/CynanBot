import traceback
import urllib.parse
from datetime import timedelta
from typing import Final

from frozenlist import FrozenList

from .jsonMapper.twitchJsonMapperInterface import TwitchJsonMapperInterface
from .models.twitchAuthorizationByUserResponse import TwitchAuthorizationByUserResponse
from .models.twitchBanRequest import TwitchBanRequest
from .models.twitchBanResponse import TwitchBanResponse
from .models.twitchBanResponseEntry import TwitchBanResponseEntry
from .models.twitchBannedUsersReponse import TwitchBannedUsersResponse
from .models.twitchBroadcasterSubscriptionsResponse import TwitchBroadcasterSubscriptionsResponse
from .models.twitchChannelEditorsResponse import TwitchChannelEditorsResponse
from .models.twitchChannelInformationResponse import TwitchChannelInformationResponse
from .models.twitchChattersRequest import TwitchChattersRequest
from .models.twitchChattersResponse import TwitchChattersResponse
from .models.twitchEmotesResponse import TwitchEmotesResponse
from .models.twitchEventSubRequest import TwitchEventSubRequest
from .models.twitchEventSubResponse import TwitchEventSubResponse
from .models.twitchFetchStreamsRequest import TwitchFetchStreamsRequest
from .models.twitchFetchStreamsWithIdsRequest import TwitchFetchStreamsWithIdsRequest
from .models.twitchFetchStreamsWithLoginsRequest import TwitchFetchStreamsWithLoginsRequest
from .models.twitchFetchUserRequest import TwitchFetchUserRequest
from .models.twitchFetchUserWithIdRequest import TwitchFetchUserWithIdRequest
from .models.twitchFetchUserWithLoginRequest import TwitchFetchUserWithLoginRequest
from .models.twitchFollowersResponse import TwitchFollowersResponse
from .models.twitchGamesResponse import TwitchGamesResponse
from .models.twitchModeratorsResponse import TwitchModeratorsResponse
from .models.twitchModifyChannelInformationRequest import TwitchModifyChannelInformationRequest
from .models.twitchSearchCategoriesResponse import TwitchSearchCategoriesResponse
from .models.twitchSendChatAnnouncementRequest import TwitchSendChatAnnouncementRequest
from .models.twitchSendChatMessageRequest import TwitchSendChatMessageRequest
from .models.twitchSendChatMessageResponse import TwitchSendChatMessageResponse
from .models.twitchStartCommercialResponse import TwitchStartCommercialResponse
from .models.twitchStreamsResponse import TwitchStreamsResponse
from .models.twitchTokensDetails import TwitchTokensDetails
from .models.twitchUnbanRequest import TwitchUnbanRequest
from .models.twitchUserSubscriptionsResponse import TwitchUserSubscriptionsResponse
from .models.twitchUsersResponse import TwitchUsersResponse
from .models.twitchValidationResponse import TwitchValidationResponse
from .twitchApiServiceInterface import TwitchApiServiceInterface
from ..exceptions import (TwitchErrorException,
                          TwitchJsonException,
                          TwitchPasswordChangedException,
                          TwitchStatusCodeException)
from ...location.timeZoneRepositoryInterface import TimeZoneRepositoryInterface
from ...misc import utils as utils
from ...network.exceptions import GenericNetworkException
from ...network.networkClientProvider import NetworkClientProvider
from ...timber.timberInterface import TimberInterface
from ...twitch.credentialsProvider.twitchCredentialsProviderInterface import TwitchCredentialsProviderInterface


class TwitchApiService(TwitchApiServiceInterface):

    def __init__(
        self,
        networkClientProvider: NetworkClientProvider,
        timber: TimberInterface,
        timeZoneRepository: TimeZoneRepositoryInterface,
        twitchCredentialsProvider: TwitchCredentialsProviderInterface,
        twitchJsonMapper: TwitchJsonMapperInterface,
    ):
        if not isinstance(networkClientProvider, NetworkClientProvider):
            raise TypeError(f'networkClientProvider argument is malformed: \"{networkClientProvider}\"')
        elif not isinstance(timber, TimberInterface):
            raise TypeError(f'timber argument is malformed: \"{timber}\"')
        elif not isinstance(timeZoneRepository, TimeZoneRepositoryInterface):
            raise TypeError(f'timeZoneRepository argument is malformed: \"{timeZoneRepository}\"')
        elif not isinstance(twitchCredentialsProvider, TwitchCredentialsProviderInterface):
            raise TypeError(f'twitchCredentialsProvider argument is malformed: \"{twitchCredentialsProvider}\"')
        elif not isinstance(twitchJsonMapper, TwitchJsonMapperInterface):
            raise TypeError(f'twitchJsonMapper argument is malformed: \"{twitchJsonMapper}\"')

        self.__networkClientProvider: Final[NetworkClientProvider] = networkClientProvider
        self.__timber: Final[TimberInterface] = timber
        self.__timeZoneRepository: Final[TimeZoneRepositoryInterface] = timeZoneRepository
        self.__twitchCredentialsProvider: Final[TwitchCredentialsProviderInterface] = twitchCredentialsProvider
        self.__twitchJsonMapper: Final[TwitchJsonMapperInterface] = twitchJsonMapper

    async def addModerator(
        self,
        broadcasterId: str,
        twitchAccessToken: str,
        userId: str,
    ) -> bool:
        if not utils.isValidStr(broadcasterId):
            raise TypeError(f'broadcasterId argument is malformed: \"{broadcasterId}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not utils.isValidStr(userId):
            raise TypeError(f'userId argument is malformed: \"{userId}\"')

        self.__timber.log('TwitchApiService', f'Adding moderator... ({broadcasterId=}) ({userId=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': broadcasterId,
            'user_id': userId,
        })

        try:
            response = await clientSession.post(
                url = f'https://api.twitch.tv/helix/moderation/moderators?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when adding moderator ({broadcasterId=}) ({userId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when adding moderator ({broadcasterId=}) ({userId=}): {e}')

        responseStatusCode = response.statusCode
        await response.close()

        if responseStatusCode == 204:
            return True
        else:
            self.__timber.log('TwitchApiService', f'Encountered non-204 HTTP status code when adding moderator ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=})')
            return False

    async def banUser(
        self,
        twitchAccessToken: str,
        banRequest: TwitchBanRequest,
    ) -> TwitchBanResponse:
        if not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not isinstance(banRequest, TwitchBanRequest):
            raise TypeError(f'banRequest argument is malformed: \"{banRequest}\"')

        self.__timber.log('TwitchApiService', f'Banning user... ({banRequest=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': banRequest.broadcasterUserId,
            'moderator_id': banRequest.moderatorUserId,
        })

        try:
            response = await clientSession.post(
                url = f'https://api.twitch.tv/helix/moderation/bans?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                    'Content-Type': 'application/json',
                },
                json = await self.__twitchJsonMapper.serializeBanRequest(banRequest),
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when banning user ({banRequest=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when banning user ({banRequest=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode == 500 and banRequest.duration is not None:
            ##########################
            ## DUMB EDGE CASE ALERT ##
            ##########################
            # Sometimes Twitch seems to successfully time a user out, but still fails in some
            # way internally. So the user becomes timed out, we just unfortunately don't receive
            # a proper API response of this actually happening, and instead just receive notice
            # that the server internally ran into an issue (error code 500). So let's make an
            # assumption that whenever we are notified of error 500, that the timeout did
            # actually successfully complete.
            ##########################
            ## DUMB EDGE CASE ALERT ##
            ##########################

            self.__timber.log('TwitchApiService', f'Encountered 500 HTTP status code when timing out user; assuming a timeout successfully happened in order to recover ({banRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')

            # Make up this timeout's createdAt and endTime. These are just educated guesses
            # and are probably off by a few seconds.
            createdAt = self.__timeZoneRepository.getNow() - timedelta(seconds = 2)
            endTime = createdAt + timedelta(seconds = banRequest.duration) + timedelta(seconds = 3)

            frozenEntries: FrozenList[TwitchBanResponseEntry] = FrozenList()
            frozenEntries.append(TwitchBanResponseEntry(
                createdAt = createdAt,
                endTime = endTime,
                broadcasterId = banRequest.broadcasterUserId,
                moderatorId = banRequest.moderatorUserId,
                userId = banRequest.userIdToBan,
            ))

            frozenEntries.freeze()

            return TwitchBanResponse(
                data = frozenEntries,
            )
        elif responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when banning user ({banRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when banning user ({banRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})',
            )

        banResponse = await self.__twitchJsonMapper.parseBanResponse(jsonResponse)

        if banResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when banning user ({banRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({banResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when banning user ({banRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({banResponse=})')

        return banResponse

    async def checkUserSubscription(
        self,
        broadcasterId: str,
        twitchAccessToken: str,
        userId: str,
    ) -> TwitchUserSubscriptionsResponse:
        if not utils.isValidStr(broadcasterId):
            raise TypeError(f'broadcasterId argument is malformed: \"{broadcasterId}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not utils.isValidStr(userId):
            raise TypeError(f'userId argument is malformed: \"{userId}\"')

        self.__timber.log('TwitchApiService', f'Checking user subscription... ({broadcasterId=}) ({userId=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': broadcasterId,
            'user_id': userId,
        })

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/subscriptions/user?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when checking user subscription ({broadcasterId=}) ({userId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when checking user subscription ({broadcasterId=}) ({userId=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when checking user subscription ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when checking user subscription ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})',
            )

        userSubscriptionsResponse = await self.__twitchJsonMapper.parseUserSubscriptionsResponse(jsonResponse)

        if userSubscriptionsResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when checking user subscription ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when checking user subscription ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')

        return userSubscriptionsResponse

    async def createEventSubSubscription(
        self,
        twitchAccessToken: str,
        eventSubRequest: TwitchEventSubRequest,
    ) -> TwitchEventSubResponse:
        if not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not isinstance(eventSubRequest, TwitchEventSubRequest):
            raise TypeError(f'eventSubRequest argument is malformed: \"{eventSubRequest}\"')

        self.__timber.log('TwitchApiService', f'Creating EventSub subscription... ({eventSubRequest=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        try:
            response = await clientSession.post(
                url = 'https://api.twitch.tv/helix/eventsub/subscriptions',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                    'Content-Type': 'application/json',
                },
                json = await self.__twitchJsonMapper.serializeEventSubRequest(eventSubRequest),
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when creating EventSub subscription ({eventSubRequest=}))', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when creating EventSub subscription ({eventSubRequest=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 202:
            self.__timber.log('TwitchApiService', f'Encountered non-202 HTTP status code ({responseStatusCode}) when creating EventSub subscription ({eventSubRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-202 HTTP status code ({responseStatusCode}) when creating EventSub subscription ({eventSubRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})',
            )

        eventSubResponse = await self.__twitchJsonMapper.parseEventSubResponse(jsonResponse)

        if eventSubResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when creating EventSub subscription ({eventSubRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({eventSubResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when creating EventSub subscription ({eventSubRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({eventSubResponse=})')

        return eventSubResponse

    async def fetchAuthorizationByUser(
        self,
        appAccessToken: str,
        twitchChannelId: str,
    ) -> TwitchAuthorizationByUserResponse:
        if not utils.isValidStr(appAccessToken):
            raise TypeError(f'appAccessToken argument is malformed: \"{appAccessToken}\"')
        elif not utils.isValidStr(twitchChannelId):
            raise TypeError(f'twitchChannelId argument is malformed: \"{twitchChannelId}\"')

        self.__timber.log('TwitchApiService', f'Fetching authorization by user... ({twitchChannelId=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'user_id': twitchChannelId,
        })

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/authorization/users?{queryString}',
                headers = {
                    'Authorization': f'Bearer {appAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching authorization by user... ({twitchChannelId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching authorization by user... ({twitchChannelId=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching authorization by user... ({twitchChannelId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching authorization by user... ({twitchChannelId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})',
            )

        authorizationByUserResponse = await self.__twitchJsonMapper.parseAuthorizationByUserResponse(jsonResponse)

        if authorizationByUserResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching authorization by user... ({twitchChannelId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({authorizationByUserResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching authorization by user... ({twitchChannelId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({authorizationByUserResponse=})')

        return authorizationByUserResponse

    async def fetchBannedUsers(
        self,
        broadcasterId: str,
        twitchAccessToken: str,
        userId: str,
    ) -> TwitchBannedUsersResponse:
        if not utils.isValidStr(broadcasterId):
            raise TypeError(f'broadcasterId argument is malformed: \"{broadcasterId}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not utils.isValidStr(userId):
            raise TypeError(f'userId argument is malformed: \"{userId}\"')

        self.__timber.log('TwitchApiService', f'Fetching banned user... ({broadcasterId=}) ({userId=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': broadcasterId,
            'user_id': userId,
        })

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/moderation/banned?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching banned user ({broadcasterId=}) ({userId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching banned user ({broadcasterId=}) ({userId=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching banned user ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching banned user ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})',
            )

        bannedUsersResponse = await self.__twitchJsonMapper.parseBannedUsersResponse(jsonResponse)

        if bannedUsersResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching banned user ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({bannedUsersResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching banned user ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({bannedUsersResponse=})')

        return bannedUsersResponse

    async def fetchBroadcasterSubscriptions(
        self,
        broadcasterId: str,
        twitchAccessToken: str,
        userId: str,
    ) -> TwitchBroadcasterSubscriptionsResponse:
        if not utils.isValidStr(broadcasterId):
            raise TypeError(f'broadcasterId argument is malformed: \"{broadcasterId}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not utils.isValidStr(userId):
            raise TypeError(f'userId argument is malformed: \"{userId}\"')

        self.__timber.log('TwitchApiService', f'Fetching broadcaster subscriptions... ({broadcasterId=}) ({userId=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': broadcasterId,
            'user_id': userId,
        })

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/subscriptions?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching broadcaster subscriptions ({broadcasterId=}) ({userId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching broadcaster subscriptions ({broadcasterId=}) ({userId=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching broadcaster subscriptions ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching broadcaster subscriptions ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})',
            )

        broadcasterSubscriptionsResponse = await self.__twitchJsonMapper.parseBroadcasterSubscriptionsResponse(jsonResponse)

        if broadcasterSubscriptionsResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching broadcaster subscriptions ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching broadcaster subscriptions ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')

        return broadcasterSubscriptionsResponse

    async def fetchChannelEditors(
        self,
        broadcasterId: str,
        twitchAccessToken: str,
    ) -> TwitchChannelEditorsResponse:
        if not utils.isValidStr(broadcasterId):
            raise TypeError(f'broadcasterId argument is malformed: \"{broadcasterId}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')

        self.__timber.log('TwitchApiService', f'Fetching channel editors... ({broadcasterId=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': broadcasterId,
        })

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/channels/editors?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching channel editors ({broadcasterId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching channel editors ({broadcasterId=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching channel editors ({broadcasterId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching channel editors ({broadcasterId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})',
            )

        channelEditorsResponse = await self.__twitchJsonMapper.parseChannelEditorsResponse(jsonResponse)

        if channelEditorsResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching channel editors ({broadcasterId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({channelEditorsResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching channel editors ({broadcasterId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({channelEditorsResponse=})')

        return channelEditorsResponse

    async def fetchChannelInformation(
        self,
        broadcasterId: str,
        twitchAccessToken: str,
    ) -> TwitchChannelInformationResponse:
        if not utils.isValidStr(broadcasterId):
            raise TypeError(f'broadcasterId argument is malformed: \"{broadcasterId}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')

        self.__timber.log('TwitchApiService', f'Fetching channel information... ({broadcasterId=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': broadcasterId,
        })

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/channels?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching channel information ({broadcasterId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching channel information ({broadcasterId=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching channel information ({broadcasterId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching channel information ({broadcasterId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})',
            )

        channelInformationResponse = await self.__twitchJsonMapper.parseChannelInformationResponse(jsonResponse)

        if channelInformationResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching channel information ({broadcasterId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({channelInformationResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching channel information ({broadcasterId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({channelInformationResponse=})')

        return channelInformationResponse

    async def fetchChatters(
        self,
        twitchAccessToken: str,
        chattersRequest: TwitchChattersRequest,
    ) -> TwitchChattersResponse:
        if not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not isinstance(chattersRequest, TwitchChattersRequest):
            raise TypeError(f'chattersRequest argument is malformed: \"{chattersRequest}\"')

        first = chattersRequest.first

        if first is None or first < 1 or first > 1000:
            first = 250

        self.__timber.log('TwitchApiService', f'Fetching chatters... ({chattersRequest=}) ({first=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': chattersRequest.broadcasterId,
            'first': first,
            'moderator_id': chattersRequest.moderatorId,
        })

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/chat/chatters?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching chatters ({chattersRequest=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching chatters ({chattersRequest=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching chatters ({chattersRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching chatters ({chattersRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})',
            )

        chattersResponse = await self.__twitchJsonMapper.parseChattersResponse(jsonResponse)

        if chattersResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching chatters ({chattersRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({chattersResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching chatters ({chattersRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({chattersResponse=})')

        return chattersResponse

    async def fetchChannelEmotes(
        self,
        broadcasterId: str,
        twitchAccessToken: str,
    ) -> TwitchEmotesResponse:
        if not utils.isValidStr(broadcasterId):
            raise TypeError(f'broadcasterId argument is malformed: \"{broadcasterId}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')

        self.__timber.log('TwitchApiService', f'Fetching emotes... ({broadcasterId=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': broadcasterId,
        })

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/chat/emotes?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching emotes ({broadcasterId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching emotes ({broadcasterId=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching emotes ({broadcasterId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching emotes ({broadcasterId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse})',
            )

        emotesResponse = await self.__twitchJsonMapper.parseEmotesResponse(jsonResponse)

        if emotesResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching emotes ({broadcasterId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({emotesResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching emotes ({broadcasterId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({emotesResponse=})')

        return emotesResponse

    async def fetchFollower(
        self,
        broadcasterId: str,
        twitchAccessToken: str,
        userId: str,
    ) -> TwitchFollowersResponse:
        if not utils.isValidStr(broadcasterId):
            raise TypeError(f'broadcasterId argument is malformed: \"{broadcasterId}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not utils.isValidStr(userId):
            raise TypeError(f'userId argument is malformed: \"{userId}\"')

        self.__timber.log('TwitchApiService', f'Fetching follower... ({broadcasterId=}) ({userId=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': broadcasterId,
            'user_id': userId,
        })

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/channels/followers?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching follower ({broadcasterId=}) ({userId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching follower ({broadcasterId=}) ({userId=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching follower ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching follower ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=})',
            )

        followersResponse = await self.__twitchJsonMapper.parseFollowersResponse(jsonResponse)

        if followersResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching follower ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({followersResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching follower ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({followersResponse=})')

        return followersResponse

    async def fetchGames(
        self,
        gameName: str,
        twitchAccessToken: str,
    ) -> TwitchGamesResponse:
        if not utils.isValidStr(gameName):
            raise TypeError(f'gameName argument is malformed: \"{gameName}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')

        self.__timber.log('TwitchApiService', f'Fetching games... ({gameName=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'name': gameName,
        })

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/games?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching games ({gameName=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching games ({gameName=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching games ({gameName=}) ({response=}) ({responseStatusCode}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching games ({gameName=}) ({response=}) ({responseStatusCode}) ({jsonResponse=})',
            )

        gamesResponse = await self.__twitchJsonMapper.parseGamesResponse(jsonResponse)

        if gamesResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching games ({gameName=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({gamesResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching games ({gameName=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({gamesResponse=})')

        return gamesResponse

    async def fetchModerator(
        self,
        broadcasterId: str,
        twitchAccessToken: str,
        userId: str,
    ) -> TwitchModeratorsResponse:
        if not utils.isValidStr(broadcasterId):
            raise TypeError(f'broadcasterId argument is malformed: \"{broadcasterId}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not utils.isValidStr(userId):
            raise TypeError(f'userId argument is malformed: \"{userId}\"')

        self.__timber.log('TwitchApiService', f'Fetching moderator... ({broadcasterId=}) ({userId=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': broadcasterId,
            'user_id': userId,
        })

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/moderation/moderators?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching moderator ({broadcasterId=}) ({userId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching moderator ({broadcasterId=}) ({userId=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching moderator ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching moderator ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode}) ({jsonResponse=})',
            )

        moderatorsResponse = await self.__twitchJsonMapper.parseModeratorsResponse(jsonResponse)

        if moderatorsResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching moderator ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({moderatorsResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching moderator ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({moderatorsResponse=})')

        # TODO remove this in the future, this is currently just used for debugging
        self.__timber.log('TwitchApiService', f'moderator response ({broadcasterId=}) ({userId=}) ({responseStatusCode=}) ({jsonResponse=}) ({moderatorsResponse=})')

        return moderatorsResponse

    async def fetchStreams(
        self,
        twitchAccessToken: str,
        fetchStreamsRequest: TwitchFetchStreamsRequest,
    ) -> TwitchStreamsResponse:
        if not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not isinstance(fetchStreamsRequest, TwitchFetchStreamsRequest):
            raise TypeError(f'fetchStreamsRequest argument is malformed: \"{fetchStreamsRequest}\"')

        queryString: str

        if isinstance(fetchStreamsRequest, TwitchFetchStreamsWithIdsRequest):
            queryString = urllib.parse.urlencode(
                query = {
                    'user_id': fetchStreamsRequest.userIds,
                },
                doseq = True,
            )

        elif isinstance(fetchStreamsRequest, TwitchFetchStreamsWithLoginsRequest):
            queryString = urllib.parse.urlencode(
                query = {
                    'user_login': fetchStreamsRequest.userLogins,
                },
                doseq = True,
            )

        else:
            raise RuntimeError(f'unknown TwitchFetchStreamsRequest: \"{fetchStreamsRequest}\"')

        self.__timber.log('TwitchApiService', f'Fetching streams... ({fetchStreamsRequest=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/streams?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching streams ({fetchStreamsRequest=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching streams ({fetchStreamsRequest=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching streams ({fetchStreamsRequest=}) ({response=}) ({responseStatusCode=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching streams ({fetchStreamsRequest=}) ({response=}) ({responseStatusCode=})',
            )

        streamsResponse = await self.__twitchJsonMapper.parseStreamsResponse(jsonResponse)

        if streamsResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching streams ({fetchStreamsRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({streamsResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching streams ({fetchStreamsRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({streamsResponse=})')

        return streamsResponse

    async def fetchTokens(self, code: str) -> TwitchTokensDetails:
        if not utils.isValidStr(code):
            raise TypeError(f'code argument is malformed: \"{code}\"')

        self.__timber.log('TwitchApiService', f'Fetching tokens... ({code=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        twitchClientSecret = await self.__twitchCredentialsProvider.getTwitchClientSecret()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'client_id': twitchClientId,
            'client_secret': twitchClientSecret,
            'code': code,
            'grant_type': 'authorization_code',
            'redirect_uri': 'http://localhost',
        })

        try:
            response = await clientSession.post(
                url = f'https://id.twitch.tv/oauth2/token?{queryString}',
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching tokens ({code=}) ({twitchClientId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching tokens ({code=}) ({twitchClientId=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching tokens ({code=}) ({twitchClientId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching tokens ({code=}) ({twitchClientId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})',
            )
        elif not isinstance(jsonResponse, dict) or len(jsonResponse) == 0:
            self.__timber.log('TwitchApiService', f'Received a null/empty JSON response when fetching tokens ({code=}) ({twitchClientId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchJsonException(f'TwitchApiService received a null/empty JSON response when fetching tokens ({code=}) ({twitchClientId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
        elif 'error' in jsonResponse and len(jsonResponse['error']) >= 1:
            self.__timber.log('TwitchApiService', f'Received an error of some kind when fetching tokens ({code=}) ({twitchClientId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchErrorException(f'TwitchApiService received an error of some kind when fetching tokens ({code=}) ({twitchClientId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')

        tokensDetails = await self.__twitchJsonMapper.parseTokensDetails(jsonResponse)

        if tokensDetails is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching tokens ({code=}) ({twitchClientId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching tokens ({code=}) ({twitchClientId=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')

        return tokensDetails

    async def fetchUser(
        self,
        twitchAccessToken: str,
        fetchUserRequest: TwitchFetchUserRequest,
    ) -> TwitchUsersResponse:
        if not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not isinstance(fetchUserRequest, TwitchFetchUserRequest):
            raise TypeError(f'fetchUserRequest argument is malformed: \"{fetchUserRequest}\"')

        queryString: str

        if isinstance(fetchUserRequest, TwitchFetchUserWithIdRequest):
            queryString = urllib.parse.urlencode({
                'id': fetchUserRequest.userId,
            })

        elif isinstance(fetchUserRequest, TwitchFetchUserWithLoginRequest):
            queryString = urllib.parse.urlencode({
                'login': fetchUserRequest.userLogin,
            })

        else:
            raise RuntimeError(f'unknown TwitchFetchUserRequest: \"{fetchUserRequest}\"')

        self.__timber.log('TwitchApiService', f'Fetching user... ({fetchUserRequest=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/users?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when fetching user ({fetchUserRequest=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when fetching user ({fetchUserRequest=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when fetching user ({fetchUserRequest=}) ({response=}) ({responseStatusCode=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when fetching user ({fetchUserRequest=}) ({response=}) ({responseStatusCode=})',
            )

        usersResponse = await self.__twitchJsonMapper.parseUsersResponse(jsonResponse)

        if usersResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when fetching user ({fetchUserRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({usersResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when fetching user ({fetchUserRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({usersResponse=})')

        return usersResponse

    async def modifyChannelInformation(
        self,
        twitchAccessToken: str,
        modifyChannelInformationRequest: TwitchModifyChannelInformationRequest,
    ) -> bool:
        if not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not isinstance(modifyChannelInformationRequest, TwitchModifyChannelInformationRequest):
            raise TypeError(f'modifyChannelInformationRequest argument is malformed: \"{modifyChannelInformationRequest}\"')

        self.__timber.log('TwitchApiService', f'Modifying channel information... ({modifyChannelInformationRequest=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': modifyChannelInformationRequest.twitchChannelId,
        })

        try:
            response = await clientSession.patch(
                url = f'https://api.twitch.tv/helix/channels?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                    'Content-Type': 'application/json',
                },
                json = await self.__twitchJsonMapper.serializeModifyChannelInformationRequest(modifyChannelInformationRequest),
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when modifying channel information ({modifyChannelInformationRequest=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when modifying channel information ({modifyChannelInformationRequest=}): {e}')

        responseStatusCode = response.statusCode
        await response.close()

        match responseStatusCode:
            case 204:
                # means that channel information was successfully modified
                return True

            case _:
                self.__timber.log('TwitchApiService', f'Encountered network error when modifying channel information ({modifyChannelInformationRequest=}) ({response=}) ({responseStatusCode=})')
                raise TwitchStatusCodeException(
                    statusCode = responseStatusCode,
                    message = f'TwitchApiService encountered network error when modifying channel information ({modifyChannelInformationRequest=}) ({response=}) ({responseStatusCode=})',
                )

    async def refreshTokens(self, twitchRefreshToken: str) -> TwitchTokensDetails:
        if not utils.isValidStr(twitchRefreshToken):
            raise TypeError(f'twitchRefreshToken argument is malformed: \"{twitchRefreshToken}\"')

        self.__timber.log('TwitchApiService', f'Refreshing tokens... ({twitchRefreshToken=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        twitchClientSecret = await self.__twitchCredentialsProvider.getTwitchClientSecret()
        clientSession = await self.__networkClientProvider.get()

        try:
            response = await clientSession.post(
                url = 'https://id.twitch.tv/oauth2/token',
                json = {
                    'client_id': twitchClientId,
                    'client_secret': twitchClientSecret,
                    'grant_type': 'refresh_token',
                    'refresh_token': twitchRefreshToken,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when refreshing tokens ({twitchRefreshToken=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when refreshing tokens ({twitchRefreshToken=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode == 400:
            self.__timber.log('TwitchApiService', f'Encountered HTTP 400 status code when refreshing tokens ({twitchRefreshToken=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchPasswordChangedException(f'TwitchApiService encountered HTTP 400 status code when refreshing tokens ({twitchRefreshToken=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
        elif responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when refreshing tokens ({twitchRefreshToken=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when refreshing tokens ({twitchRefreshToken=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})',
            )
        elif not isinstance(jsonResponse, dict) or len(jsonResponse) == 0:
            self.__timber.log('TwitchApiService', f'Received a null/empty/invalid JSON response when refreshing tokens ({twitchRefreshToken=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchJsonException(f'TwitchApiService received a null/empty JSON response when refreshing tokens ({twitchRefreshToken=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
        elif 'error' in jsonResponse and len(jsonResponse['error']) >= 1:
            self.__timber.log('TwitchApiService', f'Received an error of some kind when refreshing tokens ({twitchRefreshToken=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchErrorException(f'TwitchApiService received an error of some kind when refreshing tokens ({twitchRefreshToken=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=})')

        tokensDetails = await self.__twitchJsonMapper.parseTokensDetails(jsonResponse)

        if tokensDetails is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when refreshing tokens ({twitchRefreshToken=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({tokensDetails=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when refreshing tokens ({twitchRefreshToken=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({tokensDetails=})')

        return tokensDetails

    async def removeModerator(
        self,
        broadcasterId: str,
        twitchAccessToken: str,
        userId: str,
    ) -> bool:
        if not utils.isValidStr(broadcasterId):
            raise TypeError(f'broadcasterId argument is malformed: \"{broadcasterId}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not utils.isValidStr(userId):
            raise TypeError(f'userId argument is malformed: \"{userId}\"')

        self.__timber.log('TwitchApiService', f'Removing moderator... ({broadcasterId=}) ({userId=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': broadcasterId,
            'user_id': userId,
        })

        try:
            response = await clientSession.delete(
                url = f'https://api.twitch.tv/helix/moderation/moderators?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when removing moderator ({broadcasterId=}) ({userId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when removing moderator ({broadcasterId=}) ({userId=}): {e}')

        responseStatusCode = response.statusCode
        await response.close()

        match responseStatusCode:
            case 204:
                # means that the given user ID has had their moderator status removed
                return True

            case 400:
                # probably means that the given user ID was not a moderator
                return False

            case _:
                self.__timber.log('TwitchApiService', f'Encountered network error when removing moderator ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=})')
                raise TwitchStatusCodeException(
                    statusCode = responseStatusCode,
                    message = f'TwitchApiService encountered network error when removing moderator ({broadcasterId=}) ({userId=}) ({response=}) ({responseStatusCode=})',
                )

    async def searchCategories(
        self,
        query: str,
        twitchAccessToken: str,
    ) -> TwitchSearchCategoriesResponse:
        if not utils.isValidStr(query):
            raise TypeError(f'query argument is malformed: \"{query}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')

        self.__timber.log('TwitchApiService', f'Search categories... ({query=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'query': query,
        })

        try:
            response = await clientSession.get(
                url = f'https://api.twitch.tv/helix/search/categories?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when searching categories ({query=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when searching categories ({query=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when searching categories ({response=}) ({responseStatusCode=}) ({jsonResponse}) ({query=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when searching categories ({response=}) ({responseStatusCode=}) ({jsonResponse}) ({query=})'
            )

        searchCategoriesResponse = await self.__twitchJsonMapper.parseSearchCategoriesResponse(jsonResponse)

        if searchCategoriesResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when searching categories ({searchCategoriesResponse=}) ({response=}) ({responseStatusCode=}) ({jsonResponse}) ({query=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when searching categories ({searchCategoriesResponse=}) ({response=}) ({responseStatusCode=}) ({jsonResponse}) ({query=})')

        return searchCategoriesResponse

    async def sendChatAnnouncement(
        self,
        twitchAccessToken: str,
        announcementRequest: TwitchSendChatAnnouncementRequest,
    ) -> bool:
        if not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not isinstance(announcementRequest, TwitchSendChatAnnouncementRequest):
            raise TypeError(f'announcementRequest argument is malformed: \"{announcementRequest}\"')

        self.__timber.log('TwitchApiService', f'Sending chat announcement... ({announcementRequest=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': announcementRequest.broadcasterId,
            'moderator_id': announcementRequest.moderatorId,
        })

        try:
            response = await clientSession.delete(
                url = f'https://api.twitch.tv/helix/chat/announcements?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                    'Content-Type': 'application/json',
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when sending chat announcement ({announcementRequest=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when sending chat announcement ({announcementRequest=}): {e}')

        responseStatusCode = response.statusCode
        await response.close()

        match responseStatusCode:
            case 204:
                # means that the announcement was successfully sent
                return True

            case _:
                self.__timber.log('TwitchApiService', f'Encountered network error when sending chat announcement ({announcementRequest=}) ({response=}) ({responseStatusCode=})')
                raise TwitchStatusCodeException(
                    statusCode = responseStatusCode,
                    message = f'TwitchApiService encountered network error when sending chat announcement ({announcementRequest=}) ({response=}) ({responseStatusCode=})',
                )

    async def sendChatMessage(
        self,
        twitchAccessToken: str,
        chatRequest: TwitchSendChatMessageRequest,
    ) -> TwitchSendChatMessageResponse:
        if not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not isinstance(chatRequest, TwitchSendChatMessageRequest):
            raise TypeError(f'chatRequest argument is malformed: \"{chatRequest}\"')

        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        try:
            response = await clientSession.post(
                url = 'https://api.twitch.tv/helix/chat/messages',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                    'Content-Type': 'application/json',
                },
                json = await self.__twitchJsonMapper.serializeSendChatMessageRequest(chatRequest),
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when sending chat message ({chatRequest=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when sending chat message ({chatRequest=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when sending chat message ({chatRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when sending chat message ({chatRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse})',
            )

        sendChatMessageResponse = await self.__twitchJsonMapper.parseSendChatMessageResponse(jsonResponse)

        if sendChatMessageResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when sending chat message ({chatRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({sendChatMessageResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when sending chat message ({chatRequest=}) ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({sendChatMessageResponse=})')

        return sendChatMessageResponse

    async def startCommercial(
        self,
        length: int,
        broadcasterId: str,
        twitchAccessToken: str,
    ) -> TwitchStartCommercialResponse:
        if not utils.isValidInt(length):
            raise TypeError(f'length argument is malformed: \"{length}\"')
        elif not utils.isValidStr(broadcasterId):
            raise TypeError(f'broadcasterId argument is malformed: \"{broadcasterId}\"')
        elif not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')

        if length < 30:
            length = 30
        elif length > 180:
            length = 180

        self.__timber.log('TwitchApiService', f'Starting commercial... ({length=}) ({broadcasterId=})')
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()
        clientSession = await self.__networkClientProvider.get()

        try:
            response = await clientSession.post(
                url = 'https://api.twitch.tv/helix/channels/commercial',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                    'Content-Type': 'application/json',
                },
                json = {
                    'broadcaster_id': broadcasterId,
                    'length': length,
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when starting commercial ({length=}) ({broadcasterId=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when starting commercial ({length=}) ({broadcasterId=}): {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200 and responseStatusCode != 429:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when starting commercial ({length=}) ({broadcasterId=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when starting commercial ({length=}) ({broadcasterId=}) ({responseStatusCode=}) ({jsonResponse=})',
            )

        startCommercialResponse = await self.__twitchJsonMapper.parseStartCommercialResponse(jsonResponse)

        if startCommercialResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when starting commercial ({length=}) ({broadcasterId=}) ({responseStatusCode=}) ({jsonResponse=}) ({startCommercialResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when starting commercial ({length=}) ({broadcasterId=}) ({responseStatusCode=}) ({jsonResponse=}) ({startCommercialResponse=})')

        return startCommercialResponse

    async def unbanUser(
        self,
        twitchAccessToken: str,
        unbanRequest: TwitchUnbanRequest,
    ) -> bool:
        if not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')
        elif not isinstance(unbanRequest, TwitchUnbanRequest):
            raise TypeError(f'unbanRequest argument is malformed: \"{unbanRequest}\"')

        self.__timber.log('TwitchApiService', f'Unbanning user... ({unbanRequest=})')
        clientSession = await self.__networkClientProvider.get()
        twitchClientId = await self.__twitchCredentialsProvider.getTwitchClientId()

        queryString = urllib.parse.urlencode({
            'broadcaster_id': unbanRequest.broadcasterUserId,
            'moderator_id': unbanRequest.moderatorUserId,
            'user_id': unbanRequest.userIdToBan,
        })

        try:
            response = await clientSession.delete(
                url = f'https://id.twitch.tv/helix/moderation/bans?{queryString}',
                headers = {
                    'Authorization': f'Bearer {twitchAccessToken}',
                    'Client-Id': twitchClientId,
                    'Content-Type': 'application/json',
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when unbanning user ({unbanRequest=})', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when unbanning user ({unbanRequest=}): {e}')

        responseStatusCode = response.statusCode
        await response.close()

        match responseStatusCode:
            case 204:
                # means that the given user ID had been banned, and has now been unbanned
                return True

            case 400:
                # probably means that the given user ID had not been banned
                return False

            case _:
                self.__timber.log('TwitchApiService', f'Encountered network error when unbanning user ({unbanRequest=}) ({response=}) ({responseStatusCode=})')
                raise TwitchStatusCodeException(
                    statusCode = responseStatusCode,
                    message = f'TwitchApiService encountered network error when unbanning user ({unbanRequest=}) ({response=}) ({responseStatusCode=})',
                )

    async def validate(self, twitchAccessToken: str) -> TwitchValidationResponse:
        if not utils.isValidStr(twitchAccessToken):
            raise TypeError(f'twitchAccessToken argument is malformed: \"{twitchAccessToken}\"')

        self.__timber.log('TwitchApiService', f'Validating token...')
        clientSession = await self.__networkClientProvider.get()

        try:
            response = await clientSession.get(
                url = 'https://id.twitch.tv/oauth2/validate',
                headers = {
                    'Authorization': f'OAuth {twitchAccessToken}',
                },
            )
        except GenericNetworkException as e:
            self.__timber.log('TwitchApiService', f'Encountered network error when validating token', e, traceback.format_exc())
            raise GenericNetworkException(f'TwitchApiService encountered network error when validating token: {e}')

        responseStatusCode = response.statusCode
        jsonResponse = await response.json()
        await response.close()

        if responseStatusCode != 200:
            self.__timber.log('TwitchApiService', f'Encountered non-200 HTTP status code when validating token ({response=}) ({responseStatusCode=}) ({jsonResponse=})')
            raise TwitchStatusCodeException(
                statusCode = responseStatusCode,
                message = f'TwitchApiService encountered non-200 HTTP status code when validating token ({response=}) ({responseStatusCode=}) ({jsonResponse=})',
            )

        validationResponse = await self.__twitchJsonMapper.parseValidationResponse(jsonResponse)

        if validationResponse is None:
            self.__timber.log('TwitchApiService', f'Unable to parse JSON response when validating token ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({validationResponse=})')
            raise TwitchJsonException(f'TwitchApiService unable to parse JSON response when validating token ({response=}) ({responseStatusCode=}) ({jsonResponse=}) ({validationResponse=})')

        return validationResponse
