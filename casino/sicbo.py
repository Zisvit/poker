"""🎲 Сик Бо — три кости, ставки на сумму/комбинации."""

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


def dice_total(dice):
    return sum(dice)


def is_triple(dice):
    return dice[0] == dice[1] == dice[2]


def is_double(dice):
    return len(set(dice)) == 2


def show_dice(dice):
    arts = [DICE_ART[d] for d in dice]
    for i in range(5):
        print("  " + "  ".join(a[i] for a in arts))
    print(c(f"  Сумма: {sum(dice)}", "YELLOW"))


# Выплаты (множитель возврата включая ставку не включаем — это чистый profit mult+1)
# Возвращаем (multiplier_total_return, label)
BET_TYPES = {
    "small": "Малое (4-10), кроме трипла (1:1)",
    "big": "Большое (11-17), кроме трипла (1:1)",
    "odd": "Нечёт (кроме трипла) (1:1)",
    "even": "Чёт (кроме трипла) (1:1)",
    "specific_triple": "Конкретный трипл (180:1)",
    "any_triple": "Любой трипл (30:1)",
    "total": "Конкретная сумма (по таблице)",
    "single": "Число выпадет на кубиках (1/2/3 совпадения)",
}


TOTAL_PAYOUTS = {
    4: 60, 17: 60,
    5: 30, 16: 30,
    6: 17, 15: 17,
    7: 12, 14: 12,
    8: 8, 13: 8,
    9: 6, 12: 6,
    10: 6, 11: 6,
}


def resolve_bet(bet, dice):
    """Возвращает коэффициент возврата (0 = проигрыш, 1 = push/return, 2 = 1:1 и т.д.)."""
    total = dice_total(dice)
    triple = is_triple(dice)
    kind = bet["kind"]

    if kind == "small":
        return 2.0 if (4 <= total <= 10 and not triple) else 0.0
    if kind == "big":
        return 2.0 if (11 <= total <= 17 and not triple) else 0.0
    if kind == "odd":
        return 2.0 if (total % 2 == 1 and not triple) else 0.0
    if kind == "even":
        return 2.0 if (total % 2 == 0 and not triple) else 0.0
    if kind == "any_triple":
        return 31.0 if triple else 0.0
    if kind == "specific_triple":
        return 181.0 if (triple and dice[0] == bet["number"]) else 0.0
    if kind == "total":
        if triple:
            # суммы 3 и 18 — это триплы, но конкретная сумма 3/18 не выплачивается по total
            pass
        if total == bet["number"]:
            return float(TOTAL_PAYOUTS[total] + 1)
        return 0.0
    if kind == "single":
        count = sum(1 for d in dice if d == bet["number"])
        if count == 1:
            return 2.0
        if count == 2:
            return 3.0
        if count == 3:
            return 4.0
        return 0.0
    return 0.0


def play_sicbo(profile):
    while True:
        clear_screen()
        title("🎲  С И К   Б О", "RED")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("sicbo", "📊 Сик Бо"), "GRAY"))
        print()
        for line in frame([
            "1) Малое (4-10) 1:1   2) Большое (11-17) 1:1",
            "3) Нечёт 1:1          4) Чёт 1:1",
            "5) Конкретная сумма (4/17=60:1 ... 10/11=6:1)",
            "6) Любой трипл 30:1   7) Конкретный трипл 180:1",
            "8) Число на кубиках (1 совп.=1:1, 2=2:1, 3=3:1)",
        ], title="│ СТАВКИ │", color="WHITE", width=66):
            print(line)
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("sicbo", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet_amt = read_int(
            f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter = {default}, 0 — выход): ",
            0, profile.balance, allow_empty=True, empty_value=default,
        )
        if bet_amt is None or bet_amt == 0:
            return
        if bet_amt < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter()
            continue
        profile.last_bet["sicbo"] = bet_amt

        choice = read_input(c("Тип ставки (1-8): ", "YELLOW"))
        if choice is None:
            return
        choice = choice.strip()
        bet = None
        if choice == "1":
            bet = {"kind": "small", "label": "Малое (4-10)"}
        elif choice == "2":
            bet = {"kind": "big", "label": "Большое (11-17)"}
        elif choice == "3":
            bet = {"kind": "odd", "label": "Нечёт"}
        elif choice == "4":
            bet = {"kind": "even", "label": "Чёт"}
        elif choice == "5":
            n = read_int("Сумма (4-17): ", 4, 17)
            if n is None:
                continue
            bet = {"kind": "total", "number": n, "label": f"Сумма {n}"}
        elif choice == "6":
            bet = {"kind": "any_triple", "label": "Любой трипл"}
        elif choice == "7":
            n = read_int("Какой трипл? (1-6): ", 1, 6)
            if n is None:
                continue
            bet = {"kind": "specific_triple", "number": n, "label": f"Трипл {n}-{n}-{n}"}
        elif choice == "8":
            n = read_int("Какое число? (1-6): ", 1, 6)
            if n is None:
                continue
            bet = {"kind": "single", "number": n, "label": f"Число {n}"}
        else:
            print(c("❌ Неверный выбор.", "RED"))
            press_enter()
            continue

        profile.balance -= bet_amt
        if bet_amt >= 1000:
            profile.unlock("high_roller")

        phase("БРОСОК")
        dice = roll_dice()
        show_dice(dice)
        a_sleep(0.4)

        mult = resolve_bet(bet, dice)
        payout = int(bet_amt * mult)
        profit = payout - bet_amt
        profile.balance += payout
        profile.record("sicbo", bet_amt, payout)

        print(c(f"\nСтавка: {bet['label']}", "BLUE"))
        if mult > 0:
            beep(2)
            print(c(f"✅ Выигрыш {money(profit)}! Возврат {money(payout)}.", "GREEN"))
            if bet["kind"] in ("specific_triple", "any_triple") and is_triple(dice):
                profile.unlock("sicbo_triple")
        else:
            print(c(f"❌ Проигрыш {money(bet_amt)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
