"""🌀 Spin & Win — колесо множителей с выбором риска."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

WHEELS = {
    "safe":   [0, 0.5, 0.5, 1, 1, 1, 1.5, 1.5, 2, 2, 3, 5],
    "medium": [0, 0, 0.5, 0.5, 1, 1, 2, 2, 3, 5, 10, 0],
    "risky":  [0, 0, 0, 0, 0.5, 1, 2, 5, 10, 20, 0, 0],
}
LABELS = {"safe": "Безопасное", "medium": "Среднее", "risky": "Рискованное"}


def spin_wheel(mode):
    wheel = WHEELS[mode]
    return random.choice(wheel), wheel


def play_spin_win(profile):
    while True:
        clear_screen()
        title("🌀  S P I N   &   W I N", "BLUE")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("spin_win", "📊 Spin & Win"), "GRAY"))
        print()
        print(c("Колесо множителей. Выберите риск:", "GRAY"))
        for k, name in LABELS.items():
            print(c(f"  {name}: {WHEELS[k]}", "YELLOW"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("spin_win", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter()
            continue
        profile.last_bet["spin_win"] = bet

        choice = read_input(c("Риск: 1) Безопасное 2) Среднее 3) Рискованное: ", "YELLOW"))
        if choice is None:
            return
        mode = {"1": "safe", "2": "medium", "3": "risky"}.get(choice.strip())
        if not mode:
            print(c("❌ Выберите 1-3.", "RED"))
            press_enter()
            continue

        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        phase("ВРАЩЕНИЕ")
        wheel = WHEELS[mode]
        for i in range(14):
            v = random.choice(wheel)
            print(f"\r  {c('🌀 x' + str(v).ljust(5), 'YELLOW')}", end="", flush=True)
            a_sleep(0.07 + i * 0.02)
        mult, _ = spin_wheel(mode)
        print(f"\r  {c('🌀 x' + str(mult).ljust(5), 'GREEN' if mult >= 1 else 'RED')}   ")
        a_sleep(0.2)

        payout = int(bet * mult)
        profit = payout - bet
        profile.balance += payout
        profile.record("spin_win", bet, payout)

        if profit > 0:
            beep(2)
            print(c(f"✅ Выигрыш {money(profit)}! (x{mult}, возврат {money(payout)})", "GREEN"))
            if mult >= 10:
                profile.unlock("spin_x10")
        elif profit == 0:
            print(c("↩️  Возврат ставки.", "YELLOW"))
        else:
            print(c(f"❌ Потеря {money(-profit)} (возврат {money(payout)}).", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
