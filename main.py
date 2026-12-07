#!/usr/bin/env python3
"""🎰 CASINO ROYALE — главное меню казино."""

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
from casino.baccarat import play_baccarat
from casino.video_poker import play_video_poker
from casino.keno import play_keno
from casino.sicbo import play_sicbo
from casino.war import play_war
from casino.hilo import play_hilo
from casino.three_card_poker import play_three_card_poker
from casino.red_dog import play_red_dog
from casino.money_wheel import play_money_wheel
from casino.chuck_a_luck import play_chuck_a_luck
from casino.scratch import play_scratch
from casino.horse_race import play_horse_race
from casino.over_under_7 import play_over_under_7
from casino.crown_anchor import play_crown_anchor
from casino.dice_poker import play_dice_poker
from casino.dice_duel import play_dice_duel
from casino.spin_win import play_spin_win
from casino.coin_flip import play_coin_flip
from casino.mini_roulette import play_mini_roulette
from casino.high_card import play_high_card

from casino.rps import play_rps
from casino.shell_game import play_shell_game
from casino.bingo import play_bingo
from casino.darts import play_darts
from casino.lottery import play_lottery
from casino.ladder import play_ladder

from casino.dragon_tiger import play_dragon_tiger
from casino.plinko import play_plinko
from casino.mines import play_mines
from casino.crash import play_crash
from casino.limbo import play_limbo
from casino.dice_sum import play_dice_sum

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
    'baccarat': 'Баккара',
    'video_poker': 'Видео-покер',
    'keno': 'Кено',
    'sicbo': 'Сик Бо',
    'war': 'Казино Война',
    'hilo': 'Хай-Лоу',
    'three_card_poker': '3-карточный покер',
    'red_dog': 'Ред Дог',
    'money_wheel': 'Колесо фортуны',
    'chuck_a_luck': 'Чак-а-лак',
    'scratch': 'Скретч-карты',
    'horse_race': 'Скачки',
    'over_under_7': 'Больше/Меньше 7',
    'crown_anchor': 'Коронка и Якорь',
    'dice_poker': 'Покер на костях',
    'dice_duel': 'Дуэль костей',
    'spin_win': 'Spin & Win',
    'coin_flip': 'Коин-флип',
    'mini_roulette': 'Мини-рулетка',
    'high_card': 'Высшая карта',
    'rps': 'КНБ',
    'shell_game': 'Напёрстки',
    'bingo': 'Бинго',
    'darts': 'Дартс',
    'lottery': 'Лотерея 6/49',
    'ladder': 'Лестница',
    'dragon_tiger': 'Dragon Tiger',
    'plinko': 'Плинко',
    'mines': 'Мины',
    'crash': 'Краш',
    'limbo': 'Лимбо',
    'dice_sum': 'Сумма костей',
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
    header = f"{'Игра':<18}{'Игр':>6}{'Побед':>7}{'% побед':>9}{'Профит':>10}{'Лучший':>10}"
    print(c(header, 'YELLOW'))
    print(c('─' * len(header), 'GRAY'))
    total_plays = total_wins = total_profit = 0
    for key, name in GAME_NAMES.items():
        s = profile.stat(key)
        if s['plays'] == 0 and key not in ('slots', 'roulette', 'craps', 'blackjack', 'holdem'):
            # show new games only if played, but always show classics? keep compact
            continue
        total_plays += s['plays']
        total_wins += s['wins']
        total_profit += s['profit']
        winrate = s['wins'] / s['plays'] * 100 if s['plays'] else 0
        color = 'GREEN' if s['profit'] >= 0 else 'RED'
        best_profit = c(money(s.get('best', 0)), 'GREEN')
        print(f"{name:<18}{s['plays']:>6}{s['wins']:>7}{winrate:>8.0f}%{c(money(s['profit']), color):>10}{'':>2}{best_profit:>10}")
    print(c('─' * len(header), 'GRAY'))
    total_color = 'GREEN' if total_profit >= 0 else 'RED'
    print(f"{'ИТОГО':<18}{total_plays:>6}{total_wins:>7}{'':>9}{c(money(total_profit), total_color):>10}")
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
                profile.achievements = []
                profile.history = []
                profile.sessions = {}
                profile.board = []
                profile.daily = {}
                profile.last_bet = {}
                profile.challenges = {}
                profile._ensure_challenges()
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
            ('🎰 Слоты', 'Барабаны 3×3, линии 1/3/5. Три одинаковых — ×5–20, пара — ×2.'),
            ('🎡 Рулетка', 'Европейская рулетка: число 35:1, сплит 17:1, угол 8:1, чёт/цвет 1:1, дюжины/колонки 2:1. La Partage на 0.'),
            ('🎲 Крэпс', 'Pass/Don\'t, Place, Field, Odds. 7/11 на come-out выигрывают по линии.'),
            ('🃏 Блэкджек', 'До 21, дилер берёт до 17. Блэкджек 3:2, сплит, удвоение, страховка.'),
            ('♠ Холдем', 'Техасский холдем против ботов. Блайнды, 4 улицы, сайд-поты, турнир.'),
            ('🎴 Баккара', 'Ставка на Игрока/Банкира/Ничью. Ближе к 9. Банкир 0.95:1, Ничья 8:1.'),
            ('🃏 Видео-покер', 'Jacks or Better: 5 карт, обмен, выплаты от пары валетов до роял-флеша.'),
            ('🔢 Кено', 'Выберите 2–10 чисел из 80, выпадает 20. Плата по совпадениям.'),
            ('🎲 Сик Бо', '3 кости. Малое/Большое, суммы, триплы, конкретные числа.'),
            ('⚔️ Казино Война', 'Старшая карта выигрывает. Равенство — война или сдача половины.'),
            ('📈 Хай-Лоу', 'Угадай выше/ниже. Серия увеличивает множитель, можно забрать.'),
            ('🃏 3-карточный покер', 'Ante/Play против дилера (квалификация с Дамы) + бонус Pair Plus.'),
            ('🐕 Ред Дог', 'Третья карта должна попасть в спред между двумя. Спред 1 → 5:1.'),
            ('🎡 Колесо фортуны', 'Ставка на сектор колеса (1/2/5/10/20/JOKER/CASINO).'),
            ('🎲 Чак-а-лак', 'Ставка на число 1-6, 3 кости. 1/2/3 совпадения = 1:1/2:1/10:1.'),
            ('🎫 Скретч-карты', 'Мгновенная лотерея: открой билет и найди 3 одинаковых символа.'),
            ('🏇 Скачки', 'Ставка на лошадь с фиксированным коэффициентом, симуляция забега.'),
            ('🎲 Больше/Меньше 7', 'Две кости: сумма <7, =7 (4:1) или >7.'),
            ('⚓ Коронка и Якорь', '3 кости с символами, ставка на символ: 1/2/3 совпадения.'),
            ('🎲 Покер на костях', '5 костей, 2 переброса, комбинации с выплатами как в покере.'),
            ('🤺 Дуэль костей', '2 кости против дилера. Дубль бьёт обычную сумму.'),
            ('🌀 Spin & Win', 'Колесо множителей с выбором риска (safe/medium/risky).'),
            ('🪙 Коин-флип', 'Орёл/решка серией, множитель растёт, можно забрать.'),
            ('🎯 Мини-рулетка', 'Рулетка 0-12: число 11:1, цвет/чётность 1:1.'),
            ('🂡 Высшая карта', 'Карта выше дилера — победа, ничья — война или возврат.'),
            ('✊ КНБ', 'Камень-ножницы-бумага против дилера, бонус за серию.'),
            ('🥤 Напёрстки', 'Угадай стакан с шариком (2:1).'),
            ('🎱 Бинго', 'Билет 3x3, розыгрыш 15 номеров, выплаты за линии.'),
            ('🎯 Дартс', 'Бросок в мишень: от мимо до буллсая x50.'),
            ('🍀 Лотерея 6/49', 'Выбери 6 номеров, тираж 6/49.'),
            ('🪜 Лестница', 'Поднимайся по множителям или забирай выигрыш.'),
            ('🐉 Dragon Tiger', 'Две карты: ставка на Дракона, Тигра или ничью.'),
            ('🔻 Плинко', 'Шарик падает в слот с множителем.'),
            ('💣 Мины', 'Открывай клетки 5x5, избегай мин, забирай вовремя.'),
            ('🚀 Краш', 'Забери множитель до обвала.'),
            ('🎯 Лимбо', 'Целевой множитель: результат выше цели — победа.'),
            ('🎲 Сумма костей', 'Угадай сумму 2 кубиков по таблице выплат.'),
        ]
        for name, text in lines:
            print(c(f'• {name}', 'BLUE'))
            print(c(f'    {text}', 'GRAY'))
        print()
        choice = read_input(c('Enter — в меню: ', 'GREEN'))
        if choice is None or choice.strip() == '':
            return


def main_menu(profile):
    clear_screen()
    for line in box(BANNER, 'PURPLE'):
        print(line)
    print(c('   🎰 37 игр • рулетка, покер, кости, карты, краш и мины', 'GRAY'))
    print()
    items = profile.challenges.get('items') or []
    done = sum(1 for i in items if i.get('done'))
    challenges_line = (f'{done}/{len(items)} выполнено' if items else '—')
    print(c(f'💰 Баланс: {money(profile.balance)}   🏆 Рекорд: {money(profile.biggest)}   🎯 Задания: {challenges_line}', 'GREEN'))
    print()
    menu_lines = [
        ' 1) 🎰 Слоты           14) 🎡 Колесо фортуны',
        ' 2) 🎡 Рулетка         15) 🎲 Чак-а-лак',
        ' 3) 🎲 Крэпс           16) 🎫 Скретч-карты',
        ' 4) 🃏 Блэкджек        17) 🏇 Скачки',
        ' 5) ♠  Холдем          18) 🎲 Больше/Меньше 7',
        ' 6) 🎴 Баккара         19) ⚓ Коронка и Якорь',
        ' 7) 🃏 Видео-покер     20) 🎲 Покер на костях',
        ' 8) 🔢 Кено            21) 🤺 Дуэль костей',
        ' 9) 🎲 Сик Бо          22) 🌀 Spin & Win',
        '10) ⚔️  Казино Война   23) 🪙 Коин-флип',
        '11) 📈 Хай-Лоу         24) 🎯 Мини-рулетка',
        '12) 🃏 3-карточный     25) 🂡 Высшая карта',
        '13) 🐕 Ред Дог        26) ✊ КНБ',
        '                        27) 🥤 Напёрстки',
        '                        28) 🎱 Бинго',
        '                        29) 🎯 Дартс',
        '                        30) 🍀 Лотерея 6/49',
        '                        31) 🪜 Лестница',
        '                        32) 🐉 Dragon Tiger',
        '                        33) 🔻 Плинко',
        '                        34) 💣 Мины',
        '                        35) 🚀 Краш',
        '                        36) 🎯 Лимбо',
        '                        37) 🎲 Сумма костей',
        '',
        ' S) 📊 Статистика      D) 💵 Депозит +1000',
        ' C) 💼 Касса           O) ⚙️  Настройки',
        ' R) 📖 Правила         T) 🎯 Задания',
        ' Q) Выход',
    ]
    if profile.balance < MIN_BET * 5:
        print(c(f'💸 Баланс низкий ({money(profile.balance)}) — пополните в кассе (C) или депозит (D).', 'RED'))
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
            play_baccarat(profile)
        elif choice == '7':
            play_video_poker(profile)
        elif choice == '8':
            play_keno(profile)
        elif choice == '9':
            play_sicbo(profile)
        elif choice == '10':
            play_war(profile)
        elif choice == '11':
            play_hilo(profile)
        elif choice == '12':
            play_three_card_poker(profile)
        elif choice == '13':
            play_red_dog(profile)
        elif choice == '14':
            play_money_wheel(profile)
        elif choice == '15':
            play_chuck_a_luck(profile)
        elif choice == '16':
            play_scratch(profile)
        elif choice == '17':
            play_horse_race(profile)
        elif choice == '18':
            play_over_under_7(profile)
        elif choice == '19':
            play_crown_anchor(profile)
        elif choice == '20':
            play_dice_poker(profile)
        elif choice == '21':
            play_dice_duel(profile)
        elif choice == '22':
            play_spin_win(profile)
        elif choice == '23':
            play_coin_flip(profile)
        elif choice == '24':
            play_mini_roulette(profile)
        elif choice == '25':
            play_high_card(profile)
        elif choice == '26':
            play_rps(profile)
        elif choice == '27':
            play_shell_game(profile)
        elif choice == '28':
            play_bingo(profile)
        elif choice == '29':
            play_darts(profile)
        elif choice == '30':
            play_lottery(profile)
        elif choice == '31':
            play_ladder(profile)
        elif choice == '32':
            play_dragon_tiger(profile)
        elif choice == '33':
            play_plinko(profile)
        elif choice == '34':
            play_mines(profile)
        elif choice == '35':
            play_crash(profile)
        elif choice == '36':
            play_limbo(profile)
        elif choice == '37':
            play_dice_sum(profile)
        elif choice in ('s', 'ы', 'stat'):
            show_stats(profile)
        elif choice in ('c', 'с', 'cashier'):
            cashier(profile)
        elif choice in ('d', 'в', 'dep'):
            profile.balance += 1000
            profile.save()
            print(c('💵 Депозит зачислен: +$1000', 'GREEN'))
            press_enter()
        elif choice in ('o', 'щ', 'settings'):
            settings_menu(profile)
        elif choice in ('r', 'к', 'rules'):
            show_rules()
        elif choice in ('t', 'е', 'tasks'):
            show_challenges(profile)
        elif choice in ('q', 'й', 'quit', 'exit'):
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
