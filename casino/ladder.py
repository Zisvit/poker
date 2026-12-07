"""🪜 Лестница — поднимайся по множителям или забирай."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, money, phase,
                   press_enter, read_input, read_int, title)

STEPS = [1.2, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0]
# chance to advance decreases
CHANCES = [0.72, 0.65, 0.58, 0.50, 0.42, 0.35, 0.28, 0.20]


def try_step(level):
    return random.random() < CHANCES[level]


def play_ladder(profile):
    while True:
        clear_screen()
        title("🪜  Л Е С Т Н И Ц А", "YELLOW")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("ladder", "📊 Лестница"), "GRAY"))
        print(c("Поднимайся по ступеням множителя. Ошибка — потеря ставки. Можно забрать.", "GRAY"))
        print(c("Ступени: " + " → ".join(f"x{m}" for m in STEPS), "GRAY"))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED")); press_enter(); return
        last = profile.last_bet.get("ladder", 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(50, profile.balance)
        bet = read_int(f"💸 Ставка (${MIN_BET}-{profile.balance}, Enter={default}, 0-выход): ",
                       0, profile.balance, allow_empty=True, empty_value=default)
        if bet is None or bet == 0:
            return
        if bet < MIN_BET:
            print(c(f"❌ Минимальная ставка {money(MIN_BET)}", "RED")); press_enter(); continue
        profile.last_bet["ladder"] = bet
        profile.balance -= bet
        level = -1
        cashed = False
        while True:
            if level >= 0:
                print(c(f"  Текущая ступень: {level+1}/{len(STEPS)}  множитель x{STEPS[level]}  выигрыш {money(int(bet*STEPS[level]))}", "GREEN"))
            choice = read_input(c("  (U) Вверх  " + ("(C) Забрать  " if level >= 0 else "") + "(Q) Сдаться: ", "YELLOW"))
            if choice is None:
                if level >= 0:
                    payout=int(bet*STEPS[level]); profile.balance+=payout; profile.record("ladder",bet,payout)
                else:
                    profile.record("ladder",bet,0)
                cashed=True; break
            cmd = choice.strip().lower()
            if cmd in ('c','с') and level >= 0:
                payout=int(bet*STEPS[level]); profile.balance+=payout; profile.record("ladder",bet,payout)
                beep(); print(c(f"✅ Забрано {money(payout)}", "GREEN"))
                if level == len(STEPS)-1: profile.unlock("ladder_top")
                cashed=True; break
            if cmd in ('q','й','0'):
                profile.record("ladder",bet,0)
                print(c(f"❌ Сдались. Потеря {money(bet)}.", "RED")); cashed=True; break
            if cmd not in ('u','в',''):
                continue
            next_level = level + 1
            print(c(f"  Пробуем ступень {next_level+1} (x{STEPS[next_level]})...", "GRAY"))
            a_sleep(0.3)
            if try_step(next_level):
                level = next_level
                beep()
                print(c(f"  ✅ Успех! Теперь x{STEPS[level]}", "GREEN"))
                if level == len(STEPS)-1:
                    payout=int(bet*STEPS[level]); profile.balance+=payout; profile.record("ladder",bet,payout)
                    beep(2); profile.unlock("ladder_top")
                    print(c(f"🎉 Вершина! Выплата {money(payout)}", "GREEN"))
                    cashed=True; break
            else:
                print(c(f"  ❌ Срыв! Потеря {money(bet)}.", "RED"))
                profile.record("ladder",bet,0)
                cashed=True; break
        if not cashed:
            profile.record("ladder",bet,0)
        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
