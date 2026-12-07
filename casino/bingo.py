"""🎱 Мини-Бинго — билет 3x3, розыгрыш номеров, линия = выигрыш."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)


def make_ticket():
    nums = random.sample(range(1, 31), 9)
    return [nums[i*3:(i+1)*3] for i in range(3)]


def draw_numbers(count=15, pool=30):
    return random.sample(range(1, pool+1), count)


def check_bingo(ticket, drawn):
    d = set(drawn)
    lines = 0
    # rows
    for row in ticket:
        if all(n in d for n in row):
            lines += 1
    # cols
    for col in range(3):
        if all(ticket[r][col] in d for r in range(3)):
            lines += 1
    # diagonals
    if all(ticket[i][i] in d for i in range(3)):
        lines += 1
    if all(ticket[i][2-i] in d for i in range(3)):
        lines += 1
    return lines


def payout_mult(lines):
    return {0:0, 1:2, 2:5, 3:15, 4:50}.get(lines, 100)


def format_ticket(ticket, drawn):
    d = set(drawn)
    out = []
    for row in ticket:
        cells = []
        for n in row:
            if n in d:
                cells.append(c(f"[{n:2d}]", "GREEN"))
            else:
                cells.append(c(f" {n:2d} ", "GRAY"))
        out.append("  " + " ".join(cells))
    return "\n".join(out)


def play_bingo(profile):
    while True:
        clear_screen()
        title("🎱  М И Н И - Б И Н Г О", "BLUE")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("bingo", "📊 Бинго"), "GRAY"))
        print(c("Билет 3x3 (числа 1-30). Розыгрыш 15 номеров. Линия = выигрыш.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED")); press_enter(); return
        last = profile.last_bet.get("bingo", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED")); press_enter(); continue
        profile.last_bet["bingo"] = bet
        profile.balance -= bet
        ticket = make_ticket()
        drawn = draw_numbers()
        phase("ВАШ БИЛЕТ")
        print(format_ticket(ticket, drawn))
        print(c("\nВыпавшие номера: " + " ".join(str(n) for n in sorted(drawn)), "YELLOW"))
        lines = check_bingo(ticket, drawn)
        mult = payout_mult(lines)
        payout = bet * mult
        profile.balance += payout
        profile.record("bingo", bet, payout)
        if lines > 0:
            beep(2)
            profile.unlock("bingo_line")
            print(c(f"\n✅ Линий: {lines}! Выигрыш {money(payout)} (x{mult})", "GREEN"))
        else:
            print(c(f"\n❌ Нет линий. Потеря {money(bet)}.", "RED"))
        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
