from dataclasses import dataclass 

from src.core.value_objects.dentity import Density 

@dataclass
class DensityList:
    symbol: str
    densities: list[Density]