


from dataclasses import dataclass


@dataclass
class Card:
    rank: str
    suit: str


    def __post_init__(self):
        if self.suit not in ("S", "H", "D", "C"):
            raise ValueError("suit must be one of 'S', 'H', 'D', 'C'")
        if self.rank not in range(1, 14):
            raise ValueError("rank must be an integer between 1 and 13")


# Temporary prints, just to see if things are ok
print(Card("S", 1))
print(Card("H", 11))
print(Card(rank=3, suit="C"))
print(Card("X", 1))