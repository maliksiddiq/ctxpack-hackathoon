import math


def count_tokens(text: str) -> int:
    return math.ceil(len(text) / 4)
