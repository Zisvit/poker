"""🍀 Лотерея 6/49 — выбери 6 номеров, дождись тиража."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

PAYOUTS = {0:0,1:0,2:0,3:2,4:20,5:500,6:10000}


def draw(pool=49, count=6):
    return sorted(random.sample(range(1, pool+1), count))


def count_hits(picks, drawn):
    return len(set(picks) & set(drawn))


def parse_picks(text, count=6, pool=49):
    nums = []
    for tok in text.replace(',',' ').split():
        if tok.isdigit():
            n=int(tok)
            if 1 <= n <= pool: nums.append(n)
    out=[]; seen=set()
    for n in nums:
        if n not in seen: seen.add(n); out.append(n)
    return sorted(out) if len(out)==count else None


def play_lottery(profile):
    while True:
        clear_screen()
        title("🍀  Л О Т Е Р Е Я   6 / 4 9", "GREEN")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("lottery", "📊 Лотерея"), "GRAY"))
        print(c("Выберите 6 номеров из 49. 3 совп.=x2, 4=x20, 5=x500, 6=x10000.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED")); press_enter(); return
        last = profile.last_bet.get("lottery", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED")); press_enter(); continue
        profile.last_bet["lottery"] = bet
        raw = read_input(c("Введите 6 номеров (или Enter — авто): ", "YELLOW"))
        if raw is None:
            return
        raw = raw.strip()
        if raw == "":
            picks = sorted(random.sample(range(1,50), 6))
            print(c(f"Авто: {' '.join(map(str,picks))}", "BLUE"))
        else:
            picks = parse_picks(raw)
            if not picks:
                print(c("❌ Нужно 6 уникальных чисел 1-49.", "RED")); press_enter(); continue
        profile.balance -= bet
        drawn = draw()
        phase("ТИРАЖ")
        print(c("Выпали: " + " ".join(str(n) for n in drawn), "YELLOW"))
        hits = count_hits(picks, drawn)
        mult = PAYOUTS.get(hits, 0)
        payout = bet * mult
        profile.balance += payout
        profile.record("lottery", bet, payout)
        print(c(f"Ваши:   " + " ".join(str(n) for n in picks), "BLUE"))
        print(c(f"Совпадений: {hits}", "BLUE"))
        if mult > 0:
            beep(2)
            print(c(f"✅ Выигрыш {money(payout)} (x{mult})", "GREEN"))
            if hits == 6:
                profile.unlock("lottery_jackpot")
        else:
            print(c(f"❌ Нет выигрыша. Потеря {money(bet)}.", "RED"))
        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
