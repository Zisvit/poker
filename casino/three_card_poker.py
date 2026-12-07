"""🃏 Трёхкарточный покер — Ante/Play и Pair Plus."""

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

    def __repr__(self):
        return f"{self.rank}{self.suit}"


def new_deck():
    deck = [Card(r, s) for s in SUITS for r in RANKS]
    random.shuffle(deck)
    return deck


def card_str(card):
    color = "RED" if card.suit in RED_SUITS else "WHITE"
    return c(f"{card.rank}{card.suit}", color)


def hand_rank_3(cards):
    """Возвращает (rank_id, tiebreakers) для 3-карточного покера.
    Ранги (выше лучше): 0 high, 1 pair, 2 flush, 3 straight, 4 trips, 5 straight flush."""
    vals = sorted([RANK_VAL[c.rank] for c in cards], reverse=True)
    suits = [c.suit for c in cards]
    is_flush = len(set(suits)) == 1
    # straight (including A-2-3 wheel)
    unique = sorted(set(vals))
    is_straight = False
    high = vals[0]
    if len(unique) == 3 and unique[-1] - unique[0] == 2:
        is_straight = True
        high = unique[-1]
    if set(vals) == {14, 3, 2}:  # A-2-3
        is_straight = True
        high = 3
        vals = [3, 2, 14]
    # counts
    counts = {}
    for v in vals:
        counts[v] = counts.get(v, 0) + 1
    groups = sorted(counts.items(), key=lambda x: (-x[1], -x[0]))
    ordered = []
    for v, cnt in groups:
        ordered.extend([v] * cnt)

    if is_straight and is_flush:
        return (5, [high])
    if groups[0][1] == 3:
        return (4, [groups[0][0]])
    if is_straight:
        return (3, [high])
    if is_flush:
        return (2, vals)
    if groups[0][1] == 2:
        pair = groups[0][0]
        kicker = [v for v, _ in groups[1:]][0]
        return (1, [pair, kicker])
    return (0, vals)


def hand_name_3(cards):
    names = {0: "Старшая карта", 1: "Пара", 2: "Флеш", 3: "Стрит",
             4: "Тройка", 5: "Стрит-флеш"}
    return names[hand_rank_3(cards)[0]]


def compare_3(player, dealer):
    rp, tp = hand_rank_3(player)
    rd, td = hand_rank_3(dealer)
    if rp != rd:
        return 1 if rp > rd else -1
    if tp != td:
        return 1 if tp > td else -1
    return 0


def dealer_qualifies(dealer_cards):
    # dealer qualifies with Queen high or better
    rank_id, tiebreakers = hand_rank_3(dealer_cards)
    if rank_id > 0:
        return True
    return tiebreakers[0] >= 12  # Q=12


PAIR_PLUS = {1: 1, 2: 3, 3: 6, 4: 30, 5: 40}  # pair..straight flush
ANTE_BONUS = {3: 1, 4: 4, 5: 5}  # straight, trips, straight flush


def play_three_card_poker(profile):
    while True:
        clear_screen()
        title("🃏  Т Р Ё Х К А Р Т О Ч Н Ы Й   П О К Е Р", "PURPLE")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("three_card_poker", "📊 3-карточный покер"), "GRAY"))
        print()
        print(c("Ante + Play против дилера (дилер играет с Дамы). Pair Plus — бонусная ставка.", "GRAY"))
        print(c("Pair Plus: Пара 1:1, Флеш 3:1, Стрит 6:1, Тройка 30:1, Стрит-флеш 40:1", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("three_card_poker", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        ante = read_int(
            f"💸 Ante (${MIN_BET}-{profile.balance}, Enter = {default}, 0 — выход): ",
            0, profile.balance, allow_empty=True, empty_value=default,
        )
        if ante is None or ante == 0:
            return
        if ante < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter()
            continue
        profile.last_bet["three_card_poker"] = ante

        pair_plus = 0
        if profile.balance >= ante + MIN_BET:
            pp = read_int(f"Pair Plus (0 или {MIN_BET}-{profile.balance - ante}, Enter=0): ",
                          0, profile.balance - ante, allow_empty=True, empty_value=0)
            if pp is None:
                return
            pair_plus = pp

        total_needed = ante + pair_plus
        if profile.balance < total_needed + ante:  # need ante for play too
            # can still play if can cover play later? require now
            pass
        if profile.balance < total_needed:
            print(c("❌ Недостаточно средств.", "RED"))
            press_enter()
            continue

        profile.balance -= total_needed
        if ante >= 1000:
            profile.unlock("high_roller")

        deck = new_deck()
        player = [deck.pop() for _ in range(3)]
        dealer = [deck.pop() for _ in range(3)]

        phase("ВАШИ КАРТЫ")
        print(c("  Вы:    " + " ".join(card_str(x) for x in player) + f"  ({hand_name_3(player)})", "GREEN"))
        print(c("  Дилер: [??] [??] [??]", "YELLOW"))

        # Pair Plus resolution (independent)
        pp_payout = 0
        if pair_plus > 0:
            r_id = hand_rank_3(player)[0]
            if r_id in PAIR_PLUS:
                pp_payout = pair_plus + pair_plus * PAIR_PLUS[r_id]

        # Play decision
        decision = read_input(c("  (P) Play — поставить ещё Ante  (F) Fold — сдаться: ", "YELLOW"))
        if decision is None:
            # refund? treat as fold
            decision = "f"
        decision = decision.strip().lower()
        if decision in ("f", "ф", "fold", "пас"):
            # lose ante and pair plus bet
            payout = pp_payout
            profile.balance += payout
            total_bet = ante + pair_plus
            profile.record("three_card_poker", total_bet, payout)
            print(c("\nВы сбросили карты (Fold). Ante потерян.", "RED"))
            if pp_payout > 0:
                print(c(f"Pair Plus выплата: {money(pp_payout)}", "GREEN"))
            again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
            if again is None or again.strip() == "0":
                return
            continue

        # Play
        if profile.balance < ante:
            print(c("Недостаточно денег для Play — авто Fold.", "RED"))
            payout = pp_payout
            profile.balance += payout
            profile.record("three_card_poker", ante + pair_plus, payout)
            press_enter()
            continue
        profile.balance -= ante
        total_bet = ante + ante + pair_plus  # ante + play + pairplus

        phase("ВСКРЫТИЕ")
        print(c("  Вы:    " + " ".join(card_str(x) for x in player) + f"  ({hand_name_3(player)})", "GREEN"))
        print(c("  Дилер: " + " ".join(card_str(x) for x in dealer) + f"  ({hand_name_3(dealer)})", "YELLOW"))

        payout = pp_payout
        if not dealer_qualifies(dealer):
            # play returned, ante pays 1:1
            payout += ante * 2 + ante  # ante win + ante returned + play returned
            print(c("Дилер не квалифицируется (нет Дамы). Ante 1:1, Play возврат.", "YELLOW"))
        else:
            cmp = compare_3(player, dealer)
            if cmp > 0:
                # win both
                payout += ante * 2 + ante * 2
                # ante bonus
                r_id = hand_rank_3(player)[0]
                bonus = ANTE_BONUS.get(r_id, 0)
                if bonus:
                    payout += ante * bonus
                    print(c(f"Ante Bonus: +{money(ante * bonus)}", "GREEN"))
                print(c("✅ Вы выиграли!", "GREEN"))
                if hand_rank_3(player)[0] == 4:
                    profile.unlock("tcp_trips")
            elif cmp == 0:
                payout += ante + ante  # push both
                print(c("↩️  Ничья. Ставки возвращены.", "YELLOW"))
            else:
                print(c("❌ Дилер выиграл.", "RED"))

        if pp_payout > 0:
            print(c(f"Pair Plus: {money(pp_payout)}", "GREEN" if pp_payout > pair_plus else "RED"))

        profit = payout - total_bet
        profile.balance += payout
        profile.record("three_card_poker", total_bet, payout)
        if profit > 0:
            beep()
            print(c(f"Итог: +{money(profit)}", "GREEN"))
        elif profit == 0:
            print(c("Итог: возврат.", "YELLOW"))
        else:
            print(c(f"Итог: {money(profit)}", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
