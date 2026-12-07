"""🂡 High Card — вытяни карту выше дилера."""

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


def new_deck():
    deck = [Card(r, s) for s in SUITS for r in RANKS]
    random.shuffle(deck)
    return deck


def card_str(card):
    color = "RED" if card.suit in RED_SUITS else "WHITE"
    return c(f"{card.rank}{card.suit}", color)


def compare(a, b):
    if a.value() > b.value():
        return 1
    if a.value() < b.value():
        return -1
    return 0


def play_high_card(profile):
    deck = new_deck()
    while True:
        clear_screen()
        title("🂡  В Ы С Ш А Я   К А Р Т А", "BLUE")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("high_card", "📊 High Card"), "GRAY"))
        print()
        print(c("Ваша карта против дилера. Старше — победа 1:1. Ничья — война (удвоение) или возврат.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return
        if len(deck) < 10:
            deck = new_deck()

        last = profile.last_bet.get("high_card", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter()
            continue
        profile.last_bet["high_card"] = bet
        if bet >= 1000:
            profile.unlock("high_roller")

        profile.balance -= bet
        player = deck.pop()
        dealer = deck.pop()
        phase("КАРТЫ")
        print(c(f"  Вы:    {card_str(player)}", "GREEN"))
        print(c(f"  Дилер: {card_str(dealer)}", "YELLOW"))

        res = compare(player, dealer)
        if res > 0:
            payout = bet * 2
            profile.balance += payout
            profile.record("high_card", bet, payout)
            beep()
            print(c(f"\n✅ Победа! +{money(bet)}", "GREEN"))
            if player.rank == "A":
                profile.unlock("high_card_ace")
        elif res < 0:
            profile.record("high_card", bet, 0)
            print(c(f"\n❌ Дилер выше. Потеря {money(bet)}.", "RED"))
        else:
            choice = read_input(c("Ничья! (1) Война (удвоить ставку) (2) Возврат: ", "YELLOW"))
            if choice and choice.strip() == "1" and profile.balance >= bet:
                profile.balance -= bet
                p2 = deck.pop(); d2 = deck.pop()
                print(c(f"  Вы (война):    {card_str(p2)}", "GREEN"))
                print(c(f"  Дилер (война): {card_str(d2)}", "YELLOW"))
                r2 = compare(p2, d2)
                if r2 >= 0:
                    payout = bet * 4  # return 2 bets + win 2? simpler: return both + 1 bet profit
                    # clearer: total bet 2*bet, win gives 3*bet total? Keep simple: win = +bet
                    payout = bet * 3  # original+war returned + 1 bet profit
                    profile.balance += payout
                    profile.record("high_card", bet * 2, payout)
                    beep(2)
                    print(c(f"\n✅ Победа в войне! +{money(bet)}", "GREEN"))
                else:
                    profile.record("high_card", bet * 2, 0)
                    print(c(f"\n❌ Поражение в войне. Потеря {money(bet*2)}.", "RED"))
            else:
                profile.balance += bet
                profile.record("high_card", bet, bet)
                print(c("↩️  Возврат ставки.", "YELLOW"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
