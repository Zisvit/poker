"""🏇 Виртуальные скачки — ставка на лошадь с фиксированными коэффициентами."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, flush, money,
                   phase, press_enter, read_input, read_int, title)

HORSES = [
    {"name": "Молния", "odds": 2.0, "weight": 35},
    {"name": "Ветер", "odds": 3.0, "weight": 24},
    {"name": "Комета", "odds": 4.0, "weight": 17},
    {"name": "Искра", "odds": 6.0, "weight": 11},
    {"name": "Тень", "odds": 10.0, "weight": 7},
    {"name": "Призрак", "odds": 20.0, "weight": 4},
    {"name": "Удача", "odds": 50.0, "weight": 2},
]


def pick_winner(horses=None):
    horses = horses or HORSES
    total = sum(h["weight"] for h in horses)
    r = random.random() * total
    acc = 0
    for h in horses:
        acc += h["weight"]
        if r <= acc:
            return h
    return horses[-1]


def simulate_race(horses=None):
    """Возвращает порядок финиша (список индексов) и позиции по шагам."""
    horses = horses or HORSES
    positions = [0] * len(horses)
    finish = []
    track_len = 30
    while len(finish) < len(horses):
        for i in range(len(horses)):
            if i in finish:
                continue
            # speed biased by weight (favorites slightly faster on average)
            base = 1 + horses[i]["weight"] / 40
            step = random.random() * base + 0.3
            positions[i] += step
            if positions[i] >= track_len:
                positions[i] = track_len
                finish.append(i)
        yield positions[:], finish[:], track_len


def render_track(horses, positions, finish, track_len, pick_idx=None):
    lines = []
    for i, h in enumerate(horses):
        pos = int(min(positions[i], track_len))
        bar = "·" * pos + "🏇" + "·" * max(0, track_len - pos)
        marker = "👉" if i == pick_idx else "  "
        place = ""
        if i in finish:
            place = f"  #{finish.index(i) + 1}"
        lines.append(f"{marker}{i+1}. {h['name']:<8} |{bar}|{place}")
    return "\n".join(lines)


def play_horse_race(profile):
    while True:
        clear_screen()
        title("🏇  С К А Ч К И", "GREEN")
        print(c(f"💰 Баланс: {money(profile.balance)}", "GREEN"))
        print(c(profile.stats_line("horse_race", "📊 Скачки"), "GRAY"))
        print()
        print(c("Сделайте ставку на лошадь. Коэффициент фиксированный.", "GRAY"))
        print()
        for i, h in enumerate(HORSES, 1):
            print(f"  {i}) {h['name']:<8}  x{h['odds']:<4g}")
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Недостаточно денег!", "RED"))
            press_enter()
            return

        last = profile.last_bet.get("horse_race", 0)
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
        profile.last_bet["horse_race"] = bet

        pick = read_int("На какую лошадь? (1-7): ", 1, 7)
        if pick is None:
            return
        pick_idx = pick - 1
        horse = HORSES[pick_idx]

        profile.balance -= bet
        if bet >= 1000:
            profile.unlock("high_roller")

        phase("ЗАБЕГ!")
        last_positions = [0] * len(HORSES)
        last_finish = []
        track_len = 30
        for positions, finish, track_len in simulate_race(HORSES):
            last_positions, last_finish = positions, finish
            # render
            out = "\033[H\033[J"
            out += c("🏇  С К А Ч К И", "GREEN") + "\n\n"
            out += render_track(HORSES, positions, finish, track_len, pick_idx) + "\n"
            # we can't use clear_screen mid-animation cleanly without full redraw; simple print
            clear_screen()
            title("🏇  С К А Ч К И  —  ЗАБЕГ!", "GREEN")
            print(render_track(HORSES, positions, finish, track_len, pick_idx))
            a_sleep(0.2)

        winner_idx = last_finish[0]
        winner = HORSES[winner_idx]
        phase("ФИНИШ")
        place = last_finish.index(pick_idx) + 1
        print(c(f"  Победитель: {winner['name']} (x{winner['odds']})", "YELLOW"))
        print(c(f"  Ваша лошадь ({horse['name']}) пришла: #{place}", "BLUE"))

        if winner_idx == pick_idx:
            payout = int(bet * horse["odds"])
            profit = payout - bet
            profile.balance += payout
            profile.record("horse_race", bet, payout)
            beep(2)
            print(c(f"✅ Победа! Выигрыш {money(profit)} (выплата {money(payout)})", "GREEN"))
            if horse["odds"] >= 20:
                profile.unlock("horse_longshot")
        else:
            profile.record("horse_race", bet, 0)
            print(c(f"❌ Мимо. Потеря {money(bet)}.", "RED"))

        again = read_input(c("\nEnter — ещё, 0 — в меню: ", "GREEN"))
        if again is None or again.strip() == "0":
            return
