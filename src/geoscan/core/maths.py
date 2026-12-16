import math
from typing import Tuple


def find_best_subregions(n: int, width: float, height: float) -> Tuple[int, int]:
    ideal: int = max(1, round(math.sqrt(n * (width / height))))

    for offset in range(n):
        for candidate in (ideal - offset, ideal + offset):
            if 1 <= candidate <= n and n % candidate == 0:
                return candidate, n // candidate
