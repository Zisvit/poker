"""🎴 Баккара (Punto Banco) — ставка на Игрока / Банкира / Ничью."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, flush, frame,
                   money, phase, press_enter, read_input, read_int, title)

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
RED_SUITS = {"♥", "♦"}
DECKS = 6


class Card:
    __slots__ = ("rank", "suit")

    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

    def value(self):
        if self.rank in ("10", "J", "Q", "K"):
            return 0
        if self.rank == "A":
            return 1
        return int(self.rank)

    def __repr__(self):
        return f"{self.rank}{self.suit}"


def new_shoe():
    shoe = [Card(r, s) for _ in range(DECKS) for s in SUITS for r in RANKS]
    random.shuffle(shoe)
    return shoe


def hand_total(cards):
    return sum(card.value() for card in cards) % 10


def is_natural(cards):
    return len(cards) == 2 and hand_total(cards) in (8, 9)


def card_str(card):
    color = "RED" if card.suit in RED_SUITS else "WHITE"
    return c(f"{card.rank}{card.suit}", color)


def cards_str(cards):
    return " ".join(card_str(card) for card in cards)


def player_draws_third(player_total):
    return player_total <= 5


def banker_draws_third(banker_total, player_third_value):
    """Правило третьей карты банкира (player_third_value=None если игрок не брал)."""
    if player_third_value is None:
        return banker_total <= 5
    if banker_total <= 2:
        return True
    if banker_total == 3:
        return player_third_value != 8
    if banker_total == 4:
        return player_third_value in (2, 3, 4, 5, 6, 7)
    if banker_total == 5:
        return player_third_value in (4, 5, 6, 7)
    if banker_total == 6:
        return player_third_value in (6, 7)
    return False


def outcome(player_total, banker_total):
    if player_total > banker_total:
        return "player"
    if banker_total > player_total:
        return "banker"
    return "tie"


def payout_for(bet_type, result):
    """Возвращает множитель возврата ставки (включая ставку) или 0 при проигрыше."""
    if result == "tie":
        if bet_type == "tie":
            return 9.0  # 8:1 + ставка
        return 1.0  # push
    if bet_type == result:
        if bet_type == "banker":
            return 1.95  # 0.95:1 комиссия
        return 2.0
    return 0.0


def play_baccarat(profile):
    shoe = new_shoe()
    while True:
        clear_screen()
        title("🎴  Б А К К А Р А  (Punto Banco)", "PURPLE")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("baccarat", "📊 Баккара"), "GRAY"))
        print()
        for line in frame([
            "Ставки: 1) Игрок (1:1)  2) Банкир (0.95:1)  3) Ничья (8:1)",
            "При ничьей ставки на Игрока/Банкира возвращаются (push).",
            "Натурал 8/9 — мгновенная победа (если у соперника не натурал).",
        ], title="│ ПРАВИЛА │", color="WHITE", width=66):
            print(line)
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег! Пополните баланс в меню.", "RED"))
            press_enter()
            return
        if len(shoe) < 20:
            shoe = new_shoe()
            print(c("🔄 Перетасовали башмак (6 колод).", "GRAY"))

        last = profile.last_bet.get("baccarat", 0)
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
        profile.last_bet["baccarat"] = bet

        choice = read_input(c("Ставка на (1=Игрок, 2=Банкир, 3=Ничья): ", "YELLOW"))
        if choice is None:
            return
        choice = choice.strip()
        bet_map = {"1": "player", "2": "banker", "3": "tie",
                   "и": "player", "б": "banker", "н": "tie",
                   "p": "player", "b": "banker", "t": "tie"}
        bet_type = bet_map.get(choice.lower())
        if not bet_type:
            print(c("❌ Выберите 1, 2 или 3.", "RED"))
            press_enter()
            continue

        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        player = [shoe.pop(), shoe.pop()]
        banker = [shoe.pop(), shoe.pop()]

        phase("РАЗДАЧА")
        print(c(f"  Игрок:  {cards_str(player)}  = {hand_total(player)}", "GREEN"))
        print(c(f"  Банкир: {cards_str(banker)}  = {hand_total(banker)}", "YELLOW"))
        a_sleep(0.5)

        p_total = hand_total(player)
        b_total = hand_total(banker)
        player_third = None

        if is_natural(player) or is_natural(banker):
            if is_natural(player) or is_natural(banker):
                print(c("  ✨ Натурал!", "BLUE"))
            if is_natural(player):
                profile.unlock("baccarat_natural")
            if is_natural(banker) and bet_type == "banker":
                pass
        else:
            if player_draws_third(p_total):
                third = shoe.pop()
                player.append(third)
                player_third = third.value()
                p_total = hand_total(player)
                print(c(f"  Игрок берёт карту: {card_str(third)}  → {p_total}", "GREEN"))
                a_sleep(0.4)
            else:
                print(c("  Игрок стоит.", "GRAY"))

            if banker_draws_third(b_total, player_third):
                third = shoe.pop()
                banker.append(third)
                b_total = hand_total(banker)
                print(c(f"  Банкир берёт карту: {card_str(third)}  → {b_total}", "YELLOW"))
                a_sleep(0.4)
            else:
                print(c("  Банкир стоит.", "GRAY"))

        result = outcome(p_total, b_total)
        phase("ИТОГ")
        name = {"player": "ИГРОК", "banker": "БАНКИР", "tie": "НИЧЬЯ"}[result]
        print(c(f"  Игрок {p_total}  vs  Банкир {b_total}  →  {name}", "BLUE"))

        mult = payout_for(bet_type, result)
        returned = int(bet * mult)
        profit = returned - bet
        profile.balance += returned
        profile.record("baccarat", bet, returned)

        if profit > 0:
            beep(2)
            print(c(f"✅ Вы выиграли {money(profit)}! (возврат {money(returned)})", "GREEN"))
        elif profit == 0:
            print(c(f"↩️  Push. Ставка возвращена: {money(returned)}", "YELLOW"))
        else:
            print(c(f"❌ Проигрыш {money(bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё партия, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
