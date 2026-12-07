"""📈 Hi-Lo — угадай, будет ли следующая карта выше или ниже."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
RANK_VAL = {r: i for i, r in enumerate(RANKS, 2)}
RED_SUITS = {"♥", "♦"}


class Card:
    __slots__ = ("rank", "suit")

    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

    def value(self):
        return RANK_VAL[self.rank]

    def __repr__(self):
        return f"{self.rank}{self.suit}"


def new_deck():
    deck = [Card(r, s) for s in SUITS for r in RANKS]
    random.shuffle(deck)
    return deck


def card_str(card):
    color = "RED" if card.suit in RED_SUITS else "WHITE"
    return c(f"{card.rank}{card.suit}", color)


def compare_cards(next_card, current_card):
    """'higher', 'lower' or 'equal'."""
    nv, cv = next_card.value(), current_card.value()
    if nv > cv:
        return "higher"
    if nv < cv:
        return "lower"
    return "equal"


def payout_multiplier(streak):
    # нарастающий множитель за серию
    table = {1: 1.2, 2: 1.5, 3: 2.0, 4: 3.0, 5: 5.0, 6: 8.0, 7: 12.0, 8: 20.0}
    if streak >= 9:
        return 30.0
    return table.get(streak, 1.0)


def play_hilo(profile):
    while True:
        clear_screen()
        title("📈  Х А Й - Л О У", "BLUE")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("hilo", "📊 Хай-Лоу"), "GRAY"))
        print()
        print(c("Угадайте: следующая карта ВЫШЕ или НИЖЕ текущей.", "GRAY"))
        print(c("Равенство = проигрыш. После каждого верного ответа можно забрать выигрыш.", "GRAY"))
        print(c("Серия: 1→x1.2  2→x1.5  3→x2  4→x3  5→x5  6→x8  7→x12  8+→x20", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("hilo", 0)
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
        profile.last_bet["hilo"] = bet
        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        deck = new_deck()
        current = deck.pop()
        streak = 0
        cashed = False

        while True:
            if not deck:
                deck = new_deck()
            phase(f"СЕРИЯ {streak}  |  потенциальный выигрыш: {money(int(bet * payout_multiplier(streak))) if streak else money(bet)}")
            print(c(f"  Текущая карта: {card_str(current)}", "GREEN"))
            mult_now = payout_multiplier(streak) if streak > 0 else 1.0
            if streak > 0:
                print(c(f"  Текущий множитель: x{mult_now}  (кэшаут: {money(int(bet * mult_now))})", "YELLOW"))

            prompt = "  (H) Выше  (L) Ниже"
            if streak > 0:
                prompt += "  (C) Забрать"
            prompt += ": "
            raw = read_input(c(prompt, "YELLOW"))
            if raw is None:
                # treat as cashout if streak>0 else lose
                if streak > 0:
                    payout = int(bet * payout_multiplier(streak))
                    profile.balance += payout
                    profile.record("hilo", bet, payout)
                    print(c(f"  Забрано {money(payout)}.", "GREEN"))
                else:
                    profile.record("hilo", bet, 0)
                cashed = True
                break
            cmd = raw.strip().lower()
            if cmd in ("c", "с", "cash", "take", "забрать") and streak > 0:
                payout = int(bet * payout_multiplier(streak))
                profit = payout - bet
                profile.balance += payout
                profile.record("hilo", bet, payout)
                beep()
                print(c(f"\n✅ Забрали {money(payout)} (прибыль {money(profit)}, серия {streak})", "GREEN"))
                if streak >= 5:
                    profile.unlock("hilo_streak")
                cashed = True
                break
            if cmd not in ("h", "l", "в", "н", "higher", "lower", "выше", "ниже"):
                print(c("  Введите H (выше), L (ниже)" + (" или C (забрать)" if streak > 0 else "") + ".", "RED"))
                continue
            guess = "higher" if cmd in ("h", "в", "higher", "выше") else "lower"
            next_card = deck.pop()
            actual = compare_cards(next_card, current)
            print(c(f"  Следующая карта: {card_str(next_card)}", "BLUE"))
            if actual == "equal":
                print(c("  Равенство — проигрыш.", "RED"))
                profile.record("hilo", bet, 0)
                cashed = True
                break
            if actual == guess:
                streak += 1
                current = next_card
                mult = payout_multiplier(streak)
                beep()
                print(c(f"  ✅ Верно! Серия {streak}, множитель x{mult}", "GREEN"))
                if streak >= 5:
                    profile.unlock("hilo_streak")
                a_sleep(0.2)
                continue
            else:
                print(c(f"  ❌ Неверно. Серия прервана на {streak}.", "RED"))
                profile.record("hilo", bet, 0)
                cashed = True
                break

        if not cashed:
            # shouldn't happen, but safety
            profile.record("hilo", bet, 0)

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
