"""🎲 Чак-а-лак — три кости, ставка на число 1-6."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

DICE_ART = {
    1: ["┌─────┐", "│     │", "│  ●  │", "│     │", "└─────┘"],
    2: ["┌─────┐", "│ ●   │", "│     │", "│   ● │", "└─────┘"],
    3: ["┌─────┐", "│ ●   │", "│  ●  │", "│   ● │", "└─────┘"],
    4: ["┌─────┐", "│ ● ● │", "│     │", "│ ● ● │", "└─────┘"],
    5: ["┌─────┐", "│ ● ● │", "│  ●  │", "│ ● ● │", "└─────┘"],
    6: ["┌─────┐", "│ ● ● │", "│ ● ● │", "│ ● ● │", "└─────┘"],
}


def roll_dice():
    return [random.randint(1, 6) for _ in range(3)]


def count_matches(dice, number):
    return sum(1 for d in dice if d == number)


def payout_for(number, dice, bet):
    """Возврат (включая ставку) по правилам Chuck-a-Luck."""
    matches = count_matches(dice, number)
    if matches == 0:
        return 0
    # 1 match = 1:1, 2 = 2:1, 3 = 10:1 (common casino variant)
    mult = {1: 1, 2: 2, 3: 10}[matches]
    return bet + bet * mult


def show_dice(dice):
    arts = [DICE_ART[d] for d in dice]
    for i in range(5):
        print("  " + "  ".join(a[i] for a in arts))
    print(c(f"  Выпало: {dice[0]}, {dice[1]}, {dice[2]}", "YELLOW"))


def play_chuck_a_luck(profile):
    while True:
        clear_screen()
        title("🎲  Ч А К - А - Л А К", "GREEN")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("chuck_a_luck", "📊 Чак-а-лак"), "GRAY"))
        print()
        print(c("Ставка на число 1-6. Бросают 3 кости.", "GRAY"))
        print(c("1 совпадение = 1:1, 2 = 2:1, 3 = 10:1", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("chuck_a_luck", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(
            f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter = {default}, 0 — выход): ",
            0, profile.balance, allow_empty=True, empty_value=default,
        )
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter()
            continue
        profile.last_bet["chuck_a_luck"] = bet

        number = read_int("На какое число ставите? (1-6): ", 1, 6)
        if number is None:
            return

        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        phase("БРОСОК")
        dice = roll_dice()
        show_dice(dice)
        a_sleep(0.3)

        matches = count_matches(dice, number)
        payout = payout_for(number, dice, bet)
        profit = payout - bet
        profile.balance += payout
        profile.record("chuck_a_luck", bet, payout)

        print(c(f"\n  Ваше число: {number}  |  Совпадений: {matches}", "BLUE"))
        if payout > 0:
            beep(2)
            mult = {1: 1, 2: 2, 3: 10}[matches]
            print(c(f"✅ Выигрыш {money(profit)}! (x{mult})", "GREEN"))
        else:
            print(c(f"❌ Нет совпадений. Потеря {money(bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
