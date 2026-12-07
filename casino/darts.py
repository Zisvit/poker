"""🎯 Виртуальные дартс — бросок в мишень, выплата по зоне."""

import random
import math

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

ZONES = [
    ("bullseye", 50, 0.03),
    ("outer_bull", 10, 0.07),
    ("triple", 5, 0.15),
    ("double", 3, 0.20),
    ("single", 1, 0.35),
    ("miss", 0, 0.20),
]
NAMES = {"bullseye":"Буллсай (x50)","outer_bull":"Внешний булл (x10)","triple":"Трипл (x5)","double":"Дабл (x3)","single":"Одиночный (x1)","miss":"Мимо (x0)"}


def throw_dart():
    r = random.random()
    acc = 0
    for name, mult, prob in ZONES:
        acc += prob
        if r <= acc:
            return name, mult
    return "miss", 0


def play_darts(profile):
    while True:
        clear_screen()
        title("🎯  Д А Р Т С", "RED")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("darts", "📊 Дартс"), "GRAY"))
        print(c("Бросок в мишень: Булл x50, внешний булл x10, трипл x5, дабл x3, single x1, мимо x0.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED")); press_enter(); return
        last = profile.last_bet.get("darts", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED")); press_enter(); continue
        profile.last_bet["darts"] = bet
        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")
        phase("БРОСОК")
        for i in range(8):
            print(f"\r  {c('🎯 летит...', 'YELLOW')}", end='', flush=True)
            a_sleep(0.1)
        name, mult = throw_dart()
        print(f"\r  {c('🎯 Попадание!', 'GREEN')}   ")
        payout = bet * mult
        profile.balance += payout
        profile.record("darts", bet, payout)
        print(c(f"  Зона: {NAMES[name]}", "BLUE"))
        if mult > 0:
            beep(2)
            print(c(f"✅ Выигрыш {money(payout-bet)} (x{mult})", "GREEN"))
            if name == "bullseye":
                profile.unlock("darts_bull")
        else:
            print(c(f"❌ Мимо. Потеря {money(bet)}.", "RED"))
        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
