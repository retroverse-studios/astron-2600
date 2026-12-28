"""The colour of a small line of words, by one rule on every Fortune Machine.

White tells you something. Yellow is something to do with the stick or fire. The reading has colours of its own, one
for each part of it. In a list, the line you are on is yellow and the others are grey.
"""
import re

TELLS, DOES, OTHER = 0x0E, 0x1C, 0x08
STICK = re.compile(r"\b(UP|DOWN|LEFT|RIGHT|STICK|FIRE):|^UP, DOWN|^LEFT, RIGHT|^(STICK|FIRE|END)  |^FIRE TO |HOLD FIRE|^LET GO (TO|WHEN) |^MOVE TO |<.*>$")


def does(text):
    """True if the line says what the stick or fire does"""
    return bool(STICK.search(text.strip()))


def ink(text):
    return DOES if does(text) else TELLS
