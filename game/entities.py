from dataclasses import dataclass


@dataclass(frozen=True)
class Position:
    row: int
    col: int

    def __add__(self, other):
        return Position(self.row + other[0], self.col + other[1])
