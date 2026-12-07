"""🔢 Кено — выбери числа, лови совпадения из 20 выпавших."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

# Таблицы выплат: spots -> {hits: multiplier}
PAYOUT_TABLE = {
    2: {2: 7},
    3: {2: 2, 3: 20},
    4: {2: 1, 3: 5, 4: 50},
    5: {3: 2, 4: 10, 5: 150},
    6: {3: 1, 4: 5, 5: 50, 6: 500},
    7: {3: 1, 4: 3, 5: 15, 6: 150, 7: 1000},
    8: {4: 2, 5: 10, 6: 50, 7: 400, 8: 2000},
    9: {4: 1, 5: 5, 6: 25, 7: 100, 8: 1000, 9: 5000},
    10: {4: 1, 5: 3, 6: 10, 7: 50, 8: 500, 9: 2000, 10: 10000},
}


def draw_numbers(count=20, pool=80):
    return sorted(random.sample(range(1, pool + 1), count))


def count_hits(picks, drawn):
    return len(set(picks) & set(drawn))


def payout_mult(spots, hits):
    table = PAYOUT_TABLE.get(spots, {})
    return table.get(hits, 0)


def parse_picks(text, spots, pool=80):
    nums = []
    for tok in text.replace(",", " ").split():
        if tok.isdigit():
            n = int(tok)
            if 1 <= n <= pool:
                nums.append(n)
    # unique, preserve order
    seen = set()
    out = []
    for n in nums:
        if n not in seen:
            seen.add(n)
            out.append(n)
    if len(out) != spots:
        return None
    return sorted(out)


def quick_pick(spots, pool=80):
    return sorted(random.sample(range(1, pool + 1), spots))


def format_board(picks, drawn, pool=80, cols=10):
    pick_set = set(picks)
    draw_set = set(drawn)
    lines = []
    for row in range(0, pool, cols):
        cells = []
        for n in range(row + 1, row + cols + 1):
            if n in pick_set and n in draw_set:
                cells.append(c(f"[{n:2d}]", "GREEN"))
            elif n in draw_set:
                cells.append(c(f" {n:2d} ", "YELLOW"))
            elif n in pick_set:
                cells.append(c(f"({n:2d})", "BLUE"))
            else:
                cells.append(c(f" {n:2d} ", "GRAY"))
        lines.append(" ".join(cells))
    return lines


def play_keno(profile):
    while True:
        clear_screen()
        title("🔢  К Е Н О", "BLUE")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("keno", "📊 Кено"), "GRAY"))
        print()
        print(c("Выберите 2–10 номеров из 80. Казино вытягивает 20 шаров.", "GRAY"))
        print(c("Совпадения = выигрыш. Чем больше совпадений — тем больше выплата.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("keno", 0)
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
        profile.last_bet["keno"] = bet

        spots = read_int("Сколько номеров выбираете? (2-10): ", 2, 10)
        if spots is None:
            return
        print(c(f"Введите {spots} номеров через пробел, или Enter для Quick Pick:", "YELLOW"))
        raw = read_input("👉 Номера: ")
        if raw is None:
            return
        raw = raw.strip()
        if raw == "":
            picks = quick_pick(spots)
            print(c(f"Quick Pick: {' '.join(str(n) for n in picks)}", "BLUE"))
        else:
            picks = parse_picks(raw, spots)
            if picks is None:
                print(c(f"❌ Нужно ровно {spots} уникальных чисел от 1 до 80.", "RED"))
                press_enter()
                continue

        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        phase("РОЗЫГРЫШ")
        drawn = draw_numbers()
        a_sleep(0.3)
        print(c("Выпавшие номера: " + " ".join(str(n) for n in drawn), "YELLOW"))
        print()
        for line in format_board(picks, drawn):
            print("  " + line)
        print()
        print(c("  [XX] ваш + выпал  (XX) ваш  XX выпал", "GRAY"))

        hits = count_hits(picks, drawn)
        mult = payout_mult(spots, hits)
        payout = bet * mult
        profit = payout - bet
        profile.balance += payout
        profile.record("keno", bet, payout)

        phase("ИТОГ")
        print(c(f"Совпадений: {hits} из {spots}", "BLUE"))
        if mult > 0:
            beep(2)
            print(c(f"✅ Выигрыш {money(payout)} (x{mult})! Прибыль {money(profit)}", "GREEN"))
            if hits >= 7:
                profile.unlock("keno_big")
        else:
            print(c(f"❌ Нет выигрыша. Потеря {money(bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
