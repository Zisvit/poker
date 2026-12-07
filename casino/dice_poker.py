"""🎲 Покер на костях — 5 костей, 2 переброса, выплаты по комбинациям."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

PAYOUTS = {
    "five": 50,
    "four": 15,
    "full_house": 8,
    "straight": 6,
    "three": 3,
    "two_pair": 2,
    "pair": 1,
    "nothing": 0,
}
NAMES = {
    "five": "Покер (5 одинаковых)",
    "four": "Каре",
    "full_house": "Фулл-хаус",
    "straight": "Стрит",
    "three": "Тройка",
    "two_pair": "Две пары",
    "pair": "Пара",
    "nothing": "Нет комбинации",
}


def roll_dice(n=5):
    return [random.randint(1, 6) for _ in range(n)]


def evaluate_dice(dice):
    counts = {}
    for d in dice:
        counts[d] = counts.get(d, 0) + 1
    vals = sorted(counts.values(), reverse=True)
    uniq = sorted(set(dice))
    is_straight = (uniq == [1, 2, 3, 4, 5] or uniq == [2, 3, 4, 5, 6])
    if vals == [5]:
        return "five"
    if vals == [4, 1]:
        return "four"
    if vals == [3, 2]:
        return "full_house"
    if is_straight:
        return "straight"
    if vals == [3, 1, 1]:
        return "three"
    if vals == [2, 2, 1]:
        return "two_pair"
    if vals == [2, 1, 1, 1]:
        return "pair"
    return "nothing"


def format_dice(dice, holds=None):
    holds = holds or set()
    parts = []
    for i, d in enumerate(dice):
        tag = c("H", "GREEN") if i in holds else " "
        parts.append(f"[{d}]{tag}")
    return " ".join(parts)


def play_dice_poker(profile):
    while True:
        clear_screen()
        title("🎲  П О К Е Р   Н А   К О С Т Я Х", "PURPLE")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("dice_poker", "📊 Покер на костях"), "GRAY"))
        print()
        print(c("5 костей, 2 переброса. Пара 1:1 ... Покер 50:1.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("dice_poker", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter()
            continue
        profile.last_bet["dice_poker"] = bet
        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        dice = roll_dice()
        holds = set()
        for reroll in range(3):
            phase("БРОСОК" if reroll == 0 else f"ПЕРЕБРОС {reroll}/2")
            print("  " + "  ".join(f"({i+1}) {d}" for i, d in enumerate(dice)))
            key = evaluate_dice(dice)
            print(c(f"  Комбинация: {NAMES[key]}", "BLUE"))
            if reroll == 2:
                break
            raw = read_input(c("Какие оставить? (номера через пробел, Enter — перебросить все, 'all' — оставить все): ", "YELLOW"))
            if raw is None:
                profile.balance += bet
                return
            raw = raw.strip().lower()
            if raw in ("all", "все", "всё"):
                break
            holds = set()
            for tok in raw.replace(",", " ").split():
                if tok.isdigit() and 1 <= int(tok) <= 5:
                    holds.add(int(tok) - 1)
            for i in range(5):
                if i not in holds:
                    dice[i] = random.randint(1, 6)
            if len(holds) == 5:
                break

        key = evaluate_dice(dice)
        mult = PAYOUTS[key]
        payout = bet * mult
        profit = payout - bet
        profile.balance += payout
        profile.record("dice_poker", bet, payout)

        phase("ИТОГ")
        print("  " + "  ".join(f"[{d}]" for d in dice))
        print(c(f"  {NAMES[key]}", "BLUE"))
        if mult > 0:
            beep(2)
            print(c(f"✅ Выигрыш {money(profit)} (x{mult})", "GREEN"))
            if key == "five":
                profile.unlock("dice_poker_five")
        else:
            print(c(f"❌ Потеря {money(bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
