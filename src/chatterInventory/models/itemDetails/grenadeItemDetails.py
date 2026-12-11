from dataclasses import dataclass

from .absItemDetails import AbsItemDetails


@dataclass(frozen = True, slots = True)
class GrenadeItemDetails(AbsItemDetails):
    inventoryMax: int | None
    maxDurationSeconds: int
    minDurationSeconds: int

    def getInventoryMax(self) -> int | None:
        return self.inventoryMax
