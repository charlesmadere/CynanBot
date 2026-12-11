from dataclasses import dataclass

from .absItemDetails import AbsItemDetails


@dataclass(frozen = True, slots = True)
class AirStrikeItemDetails(AbsItemDetails):
    inventoryMax: int | None
    maxDurationSeconds: int
    minDurationSeconds: int
    maxTargets: int
    minTargets: int

    def getInventoryMax(self) -> int | None:
        return self.inventoryMax
