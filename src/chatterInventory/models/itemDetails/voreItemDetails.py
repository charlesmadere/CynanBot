from dataclasses import dataclass

from .absItemDetails import AbsItemDetails


@dataclass(frozen = True, slots = True)
class VoreItemDetails(AbsItemDetails):
    inventoryMax: int | None
    timeoutDurationSeconds: int

    def getInventoryMax(self) -> int | None:
        return self.inventoryMax
