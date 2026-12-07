"""⚔️ Casino War — одна карта против дилера. Война при равенстве."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
RANK_VAL = {r: i for i, r in enumerate(RANKS, 2)}
RED_SUITS = {"♥", "♦"}
DECKS = 6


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


def compare_cards(player_card, dealer_card):
    """1 = player wins, -1 = dealer wins, 0 = tie."""
    pv, dv = player_card.value(), dealer_card.value()
    if pv > dv:
        return 1
    if pv < dv:
        return -1
    return 0


def play_war(profile):
    shoe = new_shoe()
    while True:
        clear_screen()
        title("⚔️  К А З И Н О   В О Й Н А", "RED")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("war", "📊 Война"), "GRAY"))
        print()
        print(c("Ваша карта против дилера. Старше — выигрыш 1:1.", "GRAY"))
        print(c("Равенство: ВОЙНА (добавить ставку) или СДАЧА (потерять половину).", "GRAY"))
        print(c("После войны: ваша карта старше — возврат + выигрыш 1:1 на добор.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return
        if len(shoe) < 10:
            shoe = new_shoe()

        last = profile.last_bet.get("war", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(100, profile.balance)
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
        profile.last_bet["war"] = bet
        if bet >= 1000:
            profile.unlock("high_roller")

        profile.balance -= bet
        player_card = shoe.pop()
        dealer_card = shoe.pop()
        phase("РАЗДАЧА")
        print(c(f"  Вы:    {card_str(player_card)}", "GREEN"))
        print(c(f"  Дилер: {card_str(dealer_card)}", "YELLOW"))
        a_sleep(0.3)

        result = compare_cards(player_card, dealer_card)
        if result == 1:
            payout = bet * 2
            profile.balance += payout
            profile.record("war", bet, payout)
            beep()
            print(c(f"\n✅ Победа! +{money(bet)}", "GREEN"))
        elif result == -1:
            profile.record("war", bet, 0)
            print(c(f"\n❌ Дилер старше. Потеря {money(bet)}.", "RED"))
        else:
            phase("ВОЙНА!")
            print(c("  Карты равны!", "YELLOW"))
            if profile.balance < bet:
                print(c("  Недостаточно денег для войны — автоматически сдача.", "GRAY"))
                payout = bet // 2
                profile.balance += payout
                profile.record("war", bet, payout)
                print(c(f"  Возврат половины: {money(payout)}", "YELLOW"))
            else:
                choice = read_input(c("  (1) Война (+ставка)  (2) Сдача (потерять половину): ", "YELLOW"))
                if choice is None:
                    # treat as surrender
                    choice = "2"
                choice = choice.strip()
                if choice == "2":
                    payout = bet // 2
                    profile.balance += payout
                    profile.record("war", bet, payout)
                    print(c(f"  Сдача. Возврат половины: {money(payout)}", "YELLOW"))
                else:
                    profile.balance -= bet
                    total_bet = bet * 2
                    # burn 3 cards like real casino war
                    for _ in range(3):
                        if shoe:
                            shoe.pop()
                    p2 = shoe.pop()
                    d2 = shoe.pop()
                    print(c(f"  Вы (война):    {card_str(p2)}", "GREEN"))
                    print(c(f"  Дилер (война): {card_str(d2)}", "YELLOW"))
                    r2 = compare_cards(p2, d2)
                    if r2 >= 0:  # tie on war usually means player wins original bet back + war bet wins
                        # Player wins: gets back total_bet (both bets) + wins war bet amount
                        payout = total_bet + bet  # original + war bet returned + war bet profit
                        profile.balance += payout
                        profile.record("war", total_bet, payout)
                        beep(2)
                        profile.unlock("war_win")
                        if r2 == 0:
                            print(c(f"\n✅ Ничья в войне — по правилам казино вы выигрываете! +{money(payout - total_bet)}", "GREEN"))
                        else:
                            print(c(f"\n✅ Победа в войне! +{money(payout - total_bet)}", "GREEN"))
                    else:
                        profile.record("war", total_bet, 0)
                        print(c(f"\n❌ Поражение в войне. Потеря {money(total_bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
