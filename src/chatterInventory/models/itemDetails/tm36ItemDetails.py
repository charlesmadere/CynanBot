from dataclasses import dataclass

from .absItemDetails import AbsItemDetails


@dataclass(frozen = True, slots = True)
class Tm36ItemDetails(AbsItemDetails):
    dudSpecialEffectChance: float | None
    inventoryMax: int | None
    maxDurationSeconds: int
    minDurationSeconds: int

    def getInventoryMax(self) -> int | None:
        return self.inventoryMax
