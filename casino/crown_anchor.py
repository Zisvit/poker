"""⚓ Crown & Anchor — 3 кости с символами, ставка на символ."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

SYMBOLS = ["♠", "♥", "♦", "♣", "👑", "⚓"]
NAMES = {"♠": "Пики", "♥": "Черви", "♦": "Бубны", "♣": "Крести", "👑": "Корона", "⚓": "Якорь"}


def roll_three():
    return [random.choice(SYMBOLS) for _ in range(3)]


def count_symbol(dice, symbol):
    return sum(1 for d in dice if d == symbol)


def payout(symbol, dice, bet):
    matches = count_symbol(dice, symbol)
    if matches == 0:
        return 0
    # 1:1, 2:1, 3:1 like Crown & Anchor traditional
    return bet + bet * matches


def play_crown_anchor(profile):
    while True:
        clear_screen()
        title("⚓  К О Р О Н К А   И   Я К О Р Ь", "YELLOW")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("crown_anchor", "📊 Crown & Anchor"), "GRAY"))
        print()
        print(c("3 кости с символами. Ставка на символ: 1 совп.=1:1, 2=2:1, 3=3:1", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("crown_anchor", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter()
            continue
        profile.last_bet["crown_anchor"] = bet

        print(c("Выберите символ:", "YELLOW"))
        for i, s in enumerate(SYMBOLS, 1):
            print(f"  {i}) {s}  {NAMES[s]}")
        choice = read_input(c("👉 Символ (1-6): ", "YELLOW"))
        if choice is None:
            return
        try:
            idx = int(choice.strip()) - 1
            if idx < 0 or idx >= len(SYMBOLS):
                raise ValueError
        except ValueError:
            print(c("❌ Неверный выбор.", "RED"))
            press_enter()
            continue
        symbol = SYMBOLS[idx]

        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        phase("БРОСОК")
        dice = roll_three()
        print("  " + "   ".join(c(f"[ {d} ]", "YELLOW") for d in dice))
        a_sleep(0.3)
        matches = count_symbol(dice, symbol)
        win = payout(symbol, dice, bet)
        profit = win - bet
        profile.balance += win
        profile.record("crown_anchor", bet, win)

        print(c(f"\n  Ваш символ: {symbol} {NAMES[symbol]}  |  Совпадений: {matches}", "BLUE"))
        if win > 0:
            beep(2)
            print(c(f"✅ Выигрыш {money(profit)}!", "GREEN"))
            if matches == 3:
                profile.unlock("ca_jackpot")
        else:
            print(c(f"❌ Нет совпадений. Потеря {money(bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
