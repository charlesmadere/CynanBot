from dataclasses import dataclass

from .absItemDetails import AbsItemDetails


@dataclass(frozen = True, slots = True)
class CrowdMicItemDetails(AbsItemDetails):
    durationSeconds: int
    inventoryMax: int | None

    def getInventoryMax(self) -> int | None:
        return self.inventoryMax
