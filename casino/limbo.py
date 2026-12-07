"""🎯 Лимбо — выбери целевой множитель, выпади выше цели."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)


def roll_result():
    r = random.random()
    res = 0.99 / (1 - r) if r < 0.9999 else 100.0
    return max(1.0, round(res, 2))


def play_limbo(profile):
    while True:
        clear_screen()
        title("🎯  Л И М Б О", "BLUE")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("limbo", "📊 Лимбо"), "GRAY"))
        print(c("Выберите целевой множитель. Если результат >= цели — победа.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED")); press_enter(); return
        last = profile.last_bet.get("limbo", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0: return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED")); press_enter(); continue
        t_raw = read_input(c("Целевой множитель (1.10 - 50, Enter=2.0): ", "YELLOW"))
        if t_raw is None: return
        t_raw = t_raw.strip()
        try:
            target = float(t_raw) if t_raw else 2.0
        except ValueError:
            print(c("❌ Неверное число.", "RED")); press_enter(); continue
        if target < 1.1 or target > 50:
            print(c("❌ Цель от 1.10 до 50.", "RED")); press_enter(); continue
        profile.last_bet["limbo"] = bet
        profile.balance -= bet
        phase("РОЛЛ")
        result = roll_result()
        a_sleep(0.2)
        print(c(f"  Результат: x{result:.2f}  (цель x{target:.2f})", "YELLOW"))
        if result >= target:
            payout = int(bet * target)
            profile.balance += payout
            profile.record("limbo", bet, payout)
            beep(2)
            print(c(f"✅ Попадание! Выигрыш {money(payout)}", "GREEN"))
            if target >= 10:
                profile.unlock("limbo_hit")
        else:
            profile.record("limbo", bet, 0)
            print(c(f"❌ Мимо. Потеря {money(bet)}.", "RED"))
        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0": return
