"""🎡 Европейская рулетка: анимированное колесо с шариком, 9 типов ставок."""

import math
import random
import re
import sys
import time

from .core import (COLORS, MIN_BET, a_sleep, beep, c, clear_screen, flush,
                   hide_cursor, money, press_enter, read_int, read_input,
                   show_cursor, title)

# Порядок карманов на реальном европейском колесе
WHEEL_ORDER = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30,
               8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7,
               28, 12, 35, 3, 26]

CX, CY = 31, 13
RING_A, RING_B = 21.0, 9.0
FLY_A, FLY_B = 23.0, 9.8
REST_R = 21.6

ROWS = [
    [3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36],
    [2, 5, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35],
    [1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34],
]

RED_NUMBERS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}

COLUMNS = {1: set(ROWS[2]), 2: set(ROWS[1]), 3: set(ROWS[0])}

POSITIONS = {}
for _r, row in enumerate(ROWS):
    for _c, num in enumerate(row):
        POSITIONS[num] = (_r, _c)


def color_of(num):
    if num == 0:
        return 'GREEN'
    return 'RED' if num in RED_NUMBERS else 'WHITE'


def split_pairs():
    pairs = set()
    for r in range(3):
        for c in range(11):
            pairs.add(frozenset((ROWS[r][c], ROWS[r][c + 1])))
    for r in range(2):
        for c in range(12):
            pairs.add(frozenset((ROWS[r][c], ROWS[r + 1][c])))
    for neighbor in (1, 2, 3):
        pairs.add(frozenset((0, neighbor)))
    return pairs


SPLITS = split_pairs()


def is_adjacent(a, b):
    return frozenset((a, b)) in SPLITS


def is_corner(nums):
    if len(nums) != 4 or any(n not in POSITIONS for n in nums):
        return False
    coords = [POSITIONS[n] for n in nums]
    rows = sorted({p[0] for p in coords})
    cols = sorted({p[1] for p in coords})
    if len(rows) != 2 or len(cols) != 2:
        return False
    if rows[1] != rows[0] + 1 or cols[1] != cols[0] + 1:
        return False
    return {POSITIONS[n] for n in nums} == {(rows[0], cols[0]), (rows[0], cols[1]),
                                            (rows[1], cols[0]), (rows[1], cols[1])}


def street_numbers(block):
    return {3 * block - 2, 3 * block - 1, 3 * block}


def dozen_numbers(d):
    return set(range(12 * (d - 1) + 1, 12 * d + 1))


# Французские секторные ставки (call bets) — номера по реальному колесу
def _wheel_sector(start_num, count):
    """`count` подряд идущих по колесу номеров, начиная с start_num."""
    n = len(WHEEL_ORDER)
    start = WHEEL_ORDER.index(start_num)
    return {WHEEL_ORDER[(start + i) % n] for i in range(count)}


VOISINS_NUMS = _wheel_sector(22, 17)   # соседи нуля, 22 → 25 через 0
TIERS_NUMS = _wheel_sector(27, 12)     # треть колеса напротив нуля
ORPHELINS_NUMS = _wheel_sector(1, 5) | _wheel_sector(17, 3)

CALL_BETS = {
    'voisins': ('Соседи нуля (Voisins)', 17, 36 / 17 - 1, VOISINS_NUMS),
    'tiers': ('Тьерс (Tiers)', 12, 36 / 12 - 1, TIERS_NUMS),
    'orphelins': ('Сироты (Orphelins)', 8, 36 / 8 - 1, ORPHELINS_NUMS),
}


def bet_wins(bet, num):
    kind = bet['kind']
    if kind == 'num':
        return num == bet['number']
    if kind in ('split', 'street', 'corner', 'half', 'dozen', 'column', 'call'):
        return num in bet['numbers']
    if kind == 'color':
        return num != 0 and color_of(num) == bet['color']
    if kind == 'parity':
        return num != 0 and num % 2 == (0 if bet['parity'] == 'even' else 1)
    return False


def la_partage(bet, num):
    """При выпадении 0 половина «равных» ставок (цвет/чёт/1-18) возвращается."""
    return num == 0 and bet['kind'] in ('color', 'parity', 'half')


def bet_label(bet):
    kind = bet['kind']
    if kind == 'num':
        return f"Число {bet['number']}"
    if kind == 'split':
        return f"Сплит {'+'.join(map(str, sorted(bet['numbers'])))}"
    if kind == 'street':
        return f"Улица {'+'.join(map(str, sorted(bet['numbers'])))}"
    if kind == 'corner':
        return f"Угол {'+'.join(map(str, sorted(bet['numbers'])))}"
    if kind == 'color':
        return f"Цвет {'🔴' if bet['color'] == 'RED' else '⚫'}"
    if kind == 'parity':
        return 'Чётное' if bet['parity'] == 'even' else 'Нечетное'
    if kind == 'half':
        return '1-18' if bet['half'] == 'low' else '19-36'
    if kind == 'dozen':
        return f"Дюжина {bet['dozen']}"
    if kind == 'column':
        return f"Колонка {bet['column']}"
    if kind == 'call':
        return f"{CALL_BETS[bet['sector']][0]}"
    return '?'


def parse_numbers(raw):
    return [int(x) for x in re.split(r'[ ,;]+', raw.strip()) if x.isdigit()]


def ask_number():
    n = read_int("Число (0-36): ", 0, 36)
    if n is None:
        return None
    return {'kind': 'num', 'number': n, 'mult': 35}


def ask_split():
    raw = read_input("Два соседних числа (например: 1 4): ")
    if raw is None:
        return None
    nums = parse_numbers(raw)
    if len(nums) != 2:
        print(c("❌ Нужно ровно два числа", 'RED'))
        return None
    if not is_adjacent(*nums):
        print(c("❌ Числа не соседние", 'RED'))
        return None
    return {'kind': 'split', 'numbers': set(nums), 'mult': 17}


def ask_street():
    b = read_int("Блок 1-12 (1 = числа 1,2,3): ", 1, 12)
    if b is None:
        return None
    return {'kind': 'street', 'numbers': street_numbers(b), 'mult': 11}


def ask_corner():
    raw = read_input("Четыре числа углом (например: 1 2 4 5): ")
    if raw is None:
        return None
    nums = set(parse_numbers(raw))
    if len(nums) != 4:
        print(c("❌ Нужно четыре разных числа", 'RED'))
        return None
    if not is_corner(nums):
        print(c("❌ Числа не образуют угол 2×2", 'RED'))
        return None
    return {'kind': 'corner', 'numbers': nums, 'mult': 8}


def ask_color():
    choice = read_int("1) 🔴 Красное  2) ⚫ Чёрное: ", 1, 2)
    if choice is None:
        return None
    return {'kind': 'color', 'color': 'RED' if choice == 1 else 'BLACK', 'mult': 1}


def ask_parity():
    choice = read_int("1) Чётное  2) Нечетное: ", 1, 2)
    if choice is None:
        return None
    return {'kind': 'parity', 'parity': 'even' if choice == 1 else 'odd', 'mult': 1}


def ask_half():
    choice = read_int("1) 1-18  2) 19-36: ", 1, 2)
    if choice is None:
        return None
    half = 'low' if choice == 1 else 'high'
    return {'kind': 'half', 'half': half,
            'numbers': set(range(1, 19)) if half == 'low' else set(range(19, 37)),
            'mult': 1}


def ask_dozen():
    d = read_int("Дюжина: 1) 1-12  2) 13-24  3) 25-36: ", 1, 3)
    if d is None:
        return None
    return {'kind': 'dozen', 'dozen': d, 'numbers': dozen_numbers(d), 'mult': 2}


def ask_column():
    cnum = read_int("Колонка: 1) 1,4,7..34  2) 2,5,8..35  3) 3,6,9..36: ", 1, 3)
    if cnum is None:
        return None
    return {'kind': 'column', 'column': cnum, 'numbers': COLUMNS[cnum], 'mult': 2}


ASKERS = [None, ask_number, ask_split, ask_street, ask_corner,
          ask_color, ask_parity, ask_half, ask_dozen, ask_column]


def read_choice(max_choice):
    """Выбор пункта меню: цифра, 0/m/в — «в меню» (вернёт 0). None — прервано."""
    while True:
        raw = read_input("👉 Выбор: ")
        if raw is None:
            return None
        raw = raw.strip().lower()
        if raw in ('m', 'в', '0'):
            return 0
        if raw.isdigit() and 1 <= int(raw) <= max_choice:
            return int(raw)
        print(c(f"❌ Введите число от 0 до {max_choice}", 'RED'))


def place_bet():
    print(c("Тип ставки:", 'YELLOW'))
    options = [
        ' 1) Число          (35:1)',
        ' 2) Сплит          (17:1)',
        ' 3) Улица          (11:1)',
        ' 4) Угол           (8:1)',
        ' 5) Красное/Чёрное (1:1)',
        ' 6) Чёт/Нечет      (1:1)',
        ' 7) 1-18 / 19-36   (1:1)',
        ' 8) Дюжина         (2:1)',
        ' 9) Колонка        (2:1)',
        '10) Французские секторные',
        ' 0) Отмена',
    ]
    for line in options:
        print(c(line, 'GRAY'))
    kind = read_int("👉 Выбор: ", 0, 10)
    if kind is None or kind == 0:
        return None
    if kind == 10:
        return ask_call_bet()
    return ASKERS[kind]()


def ask_call_bet():
    print(c("Секторная ставка (номера по колесу, точный край казино 2.7%):", 'YELLOW'))
    for i, (key, (name, count, mult, _numbers)) in enumerate(CALL_BETS.items(), 1):
        print(c(f"  {i}) {name} — {count} номеров ({mult:.2f}:1)", 'GRAY'))
    choice = read_int("👉 Выбор: ", 1, len(CALL_BETS))
    if choice is None:
        return None
    key = list(CALL_BETS)[choice - 1]
    name, _count, mult, numbers = CALL_BETS[key]
    return {'kind': 'call', 'sector': key, 'numbers': numbers, 'mult': mult,
            'label': name}


def table_lines():
    lines = ['   ' + c('0', 'GREEN')]
    for row in ROWS:
        cells = [c(f'{num:>2}', color_of(num)) for num in row]
        lines.append('   ' + ' '.join(cells))
    lines.append('   ' + c('Дюжины: 1-12 | 13-24 | 25-36    '
                           'Колонки: 1,4,7..34 | 2,5,8..35 | 3,6,9..36', 'GRAY'))
    return lines


def wheel_frame(ball_phi, ball_r, trail, hl_num):
    """Отрисовывает кадр колеса. trail — список (угол, радиус) от нового к старому."""
    W = 2 * CX + 4
    H = 2 * CY + 5
    canvas = [[None] * W for _ in range(H)]

    def put(x, y, ch, color):
        xi, yi = round(x), round(y)
        if 0 <= yi < H and 0 <= xi < W:
            canvas[yi][xi] = (ch, color)

    def put_text(text, x, y, color):
        for i, ch in enumerate(text):
            put(x + i, y, ch, color)

    # кольца колеса
    steps = 180
    for k in range(steps):
        a = 2 * math.pi * k / steps
        put(CX + 17.0 * math.sin(a), CY - 7.2 * math.cos(a), '·', 'GRAY')
        put(CX + FLY_A * math.sin(a), CY - FLY_B * math.cos(a), '·', 'GRAY')
    for k in range(90):
        a = 2 * math.pi * k / 90
        put(CX + 5.5 * math.sin(a), CY - 2.4 * math.cos(a), '·', 'GRAY')
    put(CX, CY, '●', 'BLUE')

    # карманы с числами
    n = len(WHEEL_ORDER)
    for i, num in enumerate(WHEEL_ORDER):
        phi = 2 * math.pi * i / n
        x = CX + RING_A * math.sin(phi)
        y = CY - RING_B * math.cos(phi)
        color = 'REV' if hl_num == num else color_of(num)
        put_text(f'{num:>2}', x - 1, y, color)

    # шарик и след
    trail_styles = [('◕', 'WHITE'), ('○', 'GRAY'), ('·', 'GRAY'),
                    ('·', 'DIM'), ('·', 'DIM')]
    for i, (phi, r) in enumerate(trail):
        if i == 0:
            put_text('●', CX + r * math.sin(phi) - 0.5, CY - r * math.cos(phi), 'YELLOW')
        else:
            ch, color = trail_styles[min(i, len(trail_styles)) - 1]
            put(CX + r * math.sin(phi), CY - r * math.cos(phi), ch, color)

    R = COLORS['RESET']
    rows = []
    for y in range(H):
        line = ''
        for x in range(W):
            cell = canvas[y][x]
            if cell is None:
                line += ' '
            else:
                ch, color = cell
                if color == 'REV':
                    line += f"{COLORS['REV']}{ch}{R}"
                else:
                    line += f"{COLORS[color]}{ch}{R}"
        rows.append(line.rstrip())
    return rows


def _draw_frames(rows):
    sys.stdout.write('\033[H')
    for row in rows:
        sys.stdout.write(row + '\033[K\n')
    sys.stdout.write('\033[J')
    flush()


def wheel_spin(final_num):
    """Анимированный спин: шарик летит по колесу, замедляется и падает в карман."""
    clear_screen()
    hide_cursor()
    n = len(WHEEL_ORDER)
    phi_win = 2 * math.pi * WHEEL_ORDER.index(final_num) / n
    spins = 5.0 + random.random() * 1.6
    total_angle = 2 * math.pi * spins
    duration = 4.4
    dt = 0.04
    start = time.time()
    trail = []
    try:
        while True:
            t = min((time.time() - start) / duration, 1.0)
            ease = 1 - (1 - t) ** 3
            phi = phi_win + total_angle * (1 - ease)
            r = FLY_A - (FLY_A - REST_R) * min(t / 0.78, 1.0)
            if phi > phi_win:
                trail.append((phi, r))
            if len(trail) > 12:
                trail.pop(0)
            rows = [c('🎡  К Р У Т И М   К О Л Е С О ...', 'BLUE'), ''] + wheel_frame(phi, r, trail, None)
            _draw_frames(rows)
            if t >= 1:
                break
            a_sleep(dt)
        # шарик упал — вспышка выигрышного кармана
        for k in range(7):
            rows = [c('🎯  Ш А Р И К   В  К А Р М А Н Е !', 'YELLOW'), ''] + \
                   wheel_frame(phi_win, REST_R, [], final_num if k % 2 == 0 else None)
            _draw_frames(rows)
            a_sleep(0.16)
    finally:
        show_cursor()
        flush()


def play_roulette(profile):
    clear_screen()
    bets = []
    recent = []
    while True:
        clear_screen()
        title('🎡  Р У Л Е Т К А', 'PURPLE')
        print(c(f"💰 Баланс: {money(profile.balance)}", 'GREEN'))
        print()
        for line in table_lines():
            print(line)
        print()
        if recent:
            nums = ' '.join(c(f'{n:>2}', color_of(n)) for n in reversed(recent[-8:]))
            print(c('🕘 Последние номера: ', 'GRAY') + nums)
            print()
        if bets:
            print(c("Ставки на столе:", 'YELLOW'))
            for i, bet in enumerate(bets, 1):
                mult = f"{bet['mult']:.2f}" if bet['mult'] % 1 else f"{bet['mult']:.0f}"
                print(c(f"  {i}. {bet_label(bet)} — {money(bet['amount'])} (x{mult})", 'GRAY'))
            print(c(f"  Итого: {money(sum(b['amount'] for b in bets))}", 'YELLOW'))
        else:
            print(c("Ставок нет.", 'GRAY'))
        print()
        print(" 1) 🎯 Добавить ставку")
        print(" 2) 🎡 Крутить колесо")
        print(" 3) 🧹 Очистить ставки")
        print(" 0) В меню")
        choice = read_choice(3)
        if choice is None:
            return
        if choice == 0:
            return
        if choice == 3:
            bets.clear()
            continue
        if choice == 1:
            bet = place_bet()
            if bet is None:
                continue
            last = profile.last_bet.get('roulette', 0)
            default = max(MIN_BET, min(last, profile.balance)) if last else MIN_BET
            amount = read_int(f"💸 Ставка ($ {MIN_BET}-{profile.balance}, Enter = {default}): ",
                              MIN_BET, profile.balance, allow_empty=True,
                              empty_value=default)
            if amount is None:
                continue
            bet['amount'] = amount
            profile.last_bet['roulette'] = amount
            bets.append(bet)
            if amount >= 1000:
                profile.unlock('high_roller')
            continue

        if not bets:
            print(c("❌ Сначала сделайте ставку!", 'RED'))
            press_enter()
            continue
        total_bet = sum(b['amount'] for b in bets)
        profile.balance -= total_bet
        num = random.randrange(37)
        recent.append(num)
        wheel_spin(num)
        print()
        color_name = {'GREEN': '🟢 ЗЕЛЁНОЕ', 'RED': '🔴 КРАСНОЕ', 'WHITE': '⚫ ЧЁРНОЕ'}[color_of(num)]
        print(c(f"🎯 Выпало: {c(f'{num:>2}', color_of(num))} {color_name}", 'YELLOW'))
        returned = 0
        print(c("Результаты ставок:", 'YELLOW'))
        for bet in bets:
            won = bet_wins(bet, num)
            if won:
                payout = bet['amount'] * (bet['mult'] + 1)
            elif la_partage(bet, num):
                payout = bet['amount'] / 2
            else:
                payout = 0
            returned += payout
            mult = f"{bet['mult']:.2f}" if bet['mult'] % 1 else f"{bet['mult']:.0f}"
            if won:
                print(c(f"  ✓ {bet_label(bet)}: +{money(round(payout - bet['amount']))} ({mult}:1)", 'GREEN'))
                if bet['kind'] == 'num':
                    profile.unlock('wheel_strike')
            elif la_partage(bet, num):
                print(c(f"  ↩ {bet_label(bet)}: возврат половины (+{money(int(bet['amount'] / 2))}) (La Partage)", 'YELLOW'))
            else:
                print(c(f"  ✗ {bet_label(bet)}: -{money(bet['amount'])}", 'RED'))
        profile.balance += round(returned)
        profit = round(returned) - total_bet
        profile.record('roulette', total_bet, round(returned))
        if profit > 0:
            beep()
            print(c(f"🎉 Общий выигрыш: +{money(profit)}", 'GREEN'))
        elif profit < 0:
            print(c(f"💸 Общий проигрыш: {money(profit)}", 'RED'))
        else:
            print(c("🤝 Вничью", 'YELLOW'))
        print(c(f"💰 Баланс: {money(profile.balance)}", 'BLUE'))
        bets.clear()
        again = read_input(c("\nEnter — новая ставка, M — в меню: ", 'GREEN'))
        if again is None or again.strip().lower() == 'm':
            return
