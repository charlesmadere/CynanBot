from dataclasses import dataclass

from .absChatterItemEvent import AbsChatterItemEvent
from ..chatterInventoryData import ChatterInventoryData
from ..useChatterItemAction import UseChatterItemAction


@dataclass(frozen = True, slots = True)
class Tm36DudChatterItemEvent(AbsChatterItemEvent):
    chatterInventory: ChatterInventoryData | None
    dudSpecialEffectChance: float
    eventId: str
    gottemEmote: str
    originatingAction: UseChatterItemAction

    def getEventId(self) -> str:
        return self.eventId

    def getOriginatingAction(self) -> UseChatterItemAction:
        return self.originatingAction
