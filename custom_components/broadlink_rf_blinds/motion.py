"""Pure timing model. Zero is closed."""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Motion:
    start: float | None
    target: int
    rate: float
    duration: float
    brake: float

    def at(self, elapsed):
        if self.start is None:
            return None
        value = self.start + self.rate * max(0, elapsed)
        bound = min if self.rate > 0 else max
        return bound(value, self.target)


def plan(start, target, up, down, delay):
    if not all(isfinite(v) for v in (up, down, delay, target)):
        raise ValueError("Invalid timing")
    if not 0 <= target <= 100 or min(up, down) <= delay + 0.25 or delay < 0:
        raise ValueError("Invalid target or timing")
    if start is not None and not 0 <= start <= 100:
        raise ValueError("Invalid estimate")
    full = target in (0, 100)
    if not full and start is None:
        raise ValueError("Set a reference first")
    if not full and abs(target - start) < 1:
        return None
    rate = 100 / up if target == 100 or (target and target > start) else -100 / down
    duration = 100 / abs(rate) if full else abs((target - start) / rate)
    if not full and duration - delay < 0.25:
        raise ValueError("Move too short for stop compensation")
    return Motion(start, target, rate, duration, 0 if full else delay)
