"""🐉 Dragon Tiger — две карты, какая выше."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

RANK_VAL = {r:i for i,r in enumerate("23456789TJQKA", start=2)}
SUITS = ["♠","♥","♦","♣"]
RANKS = list("23456789TJQKA")


def make_shoe(decks=6):
    shoe = [r+s for _ in range(decks) for r in RANKS for s in SUITS]
    random.shuffle(shoe)
    return shoe


def card_rank(card):
    return RANK_VAL.get(card[0], 0)


def winner(dragon, tiger):
    dv, tv = card_rank(dragon), card_rank(tiger)
    if dv > tv: return 'dragon'
    if tv > dv: return 'tiger'
    return 'tie'


def play_dragon_tiger(profile):
    shoe = make_shoe(6)
    while True:
        clear_screen()
        title("🐉  Д Р А К О Н   П Р О Т И В   Т И Г Р А", "RED")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("dragon_tiger", "📊 Dragon Tiger"), "GRAY"))
        print(c("Две карты: Дракон или Тигр выше. Ничья 8:1 (ставки проигрывают).", "GRAY"))
        print()
        if len(shoe) < 10:
            shoe = make_shoe(6)
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED")); press_enter(); return
        last = profile.last_bet.get("dragon_tiger", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0: return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED")); press_enter(); continue
        profile.last_bet["dragon_tiger"] = bet
        choice = read_input(c("Ставка: 1) Дракон 2) Тигр 3) Ничья (8:1): ", "YELLOW"))
        if choice is None: return
        m = {"1":"dragon","2":"tiger","3":"tie"}
        pick = m.get((choice or '').strip())
        if not pick:
            print(c("❌ Неверный выбор.", "RED")); press_enter(); continue
        profile.balance -= bet
        phase("РАЗДАЧА")
        dragon = shoe.pop(); tiger = shoe.pop()
        print(c(f"  🐉 Дракон: {dragon}", "YELLOW"))
        a_sleep(0.2)
        print(c(f"  🐯 Тигр:   {tiger}", "BLUE"))
        w = winner(dragon, tiger)
        if w == 'tie':
            if pick == 'tie':
                payout = bet * 9
                profile.balance += payout
                profile.record("dragon_tiger", bet, payout)
                beep(2); profile.unlock("dt_tie")
                print(c(f"🎉 НИЧЬЯ! Выплата {money(payout)}", "GREEN"))
            else:
                profile.record("dragon_tiger", bet, 0)
                print(c(f"🤝 Ничья. Ставка проиграна ({money(bet)}).", "RED"))
        elif pick == w:
            payout = bet * 2
            profile.balance += payout
            profile.record("dragon_tiger", bet, payout)
            beep(); name = "Дракон" if w=='dragon' else "Тигр"
            print(c(f"✅ {name} выше! +{money(bet)}", "GREEN"))
        else:
            profile.record("dragon_tiger", bet, 0)
            name = "Дракон" if w=='dragon' else "Тигр"
            print(c(f"❌ Победил {name}. Потеря {money(bet)}.", "RED"))
        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0": return
