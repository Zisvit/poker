#!/usr/bin/env python3
"""🎰 CASINO ROYALE — главное меню: слоты, рулетка, блэкджек, техасский холдем."""

import os
import sys

from casino.core import (ACHIEVEMENTS, MIN_BET, SAVE_PATH, START_BALANCE,
                         Profile, apply_settings, beep, box, c, challenge_desc,
                         clear_screen, confirm, frame, money, press_enter,
                         read_input, read_int, title)
from casino.slots import play_slots
from casino.roulette import play_roulette
from casino.blackjack import play_blackjack
from casino.holdem import play_holdem
from casino.craps import play_craps

BANNER = [
    ' ██████╗ █████╗ ███████╗██╗███╗   ██╗ ██████╗ ',
    '██╔════╝██╔══██╗██╔════╝██║████╗  ██║██╔═══██╗',
    '██║     ███████║███████╗██║██╔██╗ ██║██║   ██║',
    '██║     ██╔══██║╚════██║██║██║╚██╗██║██║   ██║',
    '╚██████╗██║  ██║███████║██║██║ ╚████║╚██████╔╝',
    ' ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝╚═╝  ╚═══╝ ╚═════╝ ',
]

GAME_NAMES = {
    'slots': 'Слоты',
    'roulette': 'Рулетка',
    'craps': 'Крэпс',
    'blackjack': 'Блэкджек',
    'holdem': 'Холдем',
    'tournament': 'Турниры',
}

SPARK = '▁▂▃▄▅▆▇█'


def sparkline(values, width=24):
    """ASCII-график баланса по последним партиям."""
    values = values[-width:]
    if not values or len(set(values)) < 2:
        return c('─' * width, 'GRAY')
    lo, hi = min(values), max(values)
    cells = []
    for v in values:
        idx = int((v - lo) / (hi - lo) * (len(SPARK) - 1))
        cells.append(c(SPARK[idx], 'GREEN' if v >= values[0] else 'YELLOW'))
    return ''.join(cells)


def challenge_progress(profile, item):
    """Текущий прогресс задания: (current, target)."""
    day = profile.challenges.get('date', '')
    game, kind, target = item['game'], item['kind'], item['target']
    if kind == 'profit':
        return profile.sessions.get(day, {}).get('profit', 0), target
    g = profile.daily.get(day, {}).get(game, {})
    if kind == 'plays':
        return g.get('plays', 0), target
    if kind == 'wins':
        return g.get('wins', 0), target
    if kind == 'best':
        return g.get('best', 0), target
    return 0, target


def show_challenges(profile):
    while True:
        clear_screen()
        title('🎯  Е Ж Е Д Н Е В Н Ы Е   З А Д А Н И Я', 'GREEN')
        day = profile.challenges.get('date', '')
        if day:
            print(c(f'  Сегодня: {day[8:10]}.{day[5:7]}.{day[2:4]} · '
                    f'новые задания появляются каждый день', 'GRAY'))
        print()
        items = profile.challenges.get('items') or []
        done = 0
        for item in items:
            if item.get('done'):
                done += 1
            desc = challenge_desc(item)
            if item.get('done'):
                print(c(f'   ✅ {desc}   🎁 +{money(item["reward"])}', 'GREEN'))
            else:
                cur, target = challenge_progress(profile, item)
                print(c(f'   🕓 {desc} — {min(cur, target)}/{target}   '
                        f'🎁 +{money(item["reward"])}', 'YELLOW'))
        print()
        if done == len(items) and items:
            print(c('   🎉 Все задания на сегодня выполнены!', 'GREEN'))
        print(c(f'   Итого выполнено: {done}/{len(items)}', 'BLUE'))
        choice = read_input(c('\nEnter — в меню: ', 'GREEN'))
        if choice is None or choice.strip() == '':
            return


def show_stats(profile):
    clear_screen()
    title('📊  С Т А Т И С Т И К А', 'BLUE')
    header = f"{'Игра':<14}{'Игр':>6}{'Побед':>7}{'% побед':>9}{'Профит':>10}{'Лучший':>10}"
    print(c(header, 'YELLOW'))
    print(c('─' * len(header), 'GRAY'))
    total_plays = total_wins = total_profit = 0
    for key, name in GAME_NAMES.items():
        s = profile.stat(key)
        total_plays += s['plays']
        total_wins += s['wins']
        total_profit += s['profit']
        winrate = s['wins'] / s['plays'] * 100 if s['plays'] else 0
        color = 'GREEN' if s['profit'] >= 0 else 'RED'
        best_profit = c(money(s.get('best', 0)), 'GREEN')
        print(f"{name:<14}{s['plays']:>6}{s['wins']:>7}{winrate:>8.0f}%{c(money(s['profit']), color):>10}{'':>2}{best_profit:>10}")
    print(c('─' * len(header), 'GRAY'))
    total_color = 'GREEN' if total_profit >= 0 else 'RED'
    print(f"{'ИТОГО':<14}{total_plays:>6}{total_wins:>7}{'':>9}{c(money(total_profit), total_color):>10}")
    print()
    print(c(f"🏆 Рекордный выигрыш за партию: {money(profile.biggest)}", 'GREEN'))
    if profile.history:
        print()
        print(c('📈 График баланса (последние партии):', 'BLUE'))
        print('   ' + sparkline(profile.history))
    if profile.board:
        print()
        print(c('🏅 Доска почёта (топ-10 лучших партий):', 'YELLOW'))
        for i, entry in enumerate(profile.board, 1):
            sday = f"{entry['date'][8:10]}.{entry['date'][5:7]}"
            gname = GAME_NAMES.get(entry['game'], entry['game'])
            print(c(f'   {i:>2}. {money(entry["profit"]):>8} — {gname:<14}{sday}', 'GRAY'))
    if profile.sessions:
        print()
        print(c('🗓 Сессии по дням (последние 10):', 'BLUE'))
        days = sorted(profile.sessions.items())[-10:]
        print(c(f"   {'Дата':<12}{'Игр':>5}{'Побед':>7}{'Профит':>10}", 'YELLOW'))
        for day, s in days:
            sday = f"{day[8:10]}.{day[5:7]}.{day[2:4]}"
            color = 'GREEN' if s['profit'] >= 0 else 'RED'
            print(f"   {sday:<12}{s['plays']:>5}{s['wins']:>7}{c(money(s['profit']), color):>10}")
        total = sum(s['profit'] for s in profile.sessions.values())
        print(c(f"   {'ВСЕГО':<12}{'':>5}{'':>7}{c(money(total), 'GREEN' if total >= 0 else 'RED'):>10}"))
    unlocked = [ACHIEVEMENTS[a] for a in profile.achievements if a in ACHIEVEMENTS]
    if unlocked:
        print()
        print(c('🏅 Достижения:', 'YELLOW'))
        for name, desc in unlocked:
            print(c(f'   ✓ {name} — {desc}', 'GRAY'))
    else:
        print()
        print(c('🏅 Достижений пока нет — выигрывайте в играх!', 'GRAY'))
    press_enter()


def cashier(profile):
    while True:
        clear_screen()
        title('💼  К А С С А', 'YELLOW')
        balance_lines = [
            c(f'💰 Баланс: {money(profile.balance)}', 'GREEN'),
            c(f'🏆 Рекорд за партию: {money(profile.biggest)}', 'YELLOW'),
        ]
        total_profit = sum(s['profit'] for s in profile.stats.values())
        balance_lines.append(c(f'📈 Суммарный профит: {money(total_profit)}',
                               'GREEN' if total_profit >= 0 else 'RED'))
        for line in frame(balance_lines, title='│ 💼 ФИНАНСЫ │', color='WHITE', width=40):
            print(line)
        print()
        print(' 1) 💵 Депозит')
        print(' 2) 🔄 Сброс профиля')
        print(' 0) Назад')
        raw = read_input(c('\n👉 Выбор: ', 'GREEN'))
        if raw is None:
            return
        choice = raw.strip().lower()
        if choice in ('0', 'm', 'в'):
            return
        if choice == '1':
            clear_screen()
            title('💵  Д Е П О З И Т', 'GREEN')
            print(c(f'💰 Текущий баланс: {money(profile.balance)}', 'GREEN'))
            print(' 1) +500')
            print(' 2) +1000')
            print(' 3) +5000')
            print(' 4) Своя сумма')
            print(' 0) Назад')
            dep = read_int('👉 Депозит: ', 0, 4)
            if dep is None or dep == 0:
                continue
            if dep == 4:
                amount = read_int('Введите сумму (кратно 100): ', 100, 1_000_000)
                if amount is None:
                    continue
                amount = round(amount / 100) * 100
            else:
                amount = {1: 500, 2: 1000, 3: 5000}[dep]
            profile.balance += amount
            profile.save()
            print(c(f'💵 На счёт зачислено {money(amount)}!', 'GREEN'))
            press_enter()
        elif choice == '2':
            if confirm('Удалить сохранение и начать с $1000?'):
                try:
                    os.remove(SAVE_PATH)
                except OSError:
                    pass
                profile.balance = START_BALANCE
                profile.stats = {}
                profile.biggest = 0
                profile.save()
                print(c('🔄 Профиль сброшен.', 'YELLOW'))
                press_enter()


ACCENTS = {'1': 'PURPLE', '2': 'BLUE', '3': 'GREEN', '4': 'CYAN', '5': 'RED'}
ACCENT_NAMES = {'PURPLE': 'Пурпурный', 'BLUE': 'Голубой', 'GREEN': 'Зелёный',
                'CYAN': 'Бирюзовый', 'RED': 'Красный'}


def settings_menu(profile):
    while True:
        clear_screen()
        title('⚙️  Н А С Т Р О Й К И', 'BLUE')
        speed = profile.settings.get('speed', 1)
        accent = profile.settings.get('accent', 'PURPLE')
        sound = profile.settings.get('sound', True)
        print(c(f' 1) Скорость анимаций: {speed}', 'YELLOW'))
        print('    1 — норма · 2 — быстро · 3 — турбо')
        print(c(f' 2) Акцентный цвет: {ACCENT_NAMES.get(accent, accent)}', 'YELLOW'))
        print(c(f' 3) Звук: {"🔊 вкл" if sound else "🔇 выкл"}', 'YELLOW'))
        print(' 0) Назад')
        print()
        print(c('ℹ️  Настройки сохраняются автоматически.', 'GRAY'))
        name = read_input(c('\n👉 Выбор: ', 'GREEN'))
        if name is None:
            return
        low = name.strip().lower()
        if low in ('0', 'м', 'в'):
            return
        elif low == '1':
            speed = read_int('🎞 Скорость (1 = норма, 2 = быстро, 3 = турбо): ', 1, 3)
            if speed is None:
                continue
            profile.settings['speed'] = speed
            profile.save()
            apply_settings(profile)
            beep()
        elif low == '2':
            print()
            for key, color in ACCENTS.items():
                name_c = ACCENT_NAMES[color]
                print(c(f' {key}) {name_c}', color if color != 'CYAN' else 'BLUE'))
            pick = read_input('🎨 Акцентный цвет: ')
            if pick is None:
                continue
            pick = pick.strip().lower()
            if pick in ACCENTS:
                profile.settings['accent'] = ACCENTS[pick]
                profile.save()
                apply_settings(profile)
                beep()
                print(c(f'Акцент: {ACCENT_NAMES[ACCENTS[pick]]}', 'GREEN'))
                press_enter()
            else:
                print(c('❌ Выберите номер цвета.', 'RED'))
        elif low == '3':
            profile.settings['sound'] = not sound
            profile.save()
            apply_settings(profile)
            if profile.settings['sound']:
                beep(2)
            print(c(f'Звук: {"включён" if profile.settings["sound"] else "выключен"}', 'GREEN'))
            press_enter()
        else:
            print(c('❌ 1 — скорость, 2 — цвет, 3 — звук, 0 — назад.', 'RED'))
            press_enter()


def show_rules():
    while True:
        clear_screen()
        title('📖  П Р А В И Л А', 'YELLOW')
        lines = [
            ('🎰 Слоты', 'Барабаны 3×3, линии 1/3/5. Три одинаковых символа подряд — '
             'выигрыш ×5–20 от ставки линии, пара — ×2. 💎💎💎 — джекпот ×20.'),
            ('🎡 Рулетка', 'Европейская: одно «0». Ставки на число (35:1), сплит (17:1), '
             'улица (11:1), угол (8:1), цвет/чёт/половина (1:1), дюжина и колонка (2:1). '
             'Французские секторы: Voisins (17 номеров), Tiers (12), Orphelins (8). '
             'На «0» половина ставок «цвет/чёт/1-18» возвращается (La Partage).'),
            ('🎲 Крэпс', 'Два кубика, суммы 2-12. Под линию (Pass): 7/11 — выигрыш, '
             '2/3/12 — крэпс, иначе «точка», которую нужно повторить до 7 (1:1). '
             'Против линии (Don\'t): наоборот, 12 на первом броске — возврат. '
             'Place 4/10 — 9:5, 5/9 — 7:5, 6/8 — 7:6 (число раньше 7). '
             'Поле: 2/3/4/9/10/11/12, где 2 и 12 платят 2:1. Odds (x2 за линией) — '
             'честная ставка без края казино.'),
            ('🃏 Блэкджек', 'Цель: набрать ближе к 21, чем дилер, не перебирая. '
             'Король/дама/валет = 10, туз = 1 или 11. Сплит пар, удвоение после первых '
             'двух карт, блэкджек (туз+10) платит 3:2. Страховка доступна при тузе '
             'дилера. Дилер берёт до 17.'),
            ('♠ Техасский холдем', 'Две личные карты + 5 общих. Блайнды: малый/большой '
             'перед каждой раздачей. Круг ставок из 4 этапов: префлоп, флоп, тёрн, '
             'ривер. Лишние 4 рейза за круг. Кнопки: F — фолд, C — чек/колл, '
             'R — рейз, A — ол-ин, E — шансы (Монте-Карло). На 25 секунд молчания '
             '— автофолд. Оппоненты играют по стилям 🔥/🧊/🐟. При ол-инах '
             'банк делится на побочные (сайд-поты).'),
            ('🏆 Турнир', '6 игроков, одинаковые стеки по 1000, взнос 500. '
             'Блайнды удваиваются каждые 6 рук. Кто теряет стек — выбывает. '
             'Призы: 1-е место 1500, 2-е 1000, 3-е 500.'),
            ('💼 Касса', 'Депозит пополняет баланс, сброс удаляет весь профиль '
             '(баланс, статистику, достижения).'),
        ]
        for name, text in lines:
            print(c(f'• {name}', 'BLUE'))
            for chunk in [text[i:i + 88] for i in range(0, len(text), 88)]:
                print(c(f'    {chunk}', 'GRAY'))
            print()
        choice = read_input(c('Enter — в меню: ', 'GREEN'))
        if choice is None or choice.strip() == '':
            return


def main_menu(profile):
    clear_screen()
    for line in box(BANNER, 'PURPLE'):
        print(line)
    print(c('   🎰 СЛОТЫ   •   🎡 РУЛЕТКА   •   🎲 КРЭПС   •   🃏 БЛЭКДЖЕК   •   ♠ ХОЛДЕМ', 'GRAY'))
    print()
    items = profile.challenges.get('items') or []
    done = sum(1 for i in items if i.get('done'))
    challenges_line = (f'{done}/{len(items)} выполнено' if items else '—')
    menu_lines = [
        c(f'💰 Баланс: {money(profile.balance)}', 'GREEN'),
        c(f'🏆 Рекорд: {money(profile.biggest)}', 'YELLOW'),
        c(f'🎯 Задания: {challenges_line}', 'BLUE'),
        '',
        ' 1) 🎰 Слоты',
        ' 2) 🎡 Рулетка',
        ' 3) 🎲 Крэпс',
        ' 4) 🃏 Блэкджек',
        ' 5) ♠ Техасский холдем',
        ' 6) 📊 Статистика',
        ' 7) 💼 Касса и профиль',
        ' 8) 💵 Быстрый депозит +1000',
        ' 9) ⚙️ Настройки',
        ' 10) 📖 Правила',
        ' 11) 🎯 Ежедневные задания',
        ' Q) Выход',
    ]
    if profile.balance < MIN_BET * 5:
        print(c(f'💸 Баланс низкий ({money(profile.balance)}) — пополните в кассе '
                f'(пункт 7) или быстрый депозит (8).', 'RED'))
    for line in menu_lines:
        print(line)
    return read_input(c('\n👉 Выбор: ', 'GREEN'))


def run(profile):
    while True:
        choice = main_menu(profile)
        if choice is None:
            return
        choice = choice.strip().lower()
        if choice == '1':
            play_slots(profile)
        elif choice == '2':
            play_roulette(profile)
        elif choice == '3':
            play_craps(profile)
        elif choice == '4':
            play_blackjack(profile)
        elif choice == '5':
            play_holdem(profile)
        elif choice == '6':
            show_stats(profile)
        elif choice in ('7', 'к'):
            cashier(profile)
        elif choice == '8':
            profile.balance += 1000
            profile.save()
            print(c('💵 Депозит зачислен: +$1000', 'GREEN'))
            press_enter()
        elif choice == '9':
            settings_menu(profile)
        elif choice == '10':
            show_rules()
        elif choice == '11':
            show_challenges(profile)
        elif choice in ('q', 'в'):
            return
        else:
            print(c('❌ Непонятный выбор', 'RED'))
            press_enter()


def main():
    profile = Profile()
    apply_settings(profile)
    try:
        run(profile)
    except (KeyboardInterrupt, EOFError):
        profile.save()
    print()
    print(c('👋 Спасибо за игру! Баланс сохранён.', 'PURPLE'))
    print(c(f"📊 Итоговый баланс: {money(profile.balance)}", 'BLUE'))
    sys.exit(0)


if __name__ == '__main__':
    main()