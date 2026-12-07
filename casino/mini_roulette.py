"""🎯 Мини-рулетка (0-12) — быстрые раунды, простой стол."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

NUMBERS = list(range(0, 13))
RED = {1, 3, 5, 7, 9, 11}
BLACK = {2, 4, 6, 8, 10, 12}


def spin():
    return random.randint(0, 12)


def color_of(n):
    if n == 0:
        return "GREEN"
    return "RED" if n in RED else "BLACK"


def payout_number(bet, n, amount):
    return amount * 12 if bet == n else 0


def payout_color(bet_color, n, amount):
    c_ = color_of(n)
    if c_ == "GREEN":
        return 0
    return amount * 2 if bet_color == c_ else 0


def payout_parity(bet_even, n, amount):
    if n == 0:
        return 0
    is_even = (n % 2 == 0)
    return amount * 2 if bet_even == is_even else 0


def play_mini_roulette(profile):
    while True:
        clear_screen()
        title("🎯  М И Н И - Р У Л Е Т К А  (0-12)", "GREEN")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("mini_roulette", "📊 Мини-рулетка"), "GRAY"))
        print()
        print(c("Числа 0-12. Ставки: число (11:1), цвет (1:1), чёт/нечёт (1:1).", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("mini_roulette", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter()
            continue
        profile.last_bet["mini_roulette"] = bet

        print(c("Тип ставки: 1) Число  2) Красное/Чёрное  3) Чёт/Нечёт", "YELLOW"))
        choice = read_input(c("👉 Выбор: ", "YELLOW"))
        if choice is None:
            return
        choice = choice.strip()
        bet_kind = None
        if choice == "1":
            n = read_int("Число (0-12): ", 0, 12)
            if n is None:
                continue
            bet_kind = ("number", n)
        elif choice == "2":
            c2 = read_input(c("1) Красное  2) Чёрное: ", "YELLOW"))
            if c2 is None:
                return
            bet_kind = ("color", "RED" if c2.strip() == "1" else "BLACK")
        elif choice == "3":
            c2 = read_input(c("1) Чёт  2) Нечёт: ", "YELLOW"))
            if c2 is None:
                return
            bet_kind = ("parity", c2.strip() == "1")
        else:
            print(c("❌ Неверный выбор.", "RED"))
            press_enter()
            continue

        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        phase("ВРАЩЕНИЕ")
        for _ in range(10):
            n = spin()
            print(f"\r  {c(str(n).center(4), 'GREEN' if n == 0 else ('RED' if n in RED else 'WHITE'))}", end="", flush=True)
            a_sleep(0.08)
        result = spin()
        col = color_of(result)
        print(f"\r  {c(str(result).center(4), 'GREEN' if col=='GREEN' else ('RED' if col=='RED' else 'WHITE'))}   ")
        print(c(f"  Выпало: {result} ({'зелёное' if col=='GREEN' else ('красное' if col=='RED' else 'чёрное')})", "BLUE"))

        win = 0
        if bet_kind[0] == "number":
            win = payout_number(bet_kind[1], result, bet)
            if win > 0:
                profile.unlock("mini_roulette_hit")
        elif bet_kind[0] == "color":
            win = payout_color(bet_kind[1], result, bet)
        else:
            win = payout_parity(bet_kind[1], result, bet)

        profit = win - bet
        profile.balance += win
        profile.record("mini_roulette", bet, win)
        if win > 0:
            beep(2)
            print(c(f"✅ Выигрыш {money(profit)}!", "GREEN"))
        else:
            print(c(f"❌ Проигрыш {money(bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
