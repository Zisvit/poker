"""Общие компоненты казино: профиль игрока, цвета, ввод, утилиты."""

import json
import os
import random
import re
import select
import sys
import tempfile
import time

SAVE_PATH = os.path.expanduser("~/.casino_save.json")
OLD_SAVE_PATH = os.path.expanduser("~/.slot_machine_save.json")
START_BALANCE = 1000
MIN_BET = 10

SPEED = 1  # уровень скорости анимаций (1 — норма, 2 — быстро, 3 — турбо)
ACCENT = "PURPLE"  # акцентный цвет интерфейса
SOUND = True  # терминальный сигнал вкл/выкл

ACHIEVEMENTS = {
    "first_win": ("🏅 Первая победа", "Выигрыш в любой игре"),
    "rich": ("💰 Богач", "Баланс 5000+"),
    "high_roller": ("🎲 Хайроллер", "Ставка от 1000"),
    "slots_jackpot": ("💎 Джекпот", "Тройка 💎 на линии в слотах"),
    "bj_natural": ("🃏 Натуральный", "Победа с блэкджеком 3:2"),
    "wheel_strike": ("🎡 Точное число", "Выигрыш ставкой на число в рулетке"),
    "holdem_royal": ("👑 Роял-флеш", "Роял-флеш за столом холдема"),
    "tourney_win": ("🏆 Чемпион", "Победа в турнире по холдему"),
    "baccarat_natural": ("🎴 Натурал баккара", "Натурал 8/9 в баккаре"),
    "vp_royal": ("👑 Роял-флеш VP", "Роял-флеш в видео-покере"),
    "keno_big": ("🔢 Кено-удача", "Попадание 7+ чисел в кено"),
    "sicbo_triple": ("🎲 Трипл Сик Бо", "Ставка на трипл сыграла в Сик Бо"),
    "war_win": ("⚔️ Победа в войне", "Выигрыш «войны» в Casino War"),
    "hilo_streak": ("📈 Серия Hi-Lo", "Серия из 5 верных ответов в Hi-Lo"),
    "tcp_trips": ("🃏 Тройка TCP", "Тройка в трёхкарточном покере"),
    "reddog_big": ("🐕 Большой спред", "Победа в Red Dog при спреде 4"),
    "wheel_jackpot": ("🎡 Джекпот колеса", "Попадание в x45 на Колесе фортуны"),
    "scratch_jackpot": ("🎫 Скретч-джекпот", "Крупный выигрыш в скретч-карте"),
    "horse_longshot": ("🏇 Тёмная лошадка", "Победа ставки на аутсайдера в скачках"),
    "over7_lucky7": ("7️⃣ Счастливая семёрка", "Попадание ровно в 7 в Over/Under 7"),
    "ca_jackpot": ("⚓ Якорь удачи", "3 совпадения в Crown & Anchor"),
    "dice_poker_five": ("🎲 Покер на костях", "Покер (5 одинаковых) в Dice Poker"),
    "dice_duel_streak": ("🤺 Дуэлянт", "3 победы подряд в Дуэли костей"),
    "spin_x10": ("🌀 Множитель x10", "Попадание в x10 в Spin & Win"),
    "coin_streak": ("🪙 Серия орлов", "Серия из 5 угадываний в Coin Flip"),
    "mini_roulette_hit": ("🎯 Мини-точка", "Точное число в мини-рулетке"),
    "high_card_ace": ("🂡 Туз сверху", "Выигрыш тузом в High Card"),
    "rps_streak": ("✊ Серия RPS", "3 победы подряд в КНБ"),
    "shell_perfect": ("🥤 Чутьё", "3 угадывания напёрстков подряд"),
    "bingo_line": ("🎱 Бинго!", "Собрать линию в бинго"),
    "darts_bull": ("🎯 В яблочко", "Попадание в буллсай в дартсе"),
    "lottery_jackpot": ("🍀 Джекпот лотереи", "6 совпадений в лотерее 6/49"),
    "ladder_top": ("🪜 Верх лестницы", "Дойти до x20 в Лестнице"),
    "dt_tie": ("🐉 Тигр и Дракон", "Выиграть на ничьей в Dragon Tiger"),
    "plinko_max": ("🔻 Плинко!", "Попасть в крайний слот Плинко"),
    "mines_clean": ("💣 Сапёр", "Открыть 5 клеток без мин"),
    "crash_moon": ("🚀 На луну", "Забрать в Crash на x10+"),
    "limbo_hit": ("🎯 Лимбо", "Попасть в цель x10+ в Limbo"),
    "dice_sum12": ("🎲 Дюжина", "Угадать сумму 12"),
}

CHALLENGE_POOL = [
    ("slots", "plays", 3, 200),
    ("slots", "wins", 1, 300),
    ("roulette", "plays", 3, 200),
    ("roulette", "wins", 1, 300),
    ("roulette", "best", 200, 400),
    ("craps", "plays", 3, 200),
    ("craps", "wins", 1, 300),
    ("blackjack", "plays", 3, 200),
    ("blackjack", "wins", 1, 350),
    ("holdem", "plays", 1, 300),
    ("holdem", "wins", 1, 500),
    ("holdem", "best", 400, 500),
    ("tournament", "plays", 1, 400),
    ("baccarat", "plays", 3, 200),
    ("baccarat", "wins", 1, 300),
    ("video_poker", "plays", 2, 250),
    ("video_poker", "best", 300, 450),
    ("keno", "plays", 3, 200),
    ("keno", "best", 400, 500),
    ("sicbo", "plays", 3, 200),
    ("sicbo", "wins", 1, 300),
    ("war", "plays", 3, 200),
    ("war", "wins", 2, 250),
    ("hilo", "plays", 2, 200),
    ("hilo", "best", 300, 450),
    ("three_card_poker", "plays", 2, 250),
    ("three_card_poker", "wins", 1, 350),
    ("red_dog", "plays", 3, 200),
    ("red_dog", "wins", 1, 300),
    ("money_wheel", "plays", 3, 200),
    ("money_wheel", "best", 300, 450),
    ("chuck_a_luck", "plays", 3, 200),
    ("chuck_a_luck", "wins", 1, 300),
    ("scratch", "plays", 3, 200),
    ("scratch", "best", 300, 450),
    ("horse_race", "plays", 2, 250),
    ("horse_race", "wins", 1, 350),
    ("over_under_7", "plays", 3, 200),
    ("over_under_7", "wins", 2, 250),
    ("crown_anchor", "plays", 3, 200),
    ("crown_anchor", "wins", 1, 300),
    ("dice_poker", "plays", 2, 250),
    ("dice_poker", "best", 300, 450),
    ("dice_duel", "plays", 3, 200),
    ("dice_duel", "wins", 2, 250),
    ("spin_win", "plays", 3, 200),
    ("spin_win", "best", 300, 450),
    ("coin_flip", "plays", 3, 200),
    ("coin_flip", "best", 300, 450),
    ("mini_roulette", "plays", 3, 200),
    ("mini_roulette", "wins", 1, 300),
    ("high_card", "plays", 3, 200),
    ("high_card", "wins", 2, 250),
    ("rps", "plays", 3, 200),
    ("rps", "wins", 2, 250),
    ("shell_game", "plays", 3, 200),
    ("shell_game", "wins", 2, 250),
    ("bingo", "plays", 2, 250),
    ("bingo", "wins", 1, 350),
    ("darts", "plays", 3, 200),
    ("darts", "best", 300, 450),
    ("lottery", "plays", 2, 200),
    ("lottery", "best", 500, 600),
    ("ladder", "plays", 2, 250),
    ("ladder", "best", 400, 500),
    ("dragon_tiger", "plays", 3, 200),
    ("plinko", "plays", 3, 200),
    ("mines", "wins", 2, 300),
    ("crash", "best", 500, 500),
    ("limbo", "plays", 3, 200),
    ("dice_sum", "plays", 3, 200),
    (None, "profit", 250, 400),
]

CHALLENGE_GAME_NAMES = {
    "slots": "в СЛОТАХ",
    "roulette": "в РУЛЕТКЕ",
    "craps": "в КРЭПСЕ",
    "blackjack": "в БЛЭКДЖЕКЕ",
    "holdem": "в ХОЛДЕМЕ",
    "tournament": "в ТУРНИРЕ",
    "baccarat": "в БАККАРЕ",
    "video_poker": "в ВИДЕО-ПОКЕРЕ",
    "keno": "в КЕНО",
    "sicbo": "в СИК БО",
    "war": "в КАЗИНО ВОЙНЕ",
    "hilo": "в ХАЙ-ЛОУ",
    "three_card_poker": "в 3-КАРТОЧНОМ ПОКЕРЕ",
    "red_dog": "в РЕД ДОГ",
    "money_wheel": "на КОЛЕСЕ ФОРТУНЫ",
    "chuck_a_luck": "в ЧАК-А-ЛАК",
    "scratch": "в СКРЕТЧ-КАРТАХ",
    "horse_race": "на СКАЧКАХ",
    "over_under_7": "в БОЛЬШЕ/МЕНЬШЕ 7",
    "crown_anchor": "в КОРОНКЕ И ЯКОРЕ",
    "dice_poker": "в ПОКЕРЕ НА КОСТЯХ",
    "dice_duel": "в ДУЭЛИ КОСТЕЙ",
    "spin_win": "в SPIN & WIN",
    "coin_flip": "в КОИН-ФЛИПЕ",
    "mini_roulette": "в МИНИ-РУЛЕТКЕ",
    "high_card": "в ВЫСШЕЙ КАРТЕ",
    "rps": "в КАМЕНЬ-НОЖНИЦЫ-БУМАГА",
    "shell_game": "в НАПЁРСТКАХ",
    "bingo": "в БИНГО",
    "darts": "в ДАРТСЕ",
    "lottery": "в ЛОТЕРЕЕ",
    "ladder": "в ЛЕСТНИЦЕ",
    "dragon_tiger": "в ДРАКОН ПРОТИВ ТИГРА",
    "plinko": "в ПЛИНКО",
    "mines": "в МИНАХ",
    "crash": "в КРАШЕ",
    "limbo": "в ЛИМБО",
    "dice_sum": "в СУММЕ КОСТЕЙ",
}

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")

COLORS = {
    "RED": "\033[91m",
    "GREEN": "\033[92m",
    "YELLOW": "\033[93m",
    "BLUE": "\033[96m",
    "PURPLE": "\033[95m",
    "WHITE": "\033[97m",
    "GRAY": "\033[90m",
    "BOLD": "\033[1m",
    "DIM": "\033[2m",
    "HL": "\033[42m\033[30m",
    "REV": "\033[7m",
    "RESET": "\033[0m",
}


def c(text, color="BOLD"):
    return f"{COLORS[color]}{text}{COLORS['RESET']}"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def hide_cursor():
    sys.stdout.write("\033[?25l")


def show_cursor():
    sys.stdout.write("\033[?25h")


def flush():
    sys.stdout.flush()


def beep(times=1):
    """Терминальный сигнал (если терминал поддерживает)."""
    if not SOUND:
        return
    try:
        for _ in range(times):
            sys.stdout.write("\a")
        flush()
    except OSError:
        pass


def apply_settings(profile):
    """Применяет настройки профиля к глобальным константам интерфейса."""
    global SPEED, ACCENT, SOUND
    SPEED = int(profile.settings.get("speed", 1))
    ACCENT = profile.settings.get("accent", "PURPLE")
    SOUND = bool(profile.settings.get("sound", True))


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


INPUT_TIMEOUT = "\x00TIMEOUT"


def read_input_timeout(prompt, seconds):
    """Ввод с таймаутом: при истечении времени возвращает INPUT_TIMEOUT."""
    if not input_ready(seconds):
        return INPUT_TIMEOUT
    return read_input(prompt)


def read_input(prompt=""):
    """Ввод строки, устойчивый к локали терминала.

    Читает сырые байты из stdin и декодирует как UTF-8: кириллица
    в любой раскладке не роняет игру, даже если локаль терминала
    не UTF-8 (тогда встроенный input() бросает UnicodeDecodeError).
    Возвращает None при EOF/Ctrl+C.
    """
    try:
        sys.stdout.write(prompt)
        flush()
    except OSError:
        pass
    try:
        buf = getattr(sys.stdin, "buffer", None)
        if buf is not None:
            try:
                line = buf.readline()
            except (OSError, ValueError):
                return None
            if not line:
                return None
            return line.decode("utf-8", errors="replace").rstrip("\r\n")
        return input("")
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
            print(c(f"❌ Введите число от {lo} до {hi}", "RED"))
        else:
            print(c("❌ Введите целое число!", "RED"))


def press_enter(msg="Нажмите Enter, чтобы продолжить..."):
    read_input(c(f"⏎ {msg}", "GREEN"))


def confirm(msg):
    while True:
        raw = read_input(c(msg, "YELLOW") + " (д/н): ")
        if raw is None:
            return False
        raw = raw.strip().lower()
        if raw in ("д", "y", "да", "yes", "1"):
            return True
        if raw in ("н", "n", "нет", "no", "0"):
            return False
        print(c("❌ Ответьте д (да) или н (нет)", "RED"))


def title(text, color=None):
    color = color or ACCENT
    print(c("═" * 62, "GRAY"))
    print(c(f"  {text}", color))
    print(c("═" * 62, "GRAY"))


def phase(text):
    total = 62
    pad = (total - 2 - len(text)) // 2
    side = "─" * max(pad, 1)
    print(c(side, "GRAY") + c(f" {text} ", "YELLOW") + c(side, "GRAY"))


def vis_len(text):
    return len(ANSI_RE.sub("", text))


def frame(lines, title=None, color="BOLD", width=None):
    inner = ([title] if title else []) + list(lines)
    w = width or (max((vis_len(line) for line in inner), default=0) + 4)
    B, R = COLORS["GRAY"], COLORS["RESET"]
    out = [f"{B}╔{'═' * (w - 2)}╗{R}"]
    for line in inner:
        pad = w - 3 - vis_len(line)
        out.append(f"{B}║{R} {line}{' ' * max(pad, 0)}{B}║{R}")
    out.append(f"{B}╚{'═' * (w - 2)}╝{R}")
    return out


def box(lines, color="PURPLE"):
    width = max(len(line) for line in lines) + 4
    B, R = COLORS["GRAY"], COLORS["RESET"]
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
        self.daily = {}
        self.last_bet = {}
        self.challenges = {}
        self.settings = {"speed": 1, "accent": "PURPLE"}
        self._load()
        self._ensure_challenges()

    @staticmethod
    def _read(path):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return None

    def _load(self):
        data = self._read(SAVE_PATH) or self._read(OLD_SAVE_PATH)
        if not data:
            return
        self.balance = max(0, int(data.get("balance", START_BALANCE)))
        self.stats = data.get("stats") or {}
        self.biggest = int(data.get("biggest", 0))
        self.achievements = list(data.get("achievements") or [])
        self.history = list(data.get("history") or [])[-100:]
        self.sessions = data.get("sessions") or {}
        self.board = list(data.get("board") or [])[:10]
        self.daily = data.get("daily") or {}
        self.last_bet = data.get("last_bet") or {}
        self.challenges = data.get("challenges") or {}
        self.settings = data.get("settings") or self.settings
        if "spins" in self.stats:
            old = self.stats
            self.stats = {}
            self.stat("slots").update(
                {
                    "plays": int(old.get("spins", 0)),
                    "wins": int(old.get("wins", 0)),
                    "profit": 0,
                }
            )
            self.biggest = int(old.get("biggest", 0))

    def stat(self, game):
        return self.stats.setdefault(game, {"plays": 0, "wins": 0, "profit": 0})

    def record(self, game, bet, returned):
        s = self.stat(game)
        profit = returned - bet
        s["plays"] += 1
        s["wins"] += profit > 0
        s["profit"] += profit
        s["best"] = max(s.get("best", 0), profit)
        self.biggest = max(self.biggest, returned)
        self.history.append(self.balance)
        self.history = self.history[-100:]
        day = time.strftime("%Y-%m-%d")
        session = self.sessions.setdefault(day, {"plays": 0, "wins": 0, "profit": 0})
        session["plays"] += 1
        session["wins"] += profit > 0
        session["profit"] += profit
        daily_game = self.daily.setdefault(day, {}).setdefault(
            game, {"plays": 0, "wins": 0, "best": 0}
        )
        daily_game["plays"] += 1
        daily_game["wins"] += profit > 0
        daily_game["best"] = max(daily_game["best"], profit)
        if profit > 0:
            self.board.append({"game": game, "profit": profit, "date": day})
            self.board = sorted(self.board, key=lambda x: -x["profit"])[:10]
        if s["wins"] > 0:
            self.unlock("first_win")
        if self.balance >= 5000:
            self.unlock("rich")
        self._check_challenges(day)
        self.save()

    def _check_challenges(self, day):
        """Проверяет дневные задания и выдаёт награды за выполненные."""
        items = self.challenges.get("items") or []
        if self.challenges.get("date") != day:
            return
        for item in items:
            if item.get("done"):
                continue
            if not self._challenge_done(item, day):
                continue
            item["done"] = True
            self.balance += item["reward"]
            beep(2)
            print(
                c(
                    f"🎯 Задание выполнено: {challenge_desc(item)} "
                    f"— награда +{money(item['reward'])}!",
                    "GREEN",
                )
            )

    def _challenge_done(self, item, day=None):
        day = day or time.strftime("%Y-%m-%d")
        game, kind, target = item["game"], item["kind"], item["target"]
        if kind == "profit":
            return self.sessions.get(day, {}).get("profit", 0) >= target
        g = self.daily.get(day, {}).get(game, {})
        if kind == "plays":
            return g.get("plays", 0) >= target
        if kind == "wins":
            return g.get("wins", 0) >= target
        if kind == "best":
            return g.get("best", 0) >= target
        return False

    def _ensure_challenges(self):
        day = time.strftime("%Y-%m-%d")
        if self.challenges.get("date") != day:
            self.challenges = generate_challenges(day)
            self.save()

    def unlock(self, ach_id):
        if ach_id in ACHIEVEMENTS and ach_id not in self.achievements:
            self.achievements.append(ach_id)
            print(
                c(
                    f"🏆 Новое достижение: {ACHIEVEMENTS[ach_id][0]} — {ACHIEVEMENTS[ach_id][1]}",
                    "GREEN",
                )
            )
            self.save()

    def save(self):
        payload = {
            "balance": self.balance,
            "stats": self.stats,
            "biggest": self.biggest,
            "achievements": self.achievements,
            "history": self.history,
            "sessions": self.sessions,
            "board": self.board,
            "daily": self.daily,
            "last_bet": self.last_bet,
            "challenges": self.challenges,
            "settings": self.settings,
        }
        try:
            directory = os.path.dirname(SAVE_PATH) or "."
            fd, tmp = tempfile.mkstemp(dir=directory, prefix=".casino_", suffix=".tmp")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False)
            os.replace(tmp, SAVE_PATH)
        except OSError:
            pass

    def stats_line(self, game, label):
        s = self.stat(game)
        winrate = (s["wins"] / s["plays"] * 100) if s["plays"] else 0
        return (
            f"{label}: игр {s['plays']} | побед {s['wins']} "
            f"({winrate:.0f}%) | профит {money(s['profit'])}"
        )


# ─────────── Ежедневные задания ───────────


def rus_plural(n, one, few, many):
    n = abs(n) % 100
    if 10 < n < 20:
        return many
    n %= 10
    if n == 1:
        return one
    if 1 < n < 5:
        return few
    return many


def challenge_desc(item):
    game = item["game"] if isinstance(item, dict) else item[0]
    kind = item["kind"] if isinstance(item, dict) else item[1]
    target = item["target"] if isinstance(item, dict) else item[2]
    place = CHALLENGE_GAME_NAMES.get(game, "")
    if kind == "plays":
        return (
            f"Сыграйте {target} {rus_plural(target, 'партию', 'партии', 'партий')} "
            f"{place}"
        )
    if kind == "wins":
        return (
            f"Выиграйте {target} {rus_plural(target, 'партию', 'партии', 'партий')} "
            f"{place}"
        )
    if kind == "best":
        return f"Выиграйте {money(target)} за одну партию {place}"
    if kind == "profit":
        return f"Достигните прибыли {money(target)} за день"
    return "Задание"


def generate_challenges(day=None, count=3):
    """Случайный набор дневных заданий: [(game, kind, target, reward)]."""
    day = day or time.strftime("%Y-%m-%d")
    items = random.sample(CHALLENGE_POOL, count)
    return {
        "date": day,
        "items": [
            {"game": g, "kind": k, "target": t, "reward": r, "done": False}
            for g, k, t, r in items
        ],
    }


def apply_settings(profile):
    """Применяет настройки профиля к глобальным константам интерфейса."""
    global SPEED, ACCENT, SOUND
    SPEED = int(profile.settings.get("speed", 1))
    ACCENT = profile.settings.get("accent", "PURPLE")
    SOUND = bool(profile.settings.get("sound", True))
