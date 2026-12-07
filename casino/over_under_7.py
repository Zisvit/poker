"""🎲 Больше/Меньше 7 — две кости, ставка на сумму."""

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


def roll_two():
    return random.randint(1, 6), random.randint(1, 6)


def outcome(total):
    if total < 7:
        return "under"
    if total > 7:
        return "over"
    return "seven"


def payout(bet_type, total, amount):
    res = outcome(total)
    if bet_type == res:
        if res == "seven":
            return amount + amount * 4
        return amount * 2
    return 0


def show_dice(d1, d2):
    a1, a2 = DICE_ART[d1], DICE_ART[d2]
    for i in range(5):
        print("  " + a1[i] + "  " + a2[i])
    print(c(f"  Сумма: {d1 + d2}", "YELLOW"))


def play_over_under_7(profile):
    while True:
        clear_screen()
        title("🎲  Б О Л Ь Ш Е / М Е Н Ь Ш Е   7", "BLUE")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("over_under_7", "📊 Over/Under 7"), "GRAY"))
        print()
        print(c("Две кости. Ставка: Меньше 7 (1:1) | Ровно 7 (4:1) | Больше 7 (1:1)", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("over_under_7", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter()
            continue
        profile.last_bet["over_under_7"] = bet

        choice = read_input(c("Ставка: 1) Меньше 7  2) Ровно 7  3) Больше 7: ", "YELLOW"))
        if choice is None:
            return
        m = {"1": "under", "2": "seven", "3": "over", "м": "under", "р": "seven", "б": "over"}
        bet_type = m.get((choice or "").strip().lower())
        if not bet_type:
            print(c("❌ Выберите 1, 2 или 3.", "RED"))
            press_enter()
            continue

        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        phase("БРОСОК")
        d1, d2 = roll_two()
        show_dice(d1, d2)
        total = d1 + d2
        win = payout(bet_type, total, bet)
        profit = win - bet
        profile.balance += win
        profile.record("over_under_7", bet, win)

        if win > 0:
            beep(2)
            print(c(f"✅ Выигрыш {money(profit)}!", "GREEN"))
            if total == 7 and bet_type == "seven":
                profile.unlock("over7_lucky7")
        else:
            print(c(f"❌ Проигрыш {money(bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
