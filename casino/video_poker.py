"""🃏 Видео-покер (Jacks or Better) — 5 карт, hold/discard, таблица выплат."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
RANK_VAL = {r: i for i, r in enumerate(RANKS, 2)}
RED_SUITS = {"♥", "♦"}

# Таблица выплат (множитель ставки) для Jacks or Better 9/6-стиля упрощённо
PAYOUTS = {
    "royal_flush": 250,
    "straight_flush": 50,
    "four_of_a_kind": 25,
    "full_house": 9,
    "flush": 6,
    "straight": 4,
    "three_of_a_kind": 3,
    "two_pair": 2,
    "jacks_or_better": 1,
}

HAND_NAMES = {
    "royal_flush": "Роял-флеш",
    "straight_flush": "Стрит-флеш",
    "four_of_a_kind": "Каре",
    "full_house": "Фулл-хаус",
    "flush": "Флеш",
    "straight": "Стрит",
    "three_of_a_kind": "Тройка",
    "two_pair": "Две пары",
    "jacks_or_better": "Пара валетов+",
    "nothing": "Нет игры",
}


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


def evaluate_hand(cards):
    """Возвращает (key, name, payout_multiplier)."""
    ranks = sorted([RANK_VAL[c.rank] for c in cards], reverse=True)
    suits = [c.suit for c in cards]
    counts = {}
    for r in ranks:
        counts[r] = counts.get(r, 0) + 1
    count_vals = sorted(counts.values(), reverse=True)
    is_flush = len(set(suits)) == 1
    unique = sorted(set(ranks))
    is_straight = False
    # обычный стрит
    if len(unique) == 5 and unique[-1] - unique[0] == 4:
        is_straight = True
    # колесо A-2-3-4-5
    if set(ranks) == {14, 5, 4, 3, 2}:
        is_straight = True

    if is_straight and is_flush and set(ranks) == {14, 13, 12, 11, 10}:
        return "royal_flush", HAND_NAMES["royal_flush"], PAYOUTS["royal_flush"]
    if is_straight and is_flush:
        return "straight_flush", HAND_NAMES["straight_flush"], PAYOUTS["straight_flush"]
    if count_vals == [4, 1]:
        return "four_of_a_kind", HAND_NAMES["four_of_a_kind"], PAYOUTS["four_of_a_kind"]
    if count_vals == [3, 2]:
        return "full_house", HAND_NAMES["full_house"], PAYOUTS["full_house"]
    if is_flush:
        return "flush", HAND_NAMES["flush"], PAYOUTS["flush"]
    if is_straight:
        return "straight", HAND_NAMES["straight"], PAYOUTS["straight"]
    if count_vals == [3, 1, 1]:
        return "three_of_a_kind", HAND_NAMES["three_of_a_kind"], PAYOUTS["three_of_a_kind"]
    if count_vals == [2, 2, 1]:
        return "two_pair", HAND_NAMES["two_pair"], PAYOUTS["two_pair"]
    if count_vals == [2, 1, 1, 1]:
        pair_rank = max(r for r, cnt in counts.items() if cnt == 2)
        if pair_rank >= 11:  # Jacks or better
            return "jacks_or_better", HAND_NAMES["jacks_or_better"], PAYOUTS["jacks_or_better"]
    return "nothing", HAND_NAMES["nothing"], 0


def format_hand(cards, holds=None):
    holds = holds or set()
    parts = []
    for i, card in enumerate(cards):
        mark = c("HOLD", "GREEN") if i in holds else "    "
        parts.append(f" {i+1}:{card_str(card)} {mark}")
    return "  ".join(parts)


def play_video_poker(profile):
    while True:
        clear_screen()
        title("🃏  В И Д Е О - П О К Е Р  (Jacks or Better)", "BLUE")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("video_poker", "📊 Видео-покер"), "GRAY"))
        print()
        rows = [
            "Роял-флеш 250 | Стрит-флеш 50 | Каре 25 | Фулл-хаус 9",
            "Флеш 6 | Стрит 4 | Тройка 3 | Две пары 2 | Пара J+ 1",
        ]
        for line in frame(rows, title="│ ВЫПЛАТЫ (x ставка) │", color="WHITE", width=66):
            print(line)
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("video_poker", 0)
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
        profile.last_bet["video_poker"] = bet
        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        deck = new_deck()
        hand = [deck.pop() for _ in range(5)]
        phase("РАЗДАЧА")
        print("  " + "  ".join(f"[{i+1}] {card_str(card)}" for i, card in enumerate(hand)))
        print()
        raw = read_input(c("Какие карты оставить? (номера через пробел, Enter — ничего, 'all' — все): ", "YELLOW"))
        if raw is None:
            profile.balance += bet  # отмена — вернуть ставку
            return
        raw = raw.strip().lower()
        holds = set()
        if raw in ("all", "все", "всё"):
            holds = {0, 1, 2, 3, 4}
        else:
            for tok in raw.replace(",", " ").split():
                if tok.isdigit() and 1 <= int(tok) <= 5:
                    holds.add(int(tok) - 1)

        for i in range(5):
            if i not in holds:
                hand[i] = deck.pop()

        phase("ФИНАЛЬНАЯ РУКА")
        print("  " + "  ".join(f"    {card_str(card)}" for card in hand))
        key, name, mult = evaluate_hand(hand)
        payout = bet * mult
        profit = payout - bet
        profile.balance += payout
        profile.record("video_poker", bet, payout)

        if mult > 0:
            beep(2)
            print(c(f"\n✅ {name}! Выплата {money(payout)} (x{mult})", "GREEN"))
            if key == "royal_flush":
                profile.unlock("vp_royal")
        else:
            print(c(f"\n❌ {name}. Потеря {money(bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
