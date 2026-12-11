from abc import ABC, abstractmethod


class AbsItemDetails(ABC):

    @abstractmethod
    def getInventoryMax(self) -> int | None:
        pass
