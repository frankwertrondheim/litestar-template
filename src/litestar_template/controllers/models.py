from dataclasses import dataclass


@dataclass
class Item:
    id: int
    name: str
    description: str = ""


@dataclass
class ItemCreate:
    name: str
    description: str = ""