"""🐕 Red Dog (Acey-Deucey) — ставка на спред между двумя картами."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
RANK_VAL = {r: i for i, r in enumerate(RANKS, 2)}
RED_SUITS = {"♥", "♦"}
DECKS = 4


class Card:
    __slots__ = ("rank", "suit")

    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

    def value(self):
        return RANK_VAL[self.rank]

    def __repr__(self):
        return f"{self.rank}{self.suit}"


def new_shoe():
    shoe = [Card(r, s) for _ in range(DECKS) for s in SUITS for r in RANKS]
    random.shuffle(shoe)
    return shoe


def card_str(card):
    color = "RED" if card.suit in RED_SUITS else "WHITE"
    return c(f"{card.rank}{card.suit}", color)


def spread(a, b):
    va, vb = a.value(), b.value()
    lo, hi = min(va, vb), max(va, vb)
    return hi - lo - 1


def spread_payout(spread_size):
    """Множитель выигрыша (не включая возврат ставки) по спреду."""
    table = {1: 5, 2: 4, 3: 2, 4: 1}
    return table.get(spread_size, 1 if spread_size >= 5 else 0)


def play_red_dog(profile):
    shoe = new_shoe()
    while True:
        clear_screen()
        title("🐕  Р Е Д   Д О Г", "RED")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("red_dog", "📊 Ред Дог"), "GRAY"))
        print()
        print(c("Две карты. Если третья попадает между ними — выигрыш по спреду.", "GRAY"))
        print(c("Спред 1→5:1, 2→4:1, 3→2:1, 4+→1:1. Соседние — push. Пара — push (трипл 11:1).", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return
        if len(shoe) < 10:
            shoe = new_shoe()

        last = profile.last_bet.get("red_dog", 0)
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
        profile.last_bet["red_dog"] = bet
        if bet >= 1000:
            profile.unlock("high_roller")

        profile.balance -= bet
        c1, c2 = shoe.pop(), shoe.pop()
        phase("КАРТЫ")
        print(c(f"  Карта 1: {card_str(c1)}", "GREEN"))
        print(c(f"  Карта 2: {card_str(c2)}", "YELLOW"))

        v1, v2 = c1.value(), c2.value()
        lo, hi = min(v1, v2), max(v1, v2)
        sp = hi - lo - 1

        if v1 == v2:
            # pair: draw third
            c3 = shoe.pop()
            print(c(f"  Пара! Третья карта: {card_str(c3)}", "BLUE"))
            if c3.value() == v1:
                payout = bet + bet * 11
                profile.balance += payout
                profile.record("red_dog", bet, payout)
                beep(2)
                print(c(f"🎉 Трипл! Выигрыш {money(payout - bet)}!", "GREEN"))
                profile.unlock("reddog_big")
            else:
                payout = bet
                profile.balance += payout
                profile.record("red_dog", bet, payout)
                print(c("↩️  Пара, но не трипл. Push (возврат).", "YELLOW"))
        elif sp == 0:
            payout = bet
            profile.balance += payout
            profile.record("red_dog", bet, payout)
            print(c("↩️  Соседние карты. Push (возврат).", "YELLOW"))
        else:
            print(c(f"  Спред: {sp}  |  Выплата при попадании: {spread_payout(sp)}:1", "BLUE"))
            # optional raise
            raise_amt = 0
            if profile.balance >= bet:
                rr = read_input(c(f"  Поднять ставку? (Enter = нет, или сумма до {money(min(bet, profile.balance))}): ", "YELLOW"))
                if rr and rr.strip().isdigit():
                    raise_amt = min(int(rr.strip()), bet, profile.balance)
            if raise_amt > 0:
                profile.balance -= raise_amt
                print(c(f"  Ставка поднята на {money(raise_amt)}.", "GREEN"))
            total_bet = bet + raise_amt

            c3 = shoe.pop()
            a_sleep(0.3)
            print(c(f"  Третья карта: {card_str(c3)}", "BLUE"))
            v3 = c3.value()
            if lo < v3 < hi:
                mult = spread_payout(sp)
                payout = total_bet + total_bet * mult
                profile.balance += payout
                profile.record("red_dog", total_bet, payout)
                beep(2)
                print(c(f"✅ Попадание! Выигрыш {money(payout - total_bet)} (x{mult})", "GREEN"))
                if sp == 4:
                    profile.unlock("reddog_big")
            else:
                profile.record("red_dog", total_bet, 0)
                print(c(f"❌ Мимо. Потеря {money(total_bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
