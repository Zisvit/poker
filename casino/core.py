"""Общие компоненты казино: профиль игрока, цвета, ввод, утилиты."""

import json
import os
import re
import select
import sys
import tempfile
import time

SAVE_PATH = os.path.expanduser("~/.casino_save.json")
OLD_SAVE_PATH = os.path.expanduser("~/.slot_machine_save.json")
START_BALANCE = 1000
MIN_BET = 10

SPEED = 1          # уровень скорости анимаций (1 — норма, 2 — быстро, 3 — турбо)
ACCENT = 'PURPLE'  # акцентный цвет интерфейса

ACHIEVEMENTS = {
    'first_win': ('🏅 Первая победа', 'Выигрыш в любой игре'),
    'rich': ('💰 Богач', 'Баланс 5000+'),
    'high_roller': ('🎲 Хайроллер', 'Ставка от 1000'),
    'slots_jackpot': ('💎 Джекпот', 'Тройка 💎 на линии в слотах'),
    'bj_natural': ('🃏 Натуральный', 'Победа с блэкджеком 3:2'),
    'wheel_strike': ('🎡 Точное число', 'Выигрыш ставкой на число в рулетке'),
    'holdem_royal': ('👑 Роял-флеш', 'Роял-флеш за столом холдема'),
    'tourney_win': ('🏆 Чемпион', 'Победа в турнире по холдему'),
}

ANSI_RE = re.compile(r'\x1b\[[0-9;]*m')

COLORS = {
    'RED': '\033[91m',
    'GREEN': '\033[92m',
    'YELLOW': '\033[93m',
    'BLUE': '\033[96m',
    'PURPLE': '\033[95m',
    'WHITE': '\033[97m',
    'GRAY': '\033[90m',
    'BOLD': '\033[1m',
    'DIM': '\033[2m',
    'HL': '\033[42m\033[30m',
    'REV': '\033[7m',
    'RESET': '\033[0m',
}


def c(text, color='BOLD'):
    return f"{COLORS[color]}{text}{COLORS['RESET']}"


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def hide_cursor():
    sys.stdout.write("\033[?25l")


def show_cursor():
    sys.stdout.write("\033[?25h")


def flush():
    sys.stdout.flush()


def beep(times=1):
    """Терминальный сигнал (если терминал поддерживает)."""
    try:
        for _ in range(times):
            sys.stdout.write('\a')
        flush()
    except OSError:
        pass


def a_sleep(seconds):
    """Сон с учётом выбранной скорости анимаций."""
    time.sleep(seconds / (2 ** (SPEED - 1)))


def input_ready(seconds):
    """Готов ли stdin к чтению в течение `seconds` (для автофолда)."""
    try:
        r, _, _ = select.select([sys.stdin], [], [], seconds)
        return bool(r)
    except (OSError, ValueError):
        return True


INPUT_TIMEOUT = '\x00TIMEOUT'


def read_input_timeout(prompt, seconds):
    """Ввод с таймаутом: при истечении времени возвращает INPUT_TIMEOUT."""
    if not input_ready(seconds):
        return INPUT_TIMEOUT
    return read_input(prompt)


def read_input(prompt=""):
    try:
        return input(prompt)
    except (KeyboardInterrupt, EOFError):
        return None


def read_int(prompt, lo=None, hi=None, allow_empty=False, empty_value=None):
    while True:
        raw = read_input(prompt)
        if raw is None:
            return None
        if allow_empty and raw.strip() == "":
            return empty_value
        if raw.strip().isdigit():
            value = int(raw)
            if (lo is None or value >= lo) and (hi is None or value <= hi):
                return value
            print(c(f"❌ Введите число от {lo} до {hi}", 'RED'))
        else:
            print(c("❌ Введите целое число!", 'RED'))


def press_enter(msg="Нажмите Enter, чтобы продолжить..."):
    read_input(c(f"⏎ {msg}", 'GREEN'))


def confirm(msg):
    while True:
        raw = read_input(c(msg, 'YELLOW') + " (д/н): ")
        if raw is None:
            return False
        raw = raw.strip().lower()
        if raw in ('д', 'y', 'да', 'yes', '1'):
            return True
        if raw in ('н', 'n', 'нет', 'no', '0'):
            return False
        print(c("❌ Ответьте д (да) или н (нет)", 'RED'))


def title(text, color=None):
    color = color or ACCENT
    print(c('═' * 62, 'GRAY'))
    print(c(f"  {text}", color))
    print(c('═' * 62, 'GRAY'))


def phase(text):
    total = 62
    pad = (total - 2 - len(text)) // 2
    side = '─' * max(pad, 1)
    print(c(side, 'GRAY') + c(f' {text} ', 'YELLOW') + c(side, 'GRAY'))


def vis_len(text):
    return len(ANSI_RE.sub('', text))


def frame(lines, title=None, color='BOLD', width=None):
    inner = ([title] if title else []) + list(lines)
    w = width or (max((vis_len(line) for line in inner), default=0) + 4)
    B, R = COLORS['GRAY'], COLORS['RESET']
    out = [f"{B}╔{'═' * (w - 2)}╗{R}"]
    for line in inner:
        pad = w - 3 - vis_len(line)
        out.append(f"{B}║{R} {line}{' ' * max(pad, 0)}{B}║{R}")
    out.append(f"{B}╚{'═' * (w - 2)}╝{R}")
    return out


def box(lines, color='PURPLE'):
    width = max(len(line) for line in lines) + 4
    B, R = COLORS['GRAY'], COLORS['RESET']
    out = [f"{B}╔{'═' * (width - 2)}╗{R}"]
    for line in lines:
        out.append(f"{B}║{R} {c(line, color)}{' ' * (width - 3 - len(line))}{B}║{R}")
    out.append(f"{B}╚{'═' * (width - 2)}╝{R}")
    return out


def money(value):
    return f"${value}"


class Profile:
    """Баланс, статистика, настройки, достижения и история. Сохранение — атомарное."""

    def __init__(self):
        self.balance = START_BALANCE
        self.stats = {}
        self.biggest = 0
        self.achievements = []
        self.history = []
        self.sessions = {}
        self.board = []
        self.settings = {'speed': 1, 'accent': 'PURPLE'}
        self._load()

    @staticmethod
    def _read(path):
        try:
            with open(path, encoding='utf-8') as f:
                return json.load(f)
        except (OSError, ValueError):
            return None

    def _load(self):
        data = self._read(SAVE_PATH) or self._read(OLD_SAVE_PATH)
        if not data:
            return
        self.balance = max(0, int(data.get('balance', START_BALANCE)))
        self.stats = data.get('stats') or {}
        self.biggest = int(data.get('biggest', 0))
        self.achievements = list(data.get('achievements') or [])
        self.history = list(data.get('history') or [])[-100:]
        self.sessions = data.get('sessions') or {}
        self.board = list(data.get('board') or [])[:10]
        self.settings = data.get('settings') or self.settings
        if 'spins' in self.stats:
            old = self.stats
            self.stats = {}
            self.stat('slots').update({
                'plays': int(old.get('spins', 0)),
                'wins': int(old.get('wins', 0)),
                'profit': 0,
            })
            self.biggest = int(old.get('biggest', 0))

    def stat(self, game):
        return self.stats.setdefault(game, {'plays': 0, 'wins': 0, 'profit': 0})

    def record(self, game, bet, returned):
        s = self.stat(game)
        profit = returned - bet
        s['plays'] += 1
        s['wins'] += profit > 0
        s['profit'] += profit
        s['best'] = max(s.get('best', 0), profit)
        self.biggest = max(self.biggest, returned)
        self.history.append(self.balance)
        self.history = self.history[-100:]
        day = time.strftime('%Y-%m-%d')
        session = self.sessions.setdefault(day, {'plays': 0, 'wins': 0, 'profit': 0})
        session['plays'] += 1
        session['wins'] += profit > 0
        session['profit'] += profit
        if profit > 0:
            self.board.append({'game': game, 'profit': profit, 'date': day})
            self.board = sorted(self.board, key=lambda x: -x['profit'])[:10]
        if s['wins'] > 0:
            self.unlock('first_win')
        if self.balance >= 5000:
            self.unlock('rich')
        self.save()

    def unlock(self, ach_id):
        if ach_id in ACHIEVEMENTS and ach_id not in self.achievements:
            self.achievements.append(ach_id)
            print(c(f'🏆 Новое достижение: {ACHIEVEMENTS[ach_id][0]} — {ACHIEVEMENTS[ach_id][1]}', 'GREEN'))
            self.save()

    def save(self):
        payload = {'balance': self.balance, 'stats': self.stats, 'biggest': self.biggest,
                   'achievements': self.achievements, 'history': self.history,
                   'sessions': self.sessions, 'board': self.board,
                   'settings': self.settings}
        try:
            directory = os.path.dirname(SAVE_PATH) or '.'
            fd, tmp = tempfile.mkstemp(dir=directory, prefix='.casino_', suffix='.tmp')
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                json.dump(payload, f, ensure_ascii=False)
            os.replace(tmp, SAVE_PATH)
        except OSError:
            pass

    def stats_line(self, game, label):
        s = self.stat(game)
        winrate = (s['wins'] / s['plays'] * 100) if s['plays'] else 0
        return (f"{label}: игр {s['plays']} | побед {s['wins']} "
                f"({winrate:.0f}%) | профит {money(s['profit'])}")


def apply_settings(profile):
    """Применяет настройки профиля к глобальным константам интерфейса."""
    global SPEED, ACCENT
    SPEED = int(profile.settings.get('speed', 1))
    ACCENT = profile.settings.get('accent', 'PURPLE')
