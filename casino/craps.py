"""🎲 Крэпс: кости для казино — Pass Line, Don't Pass, Place и Поле."""

import random
import sys

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, flush, money,
                   press_enter, read_input, title)

DICE = '⚀⚁⚂⚃⚄⚅'

FIELD_RETURN = {2: 3, 12: 3, 3: 2, 4: 2, 9: 2, 10: 2, 11: 2}

PLACE_MIN = {4: 5, 5: 5, 6: 6, 8: 6, 9: 5, 10: 5}
PLACE_PAY = {4: '9:5', 5: '7:5', 6: '7:6', 8: '7:6', 9: '7:5', 10: '9:5'}
PLACE_RETURN = {4: 14 / 5, 5: 12 / 5, 6: 13 / 6, 8: 13 / 6, 9: 12 / 5, 10: 14 / 5}
ODDS_PAY = {4: '2:1', 5: '3:2', 6: '6:5', 8: '6:5', 9: '3:2', 10: '2:1'}
ODDS_RETURN = {4: 2.0, 5: 1.5, 6: 6 / 5, 8: 6 / 5, 9: 1.5, 10: 2.0}


def pair(rng=random):
    return rng.randint(1, 6), rng.randint(1, 6)


def total(rng=random):
    d1, d2 = pair(rng)
    return d1 + d2


def sim_pass(rng=random):
    """Монте-Карло для Pass Line: возврат на единицу ставки."""
    first = total(rng)
    if first in (7, 11):
        return 2.0
    if first in (2, 3, 12):
        return 0.0
    while True:
        s = total(rng)
        if s == first:
            return 2.0
        if s == 7:
            return 0.0


def sim_dont(rng=random):
    """Монте-Карло для Don't Pass: возврат на единицу ставки."""
    first = total(rng)
    if first in (2, 3):
        return 2.0
    if first == 12:
        return 1.0
    if first in (7, 11):
        return 0.0
    while True:
        s = total(rng)
        if s == 7:
            return 2.0
        if s == first:
            return 0.0


def sim_place(num, rng=random):
    """Монте-Карло для Place-ставки на число `num`."""
    while True:
        s = total(rng)
        if s == num:
            return PLACE_RETURN[num]
        if s == 7:
            return 0.0


def sim_field(rng=random):
    """Монте-Карло для ставки «Поле»."""
    s = total(rng)
    return FIELD_RETURN.get(s, 0.0)


def roll_anim():
    """Анимированный бросок костей. Возвращает сумму и пару кубиков."""
    for _ in range(4):
        d1, d2 = pair()
        sys.stdout.write(f"\r   🎲 [{DICE[d1 - 1]}] [{DICE[d2 - 1]}]   броск...   ")
        flush()
        a_sleep(0.18)
    sys.stdout.write(f"\r   🎲 [{DICE[d1 - 1]}] [{DICE[d2 - 1]}]   =   {d1 + d2}      \n")
    return d1 + d2


def _bets_menu():
    print()
    print(' 1) 🎯 Под линию (Pass)      — 7/11 победа, 2/3/12 крэпс, дальше «точка» (1:1)')
    print(' 2) 🚫 Против линии (Don\'t) — наоборот, 12 на первом броске = возврат (1:1)')
    print(' 3) 🔢 Place 4/10 — 9:5 (ставка кратна 5)')
    print(' 4) 🔢 Place 5/9  — 7:5 (ставка кратна 5)')
    print(' 5) 🔢 Place 6/8  — 7:6 (ставка кратна 6)')
    print(' 6) 🟩 Поле — 2/3/4/9/10/11/12 (2 и 12 выплачиваются 2:1)')
    print(' 0) Назад')
    while True:
        raw = read_input(c('\n👉 Ставка на: ', 'GREEN'))
        if raw is None or raw.strip().lower() in ('0', 'м', 'в'):
            return None
        low = raw.strip().lower()
        if low in ('1', '2', '3', '4', '5', '6'):
            return int(low)
        print(c('❌ Выберите номер 1-6.', 'RED'))


def _play_line(profile, bet, reverse):
    """Pass (reverse=False) или Don't Pass (reverse=True).
    Возвращает (возврат, потраченные odds)."""
    print(c('\n Первый бросок (come-out)...', 'GRAY'))
    odds = 0
    while True:
        s = roll_anim()
        if reverse:
            if s in (2, 3):
                print(c(f'  {s}: крэпс — Don\'t Pass выигрывает!', 'GREEN'))
                return bet * 2, 0
            if s == 12:
                print(c(f'  {s}: двенадцать — ничья, ставка возвращается.', 'GRAY'))
                return bet, 0
            if s == 7:
                print(c(f'  {s}: природная семёрка — Don\'t Pass проигрывает.', 'RED'))
                return 0, 0
        else:
            if s in (7, 11):
                print(c(f'  {s}: природная — Pass Line выигрывает!', 'GREEN'))
                return bet * 2, 0
            if s in (2, 3, 12):
                print(c(f'  {s}: крэпс — Pass Line проигрывает.', 'RED'))
                return 0, 0
        point = s
        print(c(f'  {s}: точка установлена — {point}! Бросаем, пока не выпадет '
                f'{point} или 7.', 'YELLOW'))
        break

    odds_pay = ODDS_PAY[point] + ('' if reverse else '')
    odds_hint = f' (выплата {ODDS_PAY[point]})' if not reverse else \
        f' (выплата 1:{ODDS_PAY[point]})'
    while True:
        choice = read_input(c('  Enter — бросок, O — Odds, M — уйти: ', 'GREEN'))
        if choice is None:
            return 0, odds
        low = choice.strip().lower()
        if low in ('о', 'o', 'odds', 'д'):
            if odds:
                print(c('  Odds можно поставить только один раз.', 'RED'))
                continue
            if reverse:
                print(c('  Odds доступны только после ставки «Под линию».', 'RED'))
                continue
            if profile.balance < bet:
                print(c('  Не хватает баланса для Odds.', 'RED'))
                continue
            odds = bet
            profile.balance -= bet
            profile.save()
            print(c(f'  Odds x2 на {point}: +{money(bet)} (выплата {ODDS_PAY[point]})', 'BLUE'))
            continue
        if low in ('м', 'в'):
            print(c('  Ставка остаётся на столе — выход без выплаты.', 'RED'))
            return 0, odds
        s = roll_anim()
        if s == point:
            print(c(f'  {s}: ТОЧКА! Основная ставка выигрывает 1:1.', 'GREEN'))
            if odds:
                win = round(odds * ODDS_RETURN[point])
                print(c(f'  Odds:+{money(win)}', 'GREEN'))
                return bet * 2 + odds + win, odds
            return bet * 2, 0
        if s == 7:
            print(c(f'  {s}: семёрка — {("Don\'t Pass" if reverse else "Pass Line")} '
                    f'проигрывает.', 'RED'))
            return 0, odds
        print(c(f'  {s}: пока нет. Точка {point}.', 'GRAY'))


def _play_place(profile, bet, num):
    print(c(f'  Place {num}: выигрыш, если {num} выпадет раньше 7. '
            f'Выплата {PLACE_PAY[num]}.', 'GRAY'))
    while True:
        choice = read_input(c('  Enter — бросок, M — уйти: ', 'GREEN'))
        if choice is None:
            return 0
        if choice.strip().lower() in ('м', 'в'):
            print(c('  Ставка остаётся на столе — выход без выплаты.', 'RED'))
            return 0
        s = roll_anim()
        if s == num:
            win = round(bet * (PLACE_RETURN[num] - 1))
            print(c(f'  {s}: число {num}! Выигрыш +{money(win)}', 'GREEN'))
            return bet + win
        if s == 7:
            print(c(f'  {s}: семёрка — Place {num} проигрывает.', 'RED'))
            return 0
        print(c(f'  {s}: продолжаем (нужен {num} или 7).', 'GRAY'))


def _play_field(profile, bet):
    print(c('  Один бросок: 2/3/4/9/10/11/12 выигрывают (2 и 12 — 2:1).', 'GRAY'))
    s = roll_anim()
    mult = FIELD_RETURN.get(s, 0)
    if mult:
        win = bet * (mult - 1)
        tip = ' с выплатой 2:1' if s in (2, 12) else ''
        print(c(f'  {s}: поле выиграло{tip}! +{money(win)}', 'GREEN'))
        return bet * mult
    print(c(f'  {s}: вне поля — проигрыш.', 'RED'))
    return 0


def play_craps(profile):
    if profile.balance < MIN_BET:
        clear_screen()
        title('🎲  К Р Э П С', 'YELLOW')
        print(c(f'❌ Минимальная ставка {money(MIN_BET)}, а у вас '
                f'{money(profile.balance)}. Пополните в кассе.', 'RED'))
        press_enter()
        return
    while True:
        clear_screen()
        title('🎲  К Р Э П С', 'YELLOW')
        print(c(f'💰 Баланс: {money(profile.balance)}', 'GREEN'))
        print(c(profile.stats_line('craps', '📊 Крэпс'), 'GRAY'))
        print(c(' Кости: два шестигранных кубика, суммы 2-12. Играйте линию '
                'или ставьте на числа.', 'GRAY'))
        last = profile.last_bet.get('craps', 0)
        if last and MIN_BET <= last <= profile.balance:
            hint = f'Enter = {money(last)}'
        else:
            hint = 'м/к — меню'
        raw = read_input(c(f'\n👉 Ставка {money(MIN_BET)}–{money(profile.balance)} '
                           f'({hint}): ', 'GREEN'))
        if raw is None:
            return
        low = raw.strip().lower()
        if low in ('', 'м', 'в'):
            if low == '' and last and MIN_BET <= last <= profile.balance:
                bet = last
            else:
                return
        if not low.isdigit():
            print(c('❌ Введите целое число.', 'RED'))
            press_enter()
            continue
        bet = int(low)
        if bet < MIN_BET or bet > profile.balance:
            print(c(f'❌ Ставка от {money(MIN_BET)} до {money(profile.balance)}.', 'RED'))
            press_enter()
            continue
        kind = _bets_menu()
        if kind is None:
            continue
        if kind in (3, 4, 5):
            num = {3: 4, 4: 5, 5: 6}[kind]
            unit = PLACE_MIN[num]
            if bet % unit:
                fixed = bet // unit * unit
                if fixed == 0:
                    print(c(f'❌ Place {num} требует ставку, кратную {unit}.', 'RED'))
                    press_enter()
                    continue
                print(c(f'ℹ️  Ставка округлена до {money(fixed)} (кратно {unit}).', 'GRAY'))
                bet = fixed
            profile.last_bet['craps'] = bet
            profile.balance -= bet
            profile.save()
            returned = _play_place(profile, bet, num)
        elif kind == 6:
            profile.last_bet['craps'] = bet
            profile.balance -= bet
            profile.save()
            returned = _play_field(profile, bet)
        else:
            profile.last_bet['craps'] = bet
            profile.balance -= bet
            profile.save()
            returned, odds = _play_line(profile, bet, reverse=kind == 2)
            bet += odds

        profile.balance += returned
        profit = returned - bet
        if profit > 0:
            beep()
            print(c(f'\n🎉 Выигрыш {money(profit).replace("-", "+")}!', 'GREEN'))
        elif profit < 0:
            print(c(f"\n💸 Проигрыш {money(-profit)}.", 'RED'))
        else:
            print(c('\n🔄 В ноль.', 'GRAY'))
        print(c(f'💰 Баланс: {money(profile.balance)}', 'YELLOW'))
        profile.record('craps', bet, returned)
        again = read_input(c('\nEnter — ещё бросок, M — меню: ', 'GREEN'))
        if again is None or again.strip().lower() in ('м', 'в'):
            return