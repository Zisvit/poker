"""🚀 Краш — множитель растёт, забери до обвала."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)


def crash_point():
    # common crash distribution: 1/(1-r), with house edge
    r = random.random()
    point = 0.99 / (1 - r) if r < 0.9999 else 100.0
    return max(1.0, round(point, 2))


def play_crash(profile):
    while True:
        clear_screen()
        title("🚀  К Р А Ш", "CYAN")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("crash", "📊 Краш"), "GRAY"))
        print(c("Множитель растёт. Успей забрать до краша! (авто-кэшаут по цели)", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED")); press_enter(); return
        last = profile.last_bet.get("crash", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0: return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED")); press_enter(); continue
        target_raw = read_input(c("Цель авто-кэшаута (например 2.0, Enter=2.0): ", "YELLOW"))
        if target_raw is None: return
        target_raw = target_raw.strip()
        try:
            target = float(target_raw) if target_raw else 2.0
        except ValueError:
            print(c("❌ Неверное число.", "RED")); press_enter(); continue
        if target < 1.01 or target > 100:
            print(c("❌ Цель от 1.01 до 100.", "RED")); press_enter(); continue
        profile.last_bet["crash"] = bet
        profile.balance -= bet
        point = crash_point()
        phase("ПОЛЁТ")
        cur = 1.0
        cashed = False
        while cur < point:
            cur = round(cur + 0.05 + cur*0.02, 2)
            if cur >= target and target <= point:
                cur = target
                payout = int(bet * cur)
                profile.balance += payout
                profile.record("crash", bet, payout)
                beep(2)
                print(c(f"  🚀 x{cur:.2f} — КЭШАУТ! Выигрыш {money(payout)}", "GREEN"))
                if cur >= 10:
                    profile.unlock("crash_moon")
                cashed = True
                break
            print(f"\r  🚀 x{cur:.2f}  (цель x{target:.2f})   ", end='', flush=True)
            a_sleep(0.06)
            if cur >= 15:  # visual cap
                cur = min(cur, point)
                break
        if not cashed:
            # if reached point before target
            print(f"\r  💥 КРАШ на x{point:.2f}!                ")
            profile.record("crash", bet, 0)
            print(c(f"❌ Не успели. Потеря {money(bet)}.", "RED"))
        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0": return
