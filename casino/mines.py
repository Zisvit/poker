"""💣 Мины — открывай клетки, избегай мин, забирай множитель."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

GRID = 5  # 5x5 = 25


def make_field(mines=3, size=25):
    mines = max(1, min(mines, size-1))
    pos = set(random.sample(range(size), mines))
    return pos


def multiplier(opened, mines, size=25):
    # fair-ish growth: product of remaining safe/remaining total
    mult = 1.0
    safe = size - mines
    for i in range(opened):
        mult *= (size - i) / (safe - i)
    # house edge
    return round(mult * 0.97, 4)


def play_mines(profile):
    while True:
        clear_screen()
        title("💣  М И Н Ы", "RED")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("mines", "📊 Мины"), "GRAY"))
        print(c("Поле 5x5. Выберите число мин (1-10). Открывайте клетки, забирайте до взрыва.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED")); press_enter(); return
        last = profile.last_bet.get("mines", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0: return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED")); press_enter(); continue
        mines_n = read_int("Число мин (1-10, Enter=3): ", 1, 10, allow_empty=True, empty_value=3)
        if mines_n is None: return
        profile.last_bet["mines"] = bet
        profile.balance -= bet
        field = make_field(mines_n, GRID*GRID)
        opened = set()
        safe_total = GRID*GRID - mines_n
        bust = False
        while True:
            # show grid
            print()
            header = "    " + " ".join(f"{i+1:2}" for i in range(GRID))
            print(c(header, "BLUE"))
            for r in range(GRID):
                row = []
                for col in range(GRID):
                    idx = r*GRID+col
                    if idx in opened:
                        row.append(c("💎", "GREEN"))
                    else:
                        row.append("⬜")
                print(f" {r+1:2} " + " ".join(row))
            mlt = multiplier(len(opened), mines_n) if opened else 1.0
            cur = int(bet * mlt)
            print(c(f"  Открыто: {len(opened)}/{safe_total}  Множитель: x{mlt:.2f}  Текущий выигрыш: {money(cur)}", "YELLOW"))
            if len(opened) >= safe_total:
                profile.balance += cur
                profile.record("mines", bet, cur)
                beep(2)
                print(c(f"🎉 Все безопасные клетки! Выигрыш {money(cur)}", "GREEN"))
                if len(opened) >= 5: profile.unlock("mines_clean")
                break
            cmd = read_input(c("  Клетка (ряд столбец, напр. 2 3), C-забрать, Q-выход: ", "YELLOW"))
            if cmd is None or cmd.strip().lower() in ('q','й'):
                if opened:
                    profile.balance += cur
                    profile.record("mines", bet, cur)
                    print(c(f"✅ Забрано {money(cur)}", "GREEN"))
                    if len(opened) >= 5: profile.unlock("mines_clean")
                else:
                    # treat as loss of bet? return bet
                    profile.balance += bet
                    profile.record("mines", bet, bet)
                    print(c("↩️  Ставка возвращена.", "GRAY"))
                break
            if cmd.strip().lower() in ('c','с'):
                if not opened:
                    print(c("Откройте хотя бы одну клетку.", "RED")); continue
                profile.balance += cur
                profile.record("mines", bet, cur)
                beep()
                print(c(f"✅ Забрано {money(cur)}", "GREEN"))
                if len(opened) >= 5: profile.unlock("mines_clean")
                break
            parts = cmd.replace(',', ' ').split()
            if len(parts) != 2 or not all(p.isdigit() for p in parts):
                print(c("Введите: ряд столбец (например 1 5)", "RED")); continue
            r, col = int(parts[0])-1, int(parts[1])-1
            if not (0 <= r < GRID and 0 <= col < GRID):
                print(c("Вне поля.", "RED")); continue
            idx = r*GRID+col
            if idx in opened:
                print(c("Уже открыто.", "RED")); continue
            if idx in field:
                # reveal
                print()
                header = "    " + " ".join(f"{i+1:2}" for i in range(GRID))
                print(c(header, "BLUE"))
                for rr in range(GRID):
                    row = []
                    for cc in range(GRID):
                        i2 = rr*GRID+cc
                        if i2 == idx: row.append("💥")
                        elif i2 in field: row.append("💣")
                        elif i2 in opened: row.append(c("💎","GREEN"))
                        else: row.append("⬜")
                    print(f" {rr+1:2} " + " ".join(row))
                profile.record("mines", bet, 0)
                print(c(f"💥 МИНА! Потеря {money(bet)}.", "RED"))
                bust = True
                break
            opened.add(idx)
            beep()
        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0": return
