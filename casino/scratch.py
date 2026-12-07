"""🎫 Скретч-карты — мгновенная лотерея с разными билетами."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

# Каждый билет: (name, cost, prizes_weights)
# prizes_weights: list of (multiplier_of_cost, weight)
TICKETS = [
    {
        "name": "Бронзовый",
        "cost": 50,
        "prizes": [(0, 55), (1, 25), (2, 12), (5, 6), (10, 2)],
    },
    {
        "name": "Серебряный",
        "cost": 100,
        "prizes": [(0, 58), (1, 22), (2, 10), (5, 6), (10, 3), (25, 1)],
    },
    {
        "name": "Золотой",
        "cost": 250,
        "prizes": [(0, 60), (1, 20), (2, 10), (5, 5), (10, 3), (25, 1.5), (50, 0.5)],
    },
    {
        "name": "Платиновый",
        "cost": 500,
        "prizes": [(0, 62), (1, 18), (2, 9), (5, 5), (10, 3), (25, 2), (50, 0.8), (100, 0.2)],
    },
]

SYMBOLS = ["🍒", "🍋", "🔔", "⭐", "💎", "7️⃣", "🍀"]


def weighted_pick(prizes):
    total = sum(w for _, w in prizes)
    r = random.random() * total
    acc = 0
    for mult, w in prizes:
        acc += w
        if r <= acc:
            return mult
    return prizes[-1][0]


def scratch_ticket(ticket):
    """Возвращает (multiplier, grid_symbols, win_positions)."""
    mult = weighted_pick(ticket["prizes"])
    grid = [random.choice(SYMBOLS) for _ in range(9)]
    win_positions = set()
    if mult > 0:
        # place 3 matching symbols in a row pattern
        sym = random.choice(SYMBOLS[:5])  # nicer symbols
        line = random.choice([
            [0, 1, 2], [3, 4, 5], [6, 7, 8],
            [0, 3, 6], [1, 4, 7], [2, 5, 8],
            [0, 4, 8], [2, 4, 6],
        ])
        for i in line:
            grid[i] = sym
            win_positions.add(i)
    return mult, grid, win_positions


def reveal_grid(grid, revealed, win_positions):
    lines = []
    for row in range(3):
        cells = []
        for col in range(3):
            i = row * 3 + col
            if i in revealed:
                sym = grid[i]
                if i in win_positions:
                    cells.append(c(f"[{sym}]", "GREEN"))
                else:
                    cells.append(f" {sym} ")
            else:
                cells.append(c("[▒▒]", "GRAY"))
        lines.append("  " + " ".join(cells))
    return "\n".join(lines)


def play_scratch(profile):
    while True:
        clear_screen()
        title("🎫  С К Р Е Т Ч - К А Р Т Ы", "YELLOW")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("scratch", "📊 Скретч-карты"), "GRAY"))
        print()
        for i, t in enumerate(TICKETS, 1):
            max_mult = max(m for m, _ in t["prizes"])
            print(f"  {i}) {t['name']:<12} цена {money(t['cost']):>5}   макс x{max_mult}")
        print("  0) Назад")
        print()
        if profile.balance < min(t["cost"] for t in TICKETS):
            print(c("💥 Недостаточно денег даже на самый дешёвый билет!", "RED"))
            press_enter()
            return

        choice = read_int("👉 Выберите билет (1-4, 0 выход): ", 0, 4)
        if choice is None or choice == 0:
            return
        ticket = TICKETS[choice - 1]
        cost = ticket["cost"]
        if profile.balance < cost:
            print(c(f"❌ Нужен баланс минимум {money(cost)}.", "RED"))
            press_enter()
            continue

        profile.balance -= cost
        if cost >= 1000:
            profile.unlock("high_roller")

        mult, grid, win_positions = scratch_ticket(ticket)
        payout = cost * mult

        revealed = set()
        phase(f"БИЛЕТ: {ticket['name']} ({money(cost)})")
        print(c("  Открываем билет...", "GRAY"))
        a_sleep(0.3)
        # reveal one by one
        for i in range(9):
            revealed.add(i)
            clear_screen()
            title("🎫  С К Р Е Т Ч - К А Р Т Ы", "YELLOW")
            print(c(f"💰 Баланс: {money(profile.balance)}  |  Билет: {ticket['name']} ({money(cost)})", "GREEN"))
            print()
            print(reveal_grid(grid, revealed, win_positions))
            a_sleep(0.15)

        print()
        profit = payout - cost
        profile.balance += payout
        profile.record("scratch", cost, payout)
        if mult > 0:
            beep(2)
            print(c(f"✅ Выигрыш! x{mult} = {money(payout)} (прибыль {money(profit)})", "GREEN"))
            if mult >= 50:
                profile.unlock("scratch_jackpot")
        else:
            print(c(f"❌ Без выигрыша. Потеря {money(cost)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
