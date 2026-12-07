"""🎲 Сумма костей — угадай сумму двух кубиков."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

# Rough payout table by probability (2 dice)
PAYOUTS = {
    2: 30, 3: 15, 4: 10, 5: 7, 6: 6, 7: 5, 8: 6, 9: 7, 10: 10, 11: 15, 12: 30
}
# but need house edge; keep as-is (house edge comes from missing true odds) - actually true odds 36:1 for 2/12 but we pay 30:1.


def roll():
    return random.randint(1,6), random.randint(1,6)


def play_dice_sum(profile):
    while True:
        clear_screen()
        title("🎲  С У М М А   К О С Т Е Й", "MAGENTA")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("dice_sum", "📊 Сумма костей"), "GRAY"))
        print(c("Угадайте сумму 2 кубиков (2-12). Выплаты: " + " ".join(f"{k}={v}x" for k,v in PAYOUTS.items()), "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED")); press_enter(); return
        last = profile.last_bet.get("dice_sum", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0: return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED")); press_enter(); continue
        guess = read_int("Сумма (2-12): ", 2, 12)
        if guess is None: return
        profile.last_bet["dice_sum"] = bet
        profile.balance -= bet
        phase("БРОСОК")
        d1, d2 = roll()
        a_sleep(0.2)
        total = d1+d2
        print(c(f"  🎲 {d1} + {d2} = {total}", "YELLOW"))
        if total == guess:
            mult = PAYOUTS[total]
            payout = bet * mult
            profile.balance += payout
            profile.record("dice_sum", bet, payout)
            beep(2)
            print(c(f"🎉 Точно! Выигрыш {money(payout)} (x{mult})", "GREEN"))
            if total == 12: profile.unlock("dice_sum12")
        else:
            profile.record("dice_sum", bet, 0)
            print(c(f"❌ Не угадали (ставка на {guess}). Потеря {money(bet)}.", "RED"))
        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0": return
