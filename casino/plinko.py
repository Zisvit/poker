"""🔻 Плинко — шарик падает по штырям в слот с множителем."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

# 8 rows, 9 slots. Symmetric multipliers.
MULTS = [10, 3, 1.5, 1, 0.5, 1, 1.5, 3, 10]
ROWS = 8


def drop_ball(rows=ROWS, slots=None):
    if slots is None:
        slots = rows + 1
    pos = 0  # number of right moves
    for _ in range(rows):
        if random.random() < 0.5:
            pos += 1
    return pos  # 0..rows


def payout_mult(slot):
    if 0 <= slot < len(MULTS):
        return MULTS[slot]
    return 0


def play_plinko(profile):
    while True:
        clear_screen()
        title("🔻  П Л И Н К О", "MAGENTA")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("plinko", "📊 Плинко"), "GRAY"))
        print(c("Шарик падает через 8 рядов. Слоты: " + " | ".join(str(m)+"x" for m in MULTS), "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED")); press_enter(); return
        last = profile.last_bet.get("plinko", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0: return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED")); press_enter(); continue
        profile.last_bet["plinko"] = bet
        profile.balance -= bet
        phase("ПАДЕНИЕ")
        pos = 0
        for i in range(ROWS):
            step = 1 if random.random() < 0.5 else 0
            pos += step
            # simple visual
            line = "." * (ROWS - i) + "o" + "." * i
            print(c(f"  ряд {i+1}: {'→' if step else '←'}  pos={pos}", "GRAY"))
            a_sleep(0.08)
        mult = payout_mult(pos)
        payout = int(bet * mult)
        profile.balance += payout
        profile.record("plinko", bet, payout)
        print(c(f"\n  Слот #{pos} → x{mult}", "YELLOW"))
        if mult >= 1:
            beep(2 if mult >= 10 else 1)
            print(c(f"✅ Выигрыш {money(payout)} (чистыми {money(payout-bet)})", "GREEN"))
            if mult >= 10:
                profile.unlock("plinko_max")
        else:
            print(c(f"❌ Потеря {money(bet)} (x{mult})", "RED"))
        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0": return
