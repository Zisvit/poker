"""✊ Камень-Ножницы-Бумага — серия ставок против казино."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

MOVES = ["rock", "paper", "scissors"]
NAMES = {"rock": "Камень", "paper": "Бумага", "scissors": "Ножницы"}
ICONS = {"rock": "✊", "paper": "✋", "scissors": "✌️"}
BEATS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}


def play_round(player, dealer):
    if player == dealer:
        return 0
    return 1 if BEATS[player] == dealer else -1


def play_rps(profile):
    streak = 0
    while True:
        clear_screen()
        title("✊  К А М Е Н Ь - Н О Ж Н И Ц Ы - Б У М А Г А", "YELLOW")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("rps", "📊 КНБ"), "GRAY"))
        print(c("Победа 1:1, ничья — возврат. Серия побед даёт бонус +10% за победу.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return
        last = profile.last_bet.get("rps", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter(); continue
        profile.last_bet["rps"] = bet
        choice = read_input(c("1) Камень 2) Ножницы 3) Бумага: ", "YELLOW"))
        if choice is None:
            return
        m = {"1":"rock","2":"scissors","3":"paper","к":"rock","н":"scissors","б":"paper"}
        player = m.get((choice or '').strip().lower())
        if not player:
            print(c("❌ Неверный выбор.", "RED")); press_enter(); continue
        profile.balance -= bet
        dealer = random.choice(MOVES)
        phase("РАУНД")
        print(c(f"  Вы:    {ICONS[player]} {NAMES[player]}", "GREEN"))
        print(c(f"  Дилер: {ICONS[dealer]} {NAMES[dealer]}", "YELLOW"))
        res = play_round(player, dealer)
        if res > 0:
            streak += 1
            bonus = min(streak-1, 5) * 0.1
            payout = int(bet * (2 + bonus))
            profile.balance += payout
            profile.record("rps", bet, payout)
            beep()
            print(c(f"✅ Победа! +{money(payout-bet)} (серия {streak})", "GREEN"))
            if streak >= 3:
                profile.unlock("rps_streak")
        elif res == 0:
            profile.balance += bet
            profile.record("rps", bet, bet)
            print(c("↩️  Ничья. Возврат.", "YELLOW"))
        else:
            streak = 0
            profile.record("rps", bet, 0)
            print(c(f"❌ Проигрыш {money(bet)}.", "RED"))
        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
