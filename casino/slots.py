"""🎰 Однорукий бандит — слоты 3x3 с 1/3/5 линиями выплат."""

import random
import sys
import time

from .core import (COLORS, MIN_BET, a_sleep, beep, c, clear_screen, flush,
                   hide_cursor, money, press_enter, read_input, read_int,
                   show_cursor, title)

REELS = ['💎', '🔔', '💰', '⭐', '🍇', '🍉', '🍒']

WIN_MULT = {
    '🍒🍒🍒': 5,
    '🍉🍉🍉': 6,
    '🍇🍇🍇': 7,
    '🔔🔔🔔': 10,
    '💰💰💰': 12,
    '⭐⭐⭐': 15,
    '💎💎💎': 20,
}

LINES = {
    1: [[(1, 0), (1, 1), (1, 2)]],
    3: [[(0, 0), (0, 1), (0, 2)],
        [(1, 0), (1, 1), (1, 2)],
        [(2, 0), (2, 1), (2, 2)]],
    5: [[(0, 0), (0, 1), (0, 2)],
        [(1, 0), (1, 1), (1, 2)],
        [(2, 0), (2, 1), (2, 2)],
        [(0, 0), (1, 1), (2, 2)],
        [(2, 0), (1, 1), (0, 2)]],
}

LINE_NAMES = {
    1: ['центр'],
    3: ['верх', 'центр', 'низ'],
    5: ['верх', 'центр', 'низ', 'диагональ ↘', 'диагональ ↙'],
}


def line_payout(symbols):
    """Множитель и выигравшие позиции одной линии из 3 символов."""
    mult = WIN_MULT.get(''.join(symbols))
    if mult:
        return mult, {0, 1, 2}
    if symbols[0] == symbols[1]:
        return 2, {0, 1}
    if symbols[1] == symbols[2]:
        return 2, {1, 2}
    if symbols[0] == symbols[2]:
        return 2, {0, 2}
    return 0, set()


def evaluate(grid, lines):
    results = []
    for line in lines:
        symbols = [grid[r][col] for r, col in line]
        mult, cells = line_payout(symbols)
        results.append((mult, cells, symbols))
    return results


def build_grid(positions):
    n = len(REELS)
    return [[REELS[(positions[col] + row) % n] for col in range(3)] for row in range(3)]


def field_lines(grid, stopped, win_cells):
    B, R = COLORS['GRAY'], COLORS['RESET']
    lines = [f"{B}╔════╦════╦════╗{R}"]
    sep = f"{B}╠════╬════╬════╣{R}"
    for row in range(3):
        line = ''
        for col in range(3):
            symbol = grid[row][col]
            if (row, col) in win_cells:
                cell = f"{COLORS['HL']} {symbol} {R}"
            elif row == 1:
                cell = f" {c(symbol, 'GREEN' if stopped[col] else 'YELLOW')} "
            else:
                cell = f" {B}{symbol}{R} "
            line += f"{B}║{R}{cell}"
        lines.append(line + f"{B}║{R}")
        if row < 2:
            lines.append(sep)
    lines.append(f"{B}╚════╩════╩════╝{R}")
    return lines


def compose(grid, stopped, win_cells, status):
    lines = field_lines(grid, stopped, win_cells)
    if status:
        lines.append('')
        lines.append(status)
    return lines


def draw_frame(lines, home):
    out = '\033[H' if home else ''
    out += '\n'.join(f"{line}\033[K" for line in lines)
    out += '\033[J'
    sys.stdout.write(out)
    flush()


def spin_animation():
    n = len(REELS)
    positions = [random.randrange(n) for _ in range(3)]
    stopped = [False, False, False]
    final = [random.choice(REELS) for _ in range(3)]
    targets = [(REELS.index(final[col]) - 1) % n for col in range(3)]
    stop_times = [1.0, 1.9, 2.8]
    total = stop_times[-1]
    start = time.time()
    clear_screen()
    hide_cursor()
    try:
        while not all(stopped):
            elapsed = time.time() - start
            for col in range(3):
                if not stopped[col]:
                    if elapsed >= stop_times[col]:
                        positions[col] = targets[col]
                        stopped[col] = True
                    else:
                        positions[col] = (positions[col] + 1) % n
            grid = build_grid(positions)
            draw_frame(compose(grid, stopped, set(), c('Барабаны вращаются...', 'BLUE')), home=True)
            interval = 0.03 + 0.13 * min(elapsed / total, 1.0)
            a_sleep(interval)
    finally:
        show_cursor()
        flush()
    return positions


def play_slots(profile):
    clear_screen()
    while True:
        clear_screen()
        title('🎰  О Д И Н Р У К И Й   Б А Н Д И Т  🎰', 'PURPLE')
        print(c(f"💰 Баланс: {money(profile.balance)}", 'GREEN'))
        print(c(profile.stats_line('slots', '📊 Слоты'), 'GRAY'))
        print()
        if profile.balance < MIN_BET:
            print(c("💥 Деньги закончились! Пополните баланс в меню.", 'RED'))
            press_enter()
            return
        while True:
            lines_n = read_int("🎯 Линий (1 / 3 / 5, Enter = 3): ", 1, 5,
                               allow_empty=True, empty_value=3)
            if lines_n is None:
                return
            if lines_n in (1, 3, 5):
                break
            print(c("❌ Поддерживается 1, 3 или 5 линий", 'RED'))
        max_bet = profile.balance // lines_n
        if max_bet < MIN_BET:
            print(c(f"❌ При {lines_n} линиях ставка не помещается. Уменьшите линии.", 'RED'))
            press_enter()
            continue
        last = profile.last_bet.get('slots', 0)
        default = max(MIN_BET, min(last, max_bet)) if last else MIN_BET
        bet_line = read_int(f"💸 Ставка на линию ($ {MIN_BET}-{max_bet}, Enter = {default}): ",
                            MIN_BET, max_bet, allow_empty=True, empty_value=default)
        if bet_line is None:
            return
        profile.last_bet['slots'] = bet_line
        total_bet = lines_n * bet_line
        profile.balance -= total_bet

        positions = spin_animation()
        grid = build_grid(positions)
        results = evaluate(grid, LINES[lines_n])
        win_cells = set()
        win = 0
        for mult, cells, _ in results:
            win_cells |= cells
            win += mult * bet_line
        profile.balance += win
        profile.record('slots', total_bet, win)
        if win >= 20 * bet_line:
            profile.unlock('slots_jackpot')
        if total_bet >= 1000:
            profile.unlock('high_roller')

        draw_frame(compose(grid, [True, True, True], win_cells, ''), home=True)
        print()
        print(c(f"💸 Ставка: {lines_n} × {money(bet_line)} = {money(total_bet)}", 'YELLOW'))
        if win > 0:
            beep(3 if win >= 20 * bet_line else 1)
            print(c(f"🎉 ВЫИГРЫШ {money(win)}! Чистая прибыль {money(win - total_bet)}", 'GREEN'))
            print(c(f"💰 Баланс: {money(profile.balance)}", 'BLUE'))
            for i, (mult, _, symbols) in enumerate(results):
                if mult:
                    print(c(f"   Линия {i + 1} ({LINE_NAMES[lines_n][i]}): "
                            f"{' '.join(symbols)} ×{mult} → +{money(mult * bet_line)}", 'GRAY'))
        else:
            print(c(f"😢 Проигрыш {money(total_bet)}. Баланс: {money(profile.balance)}", 'RED'))
        again = read_input(c("\nEnter — крутить ещё, M — в меню: ", 'GREEN'))
        if again is None or again.strip().lower() == 'm':
            return
        if profile.balance < MIN_BET:
            print(c("💥 Деньги закончились! Пополните баланс в меню.", 'RED'))
            press_enter()
            return
