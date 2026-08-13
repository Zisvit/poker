"""♠ Техасский холдем: игрок против ИИ-соперников, кэш-игра и турнир."""

import random
import sys
from itertools import combinations

from .core import (INPUT_TIMEOUT, a_sleep, beep, c, clear_screen, flush,
                   money, phase, press_enter, read_input, read_input_timeout,
                   title)

SUITS = ['♠', '♥', '♦', '♣']
RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', 'T', 'J', 'Q', 'K', 'A']
VALUE = {r: i for i, r in enumerate(RANKS, start=2)}
LABELS_4 = ['BTN', 'SB', 'BB', 'UTG']
LABELS_6 = ['BTN', 'SB', 'BB', 'UTG', 'MP', 'CO']
SB, BB = 10, 20
BOT_NAMES = ['Алиса', 'Борис', 'Виктор', 'Глеб', 'Дина']
BOT_STYLES = {'Алиса': 'aggressive', 'Борис': 'tight', 'Виктор': 'loose',
              'Глеб': 'aggressive', 'Дина': 'passive'}
STYLE_ICONS = {'aggressive': '🔥', 'tight': '🧊', 'loose': '🐟', 'passive': '🌀'}
STYLE_HINTS = {'aggressive': 'агрессивный', 'tight': 'тайтовый',
               'loose': 'лузовый', 'passive': 'пассивный'}
AUTO_FOLD_SECONDS = 25
TOURNEY_FEE = 500
TOURNEY_PRIZES = {1: 1500, 2: 1000, 3: 500}
MC_ITERATIONS = 80

DECK = [(r, s) for s in SUITS for r in RANKS]

RU_CAT = {8: 'Стрит-флеш', 7: 'Каре', 6: 'Фулл-хаус', 5: 'Флеш',
          4: 'Стрит', 3: 'Тройка', 2: 'Две пары', 1: 'Пара', 0: 'Старшая'}


def card_txt(card):
    rank, suit = card
    rank = '10' if rank == 'T' else rank
    color = 'RED' if suit in '♥♦' else 'WHITE'
    return c(f'{rank}{suit}', color)


# ─────────── Оценка комбинаций ───────────

def rank_5(cards):
    """Ранг руки из 5 карт: (категория, тайбрейк...) — сравним лексикографически."""
    values = sorted((VALUE[r] for r, _ in cards), reverse=True)
    suits = [s for _, s in cards]
    flush = len(set(suits)) == 1
    if values == [14, 5, 4, 3, 2]:
        values = [5, 4, 3, 2, 1]
    unique = set(values)
    straight = len(unique) == 5 and max(values) - min(values) == 4
    groups = {}
    for v in values:
        groups[v] = groups.get(v, 0) + 1
    ordered = sorted(((cnt, v) for v, cnt in groups.items()), reverse=True)
    c1, v1 = ordered[0]
    c2, v2 = ordered[1] if len(ordered) > 1 else (0, 0)
    if flush and straight:
        return (8, max(values))
    if c1 == 4:
        return (7, v1, v2)
    if c1 == 3 and c2 == 2:
        return (6, v1, v2)
    if flush:
        return (5,) + tuple(values)
    if straight:
        return (4, max(values))
    if c1 == 3:
        return (3, v1) + tuple(sorted((v for v in values if v != v1), reverse=True))
    if c1 == 2 and c2 == 2:
        p1, p2 = sorted((v1, v2), reverse=True)
        kicker = next(v for v in values if v != v1 and v != v2)
        return (2, p1, p2, kicker)
    if c1 == 2:
        return (1, v1) + tuple(sorted((v for v in values if v != v1), reverse=True))
    return (0,) + tuple(values)


def best_5(cards):
    """Лучшая комбинация из 5 карт среди 5-7 заданных."""
    return max(rank_5(comb) for comb in combinations(cards, 5))


# ─────────── ИИ ───────────

def preflop_score(cards):
    a, b = VALUE[cards[0][0]], VALUE[cards[1][0]]
    if a == b:
        return 5 + a / 4
    hi, lo = max(a, b), min(a, b)
    score = (hi + lo) / 2 - 6 + 0.3 * (hi - 10) + 0.4 * (lo - 6)
    if cards[0][1] == cards[1][1]:
        score += 0.6
    if hi - lo <= 2:
        score += 0.5
    return score


def estimate_equity(cards, board, opponents, iterations=MC_ITERATIONS):
    """Монте-Карло оценка шансов руки против `opponents` соперников."""
    known = set(cards) | set(board)
    remaining = [card for card in DECK if card not in known]
    board_needed = max(0, 5 - len(board))
    total_needed = board_needed + 2 * opponents
    if total_needed > len(remaining):
        return 1.0
    wins = ties = 0
    for _ in range(iterations):
        draw = random.sample(remaining, total_needed)
        board_r = board + draw[:board_needed]
        hero = best_5(cards + board_r)
        best_opp = None
        for i in range(opponents):
            opp = best_5(draw[board_needed + 2 * i:board_needed + 2 * i + 2] + board_r)
            if best_opp is None or opp > best_opp:
                best_opp = opp
        if hero > best_opp:
            wins += 1
        elif hero == best_opp:
            ties += 1
    return (wins + ties / 2) / iterations


def bot_action(seat, state, board):
    """Действие бота. Стиль задаётся `Player.style` (агрессивный/тайтовый/...)."""
    p = state['players'][seat]
    style = STYLES[p.style]
    to_call = state['cur'] - p.street_bet
    pot_now = state['pot'] + sum(q.street_bet for q in state['players'])
    randomness = random.random()
    opponents = sum(1 for q in state['players']
                    if not q.folded and not q.allin and q is not p)
    equity = estimate_equity(p.cards, board, opponents)
    min_raise = max(state.get('min_raise', BB), state.get('last_raise', BB))

    def raise_amount(kind):
        if kind == 'pot':
            return state['cur'] + max(min_raise, pot_now)
        return state['cur'] + max(min_raise, pot_now // (4 if kind == 4 else 3))

    if to_call == 0:
        if equity >= style['raise_edge'] and randomness < style['raise_gate'] \
                and state['raises'] < 4:
            return ('raise', raise_amount(4))
        if style['bluff'] and randomness < 0.12 and state['raises'] < 4:
            return ('raise', raise_amount(4))
        return ('check', 0)
    if to_call <= BB // 2 and randomness < style['cheap_call']:
        return ('call', 0)
    ratio = to_call / (pot_now + to_call)
    edge = equity - ratio
    if edge > style['edge_raise'] and not p.folded \
            and randomness < style['raise_gate'] and state['raises'] < 4:
        return ('raise', raise_amount(3))
    if edge > style['edge_call']:
        return ('call', 0)
    return ('fold', 0) if randomness < style['fold_r'] else ('call', 0)


STYLES = {
    'tight':      dict(raise_edge=0.22, raise_gate=0.30, edge_raise=0.20,
                       edge_call=-0.02, fold_r=0.85, bluff=False, cheap_call=0.8),
    'aggressive': dict(raise_edge=0.08, raise_gate=0.55, edge_raise=0.06,
                       edge_call=-0.08, fold_r=0.30, bluff=True, cheap_call=0.95),
    'loose':      dict(raise_edge=0.15, raise_gate=0.40, edge_raise=0.12,
                       edge_call=-0.18, fold_r=0.20, bluff=True, cheap_call=0.99),
    'passive':    dict(raise_edge=0.35, raise_gate=0.20, edge_raise=0.30,
                       edge_call=-0.03, fold_r=0.70, bluff=False, cheap_call=0.9),
}


# ─────────── Стол ───────────

class Player:
    def __init__(self, name, chips, is_human=False, style='tight'):
        self.name = name
        self.chips = chips
        self.is_human = is_human
        self.style = style
        self.cards = []
        self.street_bet = 0
        self.stake = 0
        self.folded = False
        self.allin = False
        self.out = False


def table_rows(state, message=''):
    players = state['players']
    btn = state['btn']
    rows = []
    n = len(players)
    labels = LABELS_6 if n == 6 else LABELS_4
    if n == 4:
        pieces = []
        for seat, p in enumerate(players):
            if seat == 0:
                continue
            label = labels[(seat - btn) % n]
            icon = STYLE_ICONS.get(p.style, '')
            pieces.append(f"{icon}{p.name} {c(f'({label})', 'YELLOW')} {money(p.chips)}")
        rows.append('   ' + '       '.join(pieces))
    else:
        for seat, p in enumerate(players):
            if seat == 0:
                continue
            label = labels[(seat - btn) % n]
            icon = STYLE_ICONS.get(p.style, '')
            rows.append(c(f'   {icon}{p.name} {c(f"({label})", "YELLOW")} {money(p.chips)}', 'GRAY'))
    label = labels[(0 - btn) % n]
    rows.append(c(f'   ВЫ ({label})  —  стек {money(players[0].chips)}', 'GREEN'))
    board = state['board']
    if board:
        rows.append('   Доска:  ' + '  '.join(f'[{card_txt(c)}]' for c in board))
    else:
        rows.append('   Доска:  [ ] [ ] [ ] [ ] [ ]')
    rows.append(c(f"   Банк: {money(state['pot'] + sum(p.street_bet for p in players))}", 'YELLOW'))
    rows.append('   Ваши карты:  ' + '  '.join(f'[{card_txt(c)}]' for c in players[0].cards))
    if message:
        rows.append('')
        rows.append(c(message, 'BLUE'))
    return rows


def _draw(rows, top_lines=None):
    sys.stdout.write('\033[H')
    if top_lines:
        for line in top_lines:
            sys.stdout.write(line + '\033[K\n')
    for row in rows:
        sys.stdout.write(row + '\033[K\n')
    sys.stdout.write('\033[J')
    flush()


def human_action(state, to_call):
    players = state['players']
    pot = state['pot'] + sum(q.street_bet for q in players)
    opponents = sum(1 for q in players if not q.folded and not q.allin
                    and q is not players[0])
    hint = estimate_equity(players[0].cards, state['board'], opponents,
                           iterations=200)
    prompt_bits = ['F — фолд']
    if to_call == 0:
        prompt_bits.append('C — чек')
    else:
        prompt_bits.append(f'C — колл {money(to_call)}')
    if state['raises'] < 4:
        min_target = state['cur'] + max(state.get('min_raise', BB), state.get('last_raise', BB))
        prompt_bits.append(f'R — рейз (до {money(min_target)})')
    prompt_bits.append('A — всё')
    prompt_bits.append('E — шансы')
    prompt_bits.append('П — правила')
    hint_color = 'GREEN' if hint >= 0.5 else ('YELLOW' if hint >= 0.35 else 'RED')
    message = (f"Банк {money(pot)} • для уравнивания {money(to_call)}"
               f" • {c(f'шансы {hint:.0%}', hint_color)}")
    _draw(table_rows(state, message=message), top_lines=state['top_lines'])
    rules_text = ('Ранги: RF > Каре > Фулл > Флеш > Стрит > Тройка > Две пары > '
                  'Пара > Старшая. Блайнды {sb}/{bb}. R — рейз (мин. до cur+блайнда), '
                  'A — ол-ин, E — расчёт шансов, F — фолд. Лимит 4 рейза за круг. '
                  'Автофолд после 25 с молчания.')
    while True:
        raw = read_input_timeout(c('  ' + ' · '.join(prompt_bits) + '  › ', 'YELLOW'),
                                 AUTO_FOLD_SECONDS)
        if raw == INPUT_TIMEOUT:
            print(c(f'⌛ {AUTO_FOLD_SECONDS} с прошли — автоматический фолд.', 'RED'))
            return ('fold', 0)
        if raw is None:
            raise _Quit()
        low = raw.strip().lower()
        if not low:
            continue
        token = low.split()
        kind = token[0][0]
        if kind == 'f':
            return ('fold', 0)
        if kind in ('c', 'к', 'ч'):
            return ('call', 0)
        if kind == 'a':
            return ('allin', 0)
        if kind == 'e':
            detailed = estimate_equity(players[0].cards, state['board'],
                                       opponents, iterations=800)
            print(c(f'🎯 Ваши шансы против {opponents} соперников: '
                    f'{detailed:.0%} (точный расчёт Монте-Карло)', 'BLUE'))
            continue
        if kind == 'п':
            print(c('📖 ' + rules_text.format(sb=state.get('blind_sb', 10),
                                             bb=state.get('min_raise', 20)), 'GRAY'))
            continue
        if kind == 'r':
            if state['raises'] >= 4:
                print(c('❌ Лимит рейзов в этом круге исчерпан.', 'RED'))
                continue
            if len(token) > 1 and token[1].isdigit():
                return ('raise', int(token[1]))
            min_target = state['cur'] + max(state.get('min_raise', BB), state.get('last_raise', BB))
            return ('raise', min_target)
        print(c('❌ F — фолд, C — чек/колл, R — рейз, A — всё.', 'RED'))


class _Quit(Exception):
    pass


def betting_round(state, order):
    """Круг ставок. Возвращает игрока, если все остальные сбросили карты."""
    changed = True
    while changed:
        changed = False
        for seat in order:
            p = state['players'][seat]
            if p.folded or p.allin:
                continue
            live = [q for q in state['players'] if not q.folded and not q.allin]
            if len(live) == 1:
                return live[0]
            to_call = state['cur'] - p.street_bet
            if p.is_human:
                action = human_action(state, to_call)
            else:
                action = bot_action(seat, state, state['board'])
            kind, amount = action
            if kind == 'fold':
                p.folded = True
                a_sleep(0.5)
            elif kind == 'check':
                a_sleep(0.25)
            elif kind == 'call':
                amt = min(to_call, p.chips)
                p.chips -= amt
                p.street_bet += amt
                p.stake += amt
                if p.is_human:
                    state['human_staked'] += amt
                if p.chips == 0:
                    p.allin = True
                a_sleep(0.4)
            elif kind == 'raise':
                low = state['cur'] + max(state.get('min_raise', BB), state.get('last_raise', BB))
                target = max(amount, low)
                if target > p.chips + p.street_bet:
                    target = p.chips + p.street_bet
                amt = target - p.street_bet
                p.chips -= amt
                p.street_bet = target
                p.stake += amt
                if p.is_human:
                    state['human_staked'] += amt
                if p.chips == 0:
                    p.allin = True
                state['last_raise'] = target - state['cur']
                state['cur'] = target
                state['raises'] += 1
                changed = True
                a_sleep(0.5)
            elif kind == 'allin':
                target = p.street_bet + p.chips
                amt = p.chips
                p.chips = 0
                p.street_bet = target
                p.stake += amt
                p.allin = True
                if p.is_human:
                    state['human_staked'] += amt
                if target > state['cur']:
                    state['last_raise'] = target - state['cur']
                    state['cur'] = target
                    state['raises'] += 1
                    changed = True
                a_sleep(0.5)
            _draw(table_rows(state), top_lines=state['top_lines'])
    return None


def _collect(state):
    for p in state['players']:
        state['pot'] += p.street_bet
        p.street_bet = 0


def _showdown(state):
    phase('ВСКРЫТИЕ')
    players = state['players']
    board = state['board']
    rows = []
    for p in players:
        if p.folded:
            rows.append(c(f'  ✗ {p.name}: сбросил карты', 'GRAY'))
            continue
        rank = best_5(p.cards + board)
        name = RU_CAT[rank[0]]
        hand_text = '  '.join(f'[{card_txt(c)}]' for c in p.cards)
        rows.append(f'  {c(p.name + ": " + hand_text, "YELLOW")}')
        rows.append(c(f'    {name}', 'GREEN' if p.is_human else 'GRAY'))
    _draw(table_rows(state) + [''] + rows, top_lines=state['top_lines'])
    a_sleep(1.4)


def _split_pots(players, board):
    """Разбивает общий банк по уровням вложений (сайд-поты при ол-инах).

    Возвращает [(сумма_банка, [победители])] — от основного к побочным.
    """
    stakes = {p: p.stake for p in players}
    levels = sorted({v for v in stakes.values() if v > 0})
    parts = []
    prev = 0
    for lvl in levels:
        amount = (lvl - prev) * sum(1 for p in players if stakes[p] >= lvl)
        prev = lvl
        contenders = [p for p in players if not p.folded and stakes[p] >= lvl]
        if not contenders or amount == 0:
            continue
        if len(contenders) == 1:
            parts.append((amount, [contenders[0]]))
            continue
        best = None
        winners = []
        for p in contenders:
            rank = best_5(p.cards + board)
            if best is None or rank > best:
                best, winners = rank, [p]
            elif rank == best:
                winners.append(p)
        parts.append((amount, winners))
    return parts


def _resolve_hand(state):
    """Распределяет банки (включая сайд-поты). Возвращает долю игрока."""
    players = state['players']
    pot = state['pot'] + sum(p.street_bet for p in players)
    parts = _split_pots(players, state['board'])
    human_share = 0
    rows = []
    if len(parts) == 1:
        amount, winners = parts[0]
        share = amount // len(winners)
        remainder = amount - share * len(winners)
        winners[0].chips += remainder
        for p in winners:
            p.chips += share
            if p.is_human:
                human_share = share
        names = ', '.join(w.name for w in winners)
        if human_share:
            message = c(f'🎉 Вы забрали {money(share)}!', 'GREEN')
        else:
            message = c(f'Банк {money(share)} забирает {names}.', 'RED')
        _draw(table_rows(state, message=message), top_lines=state['top_lines'])
    elif parts:
        for i, (amount, winners) in enumerate(parts):
            share = amount // len(winners)
            remainder = amount - share * len(winners)
            winners[0].chips += remainder
            tag = 'основной банк' if i == 0 else f'побочный банк {i}'
            for p in winners:
                p.chips += share
                if p.is_human:
                    human_share += share
            names = ', '.join(w.name for w in winners)
            if any(w.is_human for w in winners):
                rows.append(c(f'🎉 {tag} {money(amount)} — вы забираете {money(share)}', 'GREEN'))
            else:
                rows.append(c(f'💸 {tag} {money(amount)} — забирает {names}', 'RED'))
        rows.append(c(f'💰 Всего в банках: {money(pot)}', 'GRAY'))
        _draw(table_rows(state) + [''] + rows, top_lines=state['top_lines'])
    a_sleep(1.0)
    return human_share


def _choose_game_mode(profile):
    """Стартовое меню холдема: кэш-игра или турнир."""
    clear_screen()
    title('♠  Т Е Х А С С К И Й   Х О Л Д Е М', 'PURPLE')
    print(c(f"💰 Баланс: {money(profile.balance)}", 'GREEN'))
    print(c(profile.stats_line('holdem', '📊 Холдем'), 'GRAY'))
    print()
    print(c(' 1) 🎲 Кэш-игра (против 3 ботов, блайнды 10/20)', 'GRAY'))
    print(c(f" 2) 🏆 Турнир (6 игроков, взнос {money(TOURNEY_FEE)}, "
            f"растущие блайнды, призы 1500/1000/500)", 'GRAY'))
    print(c(' 0) Назад', 'GRAY'))
    while True:
        raw = read_input(c('\n👉 Выбор: ', 'YELLOW'))
        if raw is None:
            return None
        low = raw.strip().lower()
        if low in ('0', 'м', 'в'):
            return None
        if low == '1':
            return False
        if low == '2':
            if profile.balance < TOURNEY_FEE:
                print(c(f'❌ Для турнира нужно {money(TOURNEY_FEE)}, а у вас '
                       f'{money(profile.balance)}. Пополните в кассе.', 'RED'))
                press_enter()
                return None
            return True
        print(c('❌ 1 — кэш, 2 — турнир, 0 — назад.', 'RED'))


def play_holdem(profile, tournament=None):
    clear_screen()
    if tournament is None:
        tournament = _choose_game_mode(profile)
        if tournament is None:
            return

    def get_order(btn, n, pre):
        return [(btn + k) % n for k in range(3, n + 3)] if pre \
            else [(btn + k) % n for k in range(1, n + 1)]

    if tournament:
        n = 6
        names = BOT_NAMES[:5]
        players = [Player('Вы', 1000, is_human=True)] + \
                  [Player(name, 1000, style=BOT_STYLES[name]) for name in names]
        labels = LABELS_6
        blind_sb, blind_bb = SB, BB
        profile.balance -= TOURNEY_FEE
    else:
        n = 4
        names = BOT_NAMES[:3]
        players = [Player('Вы', profile.balance, is_human=True)] + \
                  [Player(name, max(profile.balance * 2, 1000),
                          style=BOT_STYLES[name]) for name in names]
        labels = LABELS_4
        blind_sb, blind_bb = SB, BB

    hand_no = 0
    btn = random.randrange(n)
    state = {'players': players, 'pot': 0, 'cur': 0, 'raises': 0,
             'last_raise': blind_bb, 'board': [], 'human_staked': 0,
             'btn': btn, 'tournament': tournament, 'places': []}
    try:
        while True:
            clear_screen()
            title('♠  Т Е Х А С С К И Й   Х О Л Д Е М', 'PURPLE')
            print(c(f"💰 Баланс: {money(profile.balance)}", 'GREEN'))
            print(c(profile.stats_line('holdem', '📊 Холдем'), 'GRAY'))
            if tournament:
                if hand_no and hand_no % 6 == 0:
                    blind_sb, blind_bb = blind_sb * 2, blind_bb * 2
                    print(c(f'📈 Блайнды выросли: {blind_sb}/{blind_bb}!', 'YELLOW'))
                print(c(f'🏆 Турнир — рука {hand_no + 1} · блайнды {blind_sb}/{blind_bb}'
                       f' · растут каждые 6 рук', 'GRAY'))
                for p in players[1:]:
                    if not p.out and p.chips < blind_bb:
                        p.out = True
                        p.folded = True
                        state['places'].append(p)
                        print(c(f'💀 {p.name} выбывает из турнира.', 'RED'))
                alive_bots = sum(1 for p in players[1:] if not p.out)
                if alive_bots == 0:
                    place = 1
                    break
                if players[0].chips < blind_bb:
                    place = alive_bots + 1
                    break
            else:
                print(c(f'Правила: блайнды {blind_sb}/{blind_bb}, лимит 4 рейза на круг. '
                        f'F/C/R/A, E — шансы.', 'GRAY'))
                for p in players[1:]:
                    if p.chips < blind_bb:
                        p.chips = 1000
                if players[0].chips < blind_bb:
                    print(c('💥 Ваш стек меньше большого блайнда! Пополните в меню.', 'RED'))
                    press_enter()
                    return

            state['pot'] = 0
            state['raises'] = 0
            state['last_raise'] = blind_bb
            state['min_raise'] = blind_bb
            state['blind_sb'] = blind_sb
            state['blind_bb'] = blind_bb
            state['board'] = []
            state['human_staked'] = 0
            state['btn'] = btn
            deck = list(DECK)
            random.shuffle(deck)
            for p in players:
                p.cards = [deck.pop(), deck.pop()]
                p.street_bet = 0
                p.stake = 0
                p.folded = p.out or p.folded
                p.allin = False

            sb_seat = (btn + 1) % n
            bb_seat = (btn + 2) % n
            state['cur'] = blind_bb
            for seat, blind in ((sb_seat, blind_sb), (bb_seat, blind_bb)):
                players[seat].chips -= blind
                players[seat].street_bet = blind
                players[seat].stake += blind
                if players[seat].is_human:
                    state['human_staked'] += blind

            state['top_lines'] = [c('♠  Т Е Х А С С К И Й   Х О Л Д Е М', 'PURPLE'),
                                  '', c(f"Банк: {money(state['pot'])}", 'YELLOW')]

            phase('ПРЕФЛОП')
            _draw(table_rows(state, message='Сдаём карты...'), top_lines=state['top_lines'])
            a_sleep(0.9)
            winner = betting_round(state, get_order(btn, n, pre=True))

            if winner is None:
                for street, count in (('ФЛОП', 3), ('ТЁРН', 1), ('РИВЕР', 1)):
                    _collect(state)
                    state['cur'] = 0
                    state['raises'] = 0
                    state['last_raise'] = blind_bb
                    state['min_raise'] = blind_bb
                    phase(street)
                    for _ in range(count):
                        state['board'].append(deck.pop())
                        _draw(table_rows(state, message=f'Открываем {street.lower()}...'),
                              top_lines=state['top_lines'])
                        a_sleep(0.6)
                    winner = betting_round(state, get_order(btn, n, pre=False))
                    if winner is not None:
                        break
                else:
                    _showdown(state)

            human_share = _resolve_hand(state)
            if len(players[0].cards) == 2 and not players[0].folded:
                rank = best_5(players[0].cards + state['board'])
                if rank == (8, 14):
                    profile.unlock('holdem_royal')
            if human_share:
                beep()
            if tournament:
                profile.record('holdem', state['human_staked'], human_share)
            else:
                profile.balance = players[0].chips
                profile.record('holdem', state['human_staked'], human_share)
            btn = (btn + 1) % n
            hand_no += 1
            again = read_input(c('\nEnter — следующая рука, M — в меню: ', 'GREEN'))
            if again is None or again.strip().lower() == 'm':
                if tournament:
                    alive_bots = sum(1 for p in players[1:] if not p.out)
                    place = alive_bots + 1
                else:
                    place = None
                break
    except _Quit:
        if tournament:
            alive_bots = sum(1 for p in players[1:] if not p.out)
            place = alive_bots + 1
        else:
            place = None
        if not tournament:
            profile.balance = players[0].chips
        profile.save()
        if tournament:
            priz = TOURNEY_PRIZES.get(place, 0)
            profile.balance += priz
            if priz:
                profile.record('tournament', TOURNEY_FEE, priz)
                if place == 1:
                    profile.unlock('tourney_win')
            else:
                profile.record('tournament', TOURNEY_FEE, 0)
            _tournament_finish(place)
        return

    if tournament:
        priz = TOURNEY_PRIZES.get(place, 0)
        profile.balance += priz
        if priz:
            profile.record('tournament', TOURNEY_FEE, priz)
            if place == 1:
                profile.unlock('tourney_win')
        else:
            profile.record('tournament', TOURNEY_FEE, 0)
        _tournament_finish(place)
    else:
        profile.save()


def _tournament_finish(place):
    print()
    title('🏆  И Т О Г   Т У Р Н И Р А', 'PURPLE')
    print(c(f'   Ваше место: {place} из 6', 'YELLOW'))
    priz = TOURNEY_PRIZES.get(place, 0)
    if priz:
        print(c(f'   Приз: {money(priz)}', 'GREEN'))
    else:
        print(c('   Без приза. Удачи в следующий раз!', 'GRAY'))
    print()
    press_enter('В меню казино...')