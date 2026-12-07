"""🥤 Напёрстки — угадай, где шарик."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

CUPS = 3


def shuffle_ball(cups=3):
    return random.randrange(cups)


def play_shell_game(profile):
    streak = 0
    while True:
        clear_screen()
        title("🥤  Н А П Ё Р С Т К И", "GREEN")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("shell_game", "📊 Напёрстки"), "GRAY"))
        print(c("Угадай где шарик под 3 стаканами. Победа 2:1.", "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter(); return
        last = profile.last_bet.get("shell_game", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED"))
            press_enter(); continue
        profile.last_bet["shell_game"] = bet
        guess = read_int("Где шарик? (1-3): ", 1, 3)
        if guess is None:
            return
        profile.balance -= bet
        phase("ПЕРЕМЕШИВАЕМ")
        for i in range(6):
            show = ['🥤','🥤','🥤']
            show[random.randrange(3)] = c('🥤','YELLOW')
            print('\r  ' + '   '.join(show) + '   ', end='', flush=True)
            a_sleep(0.15)
        print()
        ball = shuffle_ball() + 1
        reveal = ['  ']*3
        reveal[ball-1] = '●'
        print(c(f"  Раскрытие:  [ {reveal[0]} ]   [ {reveal[1]} ]   [ {reveal[2]} ]", "BLUE"))
        if guess == ball:
            payout = bet * 3
            profile.balance += payout
            profile.record("shell_game", bet, payout)
            streak += 1
            beep(2)
            print(c(f"✅ Угадали! +{money(payout-bet)} (серия {streak})", "GREEN"))
            if streak >= 3:
                profile.unlock("shell_perfect")
        else:
            streak = 0
            profile.record("shell_game", bet, 0)
            print(c(f"❌ Шарик был под #{ball}. Потеря {money(bet)}.", "RED"))
        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
