"""🪙 Coin Flip — орёл/решка, серия с нарастающим выигрышем."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

SIDES = ["heads", "tails"]
NAMES = {"heads": "Орёл", "tails": "Решка"}
ICONS = {"heads": "🦅", "tails": "🌕"}


def flip():
    return random.choice(SIDES)


def series_multiplier(streak):
    table = {0: 1.0, 1: 1.9, 2: 3.8, 3: 7.5, 4: 15.0, 5: 30.0}
    return table.get(streak, 30.0)


def play_coin_flip(profile):
    while True:
        clear_screen()
        title("🪙  К О И Н   Ф Л И П", "YELLOW")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("coin_flip", "📊 Коин-флип"), "GRAY"))
        print()
        print(c("Угадай Орёл/Решка. Серия до 5: x1.9, x3.8, x7.5, x15, x30. Забирай в любой момент.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("coin_flip", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter()
            continue
        profile.last_bet["coin_flip"] = bet
        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        streak = 0
        cashed = False
        while True:
            if streak > 0:
                print(c(f"  Серия {streak}, текущий выигрыш: {money(int(bet * series_multiplier(streak)))}", "YELLOW"))
            raw = read_input(c("  (O) Орёл  (T) Решка" + ("  (C) Забрать" if streak > 0 else "") + ": ", "YELLOW"))
            if raw is None:
                if streak > 0:
                    payout = int(bet * series_multiplier(streak))
                    profile.balance += payout
                    profile.record("coin_flip", bet, payout)
                else:
                    profile.record("coin_flip", bet, 0)
                cashed = True
                break
            cmd = raw.strip().lower()
            if cmd in ("c", "с", "cash") and streak > 0:
                payout = int(bet * series_multiplier(streak))
                profile.balance += payout
                profile.record("coin_flip", bet, payout)
                beep()
                print(c(f"✅ Забрано {money(payout)} (прибыль {money(payout-bet)})", "GREEN"))
                if streak >= 5:
                    profile.unlock("coin_streak")
                cashed = True
                break
            guess = None
            if cmd in ("o", "о", "h", "heads", "орел", "орёл"):
                guess = "heads"
            elif cmd in ("t", "т", "tails", "решка"):
                guess = "tails"
            if not guess:
                print(c("  Введите O/T" + (" или C" if streak > 0 else ""), "RED"))
                continue
            result = flip()
            print(c(f"  Монета: {ICONS[result]} {NAMES[result]}", "BLUE"))
            a_sleep(0.2)
            if result == guess:
                streak += 1
                beep()
                print(c(f"  ✅ Угадали! Серия {streak}, множитель x{series_multiplier(streak)}", "GREEN"))
                if streak >= 5:
                    profile.unlock("coin_streak")
                if streak >= 5:
                    payout = int(bet * series_multiplier(streak))
                    profile.balance += payout
                    profile.record("coin_flip", bet, payout)
                    print(c(f"  Максимальная серия! Выплата {money(payout)}", "GREEN"))
                    cashed = True
                    break
            else:
                print(c(f"  ❌ Не угадали. Серия прервана на {streak}.", "RED"))
                profile.record("coin_flip", bet, 0)
                cashed = True
                break
        if not cashed:
            profile.record("coin_flip", bet, 0)

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
