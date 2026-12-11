from dataclasses import dataclass

from .absItemDetails import AbsItemDetails


@dataclass(frozen = True, slots = True)
class AnimalPetItemDetails(AbsItemDetails):
    inventoryMax: int | None
    soundDirectory: str

    def getInventoryMax(self) -> int | None:
        return self.inventoryMax
