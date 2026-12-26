from dataclasses import dataclass

from src.core.value_objects.density import Density


@dataclass
class DensityList:
    symbol: str
    densities: list[Density]
