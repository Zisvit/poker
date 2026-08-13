#!/usr/bin/env python3
"""Однорукий бандит — быстрый запуск слотов (старая точка входа)."""

from casino.core import Profile
from casino.slots import play_slots


def main():
    profile = Profile()
    try:
        play_slots(profile)
    except (KeyboardInterrupt, EOFError):
        profile.save()
    print()


if __name__ == '__main__':
    main()
