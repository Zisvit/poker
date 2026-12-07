"""🤺 Дуэль костей — игрок против дилера, 2 кости, старшая сумма выигрывает."""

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


def roll_pair():
    return random.randint(1, 6), random.randint(1, 6)


def score_pair(d1, d2):
    # doubles beat non-doubles with same-ish feel? keep simple: total, tie-break by max
    total = d1 + d2
    is_double = d1 == d2
    return (1 if is_double else 0, total, max(d1, d2))


def compare_pairs(p, d):
    sp, sd = score_pair(*p), score_pair(*d)
    if sp > sd:
        return 1
    if sp < sd:
        return -1
    return 0


def show_pair(label, d1, d2, color):
    a1, a2 = DICE_ART[d1], DICE_ART[d2]
    print(c(f"  {label}:", color))
    for i in range(5):
        print("  " + a1[i] + "  " + a2[i])
    tag = " ДУБЛЬ!" if d1 == d2 else ""
    print(c(f"  Сумма: {d1+d2}{tag}", color))


def play_dice_duel(profile):
    streak = 0
    while True:
        clear_screen()
        title("🤺  Д У Э Л Ь   К О С Т Е Й", "RED")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("dice_duel", "📊 Дуэль костей"), "GRAY"))
        print()
        print(c("Вы бросаете 2 кости против дилера. Дубль бьёт обычную сумму.", "GRAY"))
        print(c("Победа 1:1, ничья — возврат.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("dice_duel", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter()
            continue
        profile.last_bet["dice_duel"] = bet
        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        phase("БРОСОК")
        player = roll_pair()
        dealer = roll_pair()
        show_pair("Вы", *player, "GREEN")
        print()
        show_pair("Дилер", *dealer, "YELLOW")

        res = compare_pairs(player, dealer)
        if res > 0:
            payout = bet * 2
            profile.balance += payout
            profile.record("dice_duel", bet, payout)
            streak += 1
            beep(2)
            print(c(f"\n✅ Победа! +{money(bet)} (серия {streak})", "GREEN"))
            if streak >= 3:
                profile.unlock("dice_duel_streak")
        elif res == 0:
            profile.balance += bet
            profile.record("dice_duel", bet, bet)
            print(c("\n↩️  Ничья. Ставка возвращена.", "YELLOW"))
        else:
            profile.record("dice_duel", bet, 0)
            streak = 0
            print(c(f"\n❌ Дилер выиграл. Потеря {money(bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
