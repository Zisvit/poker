"""🎡 Колесо фортуны (Money Wheel / Big Six) — ставка на сектор."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

# 54 сегмента как в классическом Big Six
SEGMENTS = (
    ["1"] * 24 +
    ["2"] * 15 +
    ["5"] * 7 +
    ["10"] * 4 +
    ["20"] * 2 +
    ["JOKER"] * 1 +
    ["CASINO"] * 1
)

PAYOUTS = {"1": 1, "2": 2, "5": 5, "10": 10, "20": 20, "JOKER": 45, "CASINO": 45}
LABELS = {
    "1": "1 (1:1)", "2": "2 (2:1)", "5": "5 (5:1)",
    "10": "10 (10:1)", "20": "20 (20:1)",
    "JOKER": "JOKER (45:1)", "CASINO": "CASINO (45:1)",
}


def spin_wheel():
    return random.choice(SEGMENTS)


def wheel_payout(bet_symbol, result_symbol, amount):
    if bet_symbol == result_symbol:
        return amount + amount * PAYOUTS[result_symbol]
    return 0


def play_money_wheel(profile):
    while True:
        clear_screen()
        title("🎡  К О Л Е С О   Ф О Р Т У Н Ы", "YELLOW")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("money_wheel", "📊 Колесо"), "GRAY"))
        print()
        print(c("Ставка на сектор. Колесо из 54 сегментов.", "GRAY"))
        print(c("1(x24) 2(x15) 5(x7) 10(x4) 20(x2) JOKER(x1) CASINO(x1)", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("money_wheel", 0)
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
        profile.last_bet["money_wheel"] = bet

        print(c("Выберите сектор:", "YELLOW"))
        print("  1) 1 (1:1)   2) 2 (2:1)   3) 5 (5:1)   4) 10 (10:1)")
        print("  5) 20 (20:1) 6) JOKER (45:1)  7) CASINO (45:1)")
        choice = read_input(c("👉 Сектор (1-7): ", "YELLOW"))
        if choice is None:
            return
        mapping = {"1": "1", "2": "2", "3": "5", "4": "10", "5": "20", "6": "JOKER", "7": "CASINO"}
        pick = mapping.get(choice.strip())
        if not pick:
            print(c("❌ Неверный выбор.", "RED"))
            press_enter()
            continue

        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        phase("ВРАЩЕНИЕ")
        # simple animation
        for i in range(12):
            sym = random.choice(SEGMENTS)
            color = "GREEN" if sym in ("JOKER", "CASINO") else "YELLOW"
            print(f"\r  {c('🎡 ' + sym.center(7), color)}", end="", flush=True)
            a_sleep(0.08 + i * 0.02)
        result = spin_wheel()
        color = "GREEN" if result in ("JOKER", "CASINO") else "YELLOW"
        print(f"\r  {c('🎡 ' + result.center(7), color)}   ")
        a_sleep(0.2)

        payout = wheel_payout(pick, result, bet)
        profit = payout - bet
        profile.balance += payout
        profile.record("money_wheel", bet, payout)

        print(c(f"\n  Ставка: {LABELS[pick]}  |  Выпало: {result}", "BLUE"))
        if payout > 0:
            beep(2)
            print(c(f"✅ Выигрыш {money(profit)}! Возврат {money(payout)}", "GREEN"))
            if result in ("JOKER", "CASINO"):
                profile.unlock("wheel_jackpot")
        else:
            print(c(f"❌ Проигрыш {money(bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
