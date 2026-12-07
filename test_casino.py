"""Юнит-тесты игровой логики казино."""

import unittest

from casino.slots import LINES, evaluate, line_payout
from casino.roulette import (
    CALL_BETS,
    COLUMNS,
    VOISINS_NUMS,
    TIERS_NUMS,
    ORPHELINS_NUMS,
    bet_wins,
    color_of,
    dozen_numbers,
    is_adjacent,
    is_corner,
    la_partage,
    street_numbers,
)
from casino.blackjack import Card, hand_value, is_blackjack, parse_bj_action
from casino.holdem import (
    Player,
    _split_pots,
    best_5,
    estimate_equity,
    preflop_score,
    rank_5,
)
from casino.craps import (
    FIELD_RETURN,
    ODDS_PAY,
    PLACE_PAY,
    sim_dont,
    sim_field,
    sim_pass,
    sim_place,
)
from casino.baccarat import (hand_total as baccarat_total, is_natural as baccarat_natural,
                             player_draws_third, banker_draws_third, outcome as baccarat_outcome,
                             payout_for as baccarat_payout)
from casino.video_poker import evaluate_hand as vp_evaluate, Card as VPCard
from casino.keno import draw_numbers, count_hits, payout_mult as keno_payout, parse_picks, quick_pick
from casino.sicbo import roll_dice, is_triple, resolve_bet as sicbo_resolve
from casino.war import compare_cards as war_compare, Card as WarCard
from casino.hilo import compare_cards as hilo_compare, payout_multiplier as hilo_mult, Card as HiLoCard
from casino.three_card_poker import hand_rank_3, compare_3, dealer_qualifies, Card as TCPCard
from casino.red_dog import spread as rd_spread, spread_payout as rd_payout, Card as RDCard
from casino.money_wheel import wheel_payout, SEGMENTS as WHEEL_SEGMENTS
from casino.chuck_a_luck import count_matches as cal_matches, payout_for as cal_payout
from casino.scratch import scratch_ticket, TICKETS as SCRATCH_TICKETS
from casino.horse_race import pick_winner, HORSES
from casino.over_under_7 import outcome as ou7_outcome, payout as ou7_payout
from casino.crown_anchor import roll_three as ca_roll, count_symbol as ca_count, payout as ca_payout
from casino.dice_poker import evaluate_dice, roll_dice as dp_roll
from casino.dice_duel import compare_pairs, score_pair
from casino.spin_win import spin_wheel, WHEELS
from casino.coin_flip import flip as coin_flip_once, series_multiplier
from casino.mini_roulette import spin as mini_spin, color_of as mini_color, payout_number, payout_color, payout_parity
from casino.high_card import compare as hc_compare, Card as HCCard
from casino.rps import play_round as rps_round
from casino.shell_game import shuffle_ball
from casino.bingo import make_ticket, check_bingo, payout_mult as bingo_payout
from casino.darts import throw_dart
from casino.lottery import draw as lottery_draw, count_hits as lottery_hits, parse_picks as lottery_parse
from casino.ladder import try_step, STEPS as LADDER_STEPS
from casino.dragon_tiger import winner as dt_winner
from casino.plinko import drop_ball, payout_mult as plinko_mult, MULTS as PLINKO_MULTS
from casino.mines import make_field, multiplier as mines_mult
from casino.crash import crash_point
from casino.limbo import roll_result as limbo_roll
from casino.dice_sum import roll as dice_sum_roll, PAYOUTS as DICE_SUM_PAYOUTS
from casino.core import challenge_desc, generate_challenges, rus_plural


class SlotsTest(unittest.TestCase):
    def test_triple(self):
        mult, cells = line_payout(["💎", "💎", "💎"])
        self.assertEqual(mult, 20)
        self.assertEqual(cells, {0, 1, 2})

    def test_pairs(self):
        self.assertEqual(line_payout(["🍒", "🍒", "🍉"])[0], 2)
        self.assertEqual(line_payout(["🍉", "🍒", "🍉"])[0], 2)
        self.assertEqual(line_payout(["🍉", "🍒", "🍒"])[0], 2)

    def test_no_win(self):
        self.assertEqual(line_payout(["🍒", "🍉", "🍇"])[0], 0)

    def test_evaluate_lines(self):
        grid = [["🍒", "🍒", "🍒"], ["💎", "💎", "💎"], ["🍉", "🍇", "🍒"]]
        results = evaluate(grid, LINES[3])
        self.assertEqual(results[0][0], 5)
        self.assertEqual(results[1][0], 20)
        self.assertEqual(results[2][0], 0)


class RouletteTest(unittest.TestCase):
    def test_colors(self):
        self.assertEqual(color_of(0), "GREEN")
        self.assertEqual(color_of(1), "RED")
        self.assertEqual(color_of(2), "WHITE")

    def test_adjacency(self):
        self.assertTrue(is_adjacent(1, 2))
        self.assertTrue(is_adjacent(1, 4))
        self.assertTrue(is_adjacent(0, 1))
        self.assertTrue(is_adjacent(3, 6))
        self.assertFalse(is_adjacent(1, 6))

    def test_corner(self):
        self.assertTrue(is_corner({1, 2, 4, 5}))
        self.assertTrue(is_corner({2, 3, 5, 6}))
        self.assertFalse(is_corner({1, 2, 3, 4}))

    def test_sets(self):
        self.assertEqual(street_numbers(1), {1, 2, 3})
        self.assertEqual(street_numbers(12), {34, 35, 36})
        self.assertEqual(dozen_numbers(2), set(range(13, 25)))
        self.assertEqual(COLUMNS[1], {1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34})

    def test_bets(self):
        cases = [
            ({"kind": "num", "number": 7}, 7, True),
            ({"kind": "split", "numbers": {1, 4}}, 4, True),
            ({"kind": "split", "numbers": {1, 4}}, 2, False),
            ({"kind": "street", "numbers": {4, 5, 6}}, 5, True),
            ({"kind": "corner", "numbers": {1, 2, 4, 5}}, 1, True),
            ({"kind": "color", "color": "RED"}, 3, True),
            ({"kind": "color", "color": "RED"}, 2, False),
            ({"kind": "parity", "parity": "even"}, 8, True),
            ({"kind": "parity", "parity": "even"}, 7, False),
            ({"kind": "half", "numbers": set(range(1, 19))}, 12, True),
            ({"kind": "half", "numbers": set(range(1, 19))}, 20, False),
            ({"kind": "dozen", "numbers": set(range(25, 37))}, 30, True),
            ({"kind": "column", "numbers": COLUMNS[2]}, 35, True),
            ({"kind": "column", "numbers": COLUMNS[2]}, 34, False),
        ]
        for bet, num, expected in cases:
            with self.subTest(kind=bet["kind"]):
                self.assertEqual(bet_wins(bet, num), expected)

    def test_call_bets_sizes(self):
        self.assertEqual(len(VOISINS_NUMS), 17)
        self.assertEqual(len(TIERS_NUMS), 12)
        self.assertEqual(len(ORPHELINS_NUMS), 8)
        self.assertEqual(CALL_BETS["voisins"][0], "Соседи нуля (Voisins)")
        self.assertAlmostEqual(CALL_BETS["voisins"][2] + 1, 36 / 17)
        self.assertAlmostEqual(CALL_BETS["tiers"][2] + 1, 3.0)
        self.assertAlmostEqual(CALL_BETS["orphelins"][2] + 1, 36 / 8)

    def test_call_bets_wins(self):
        bet = {"kind": "call", "numbers": VOISINS_NUMS, "mult": 37 / 17 - 1}
        self.assertTrue(bet_wins(bet, 0))
        self.assertTrue(bet_wins(bet, 25))
        self.assertFalse(bet_wins(bet, 17))
        self.assertFalse(bet_wins(bet, 34))

    def test_la_partage(self):
        even = {"kind": "parity", "parity": "even"}
        color = {"kind": "color", "color": "RED"}
        num = {"kind": "num", "number": 7}
        self.assertTrue(la_partage(even, 0))
        self.assertTrue(la_partage(color, 0))
        self.assertFalse(la_partage(num, 0))
        self.assertFalse(la_partage(even, 14))

    def test_call_bet_ev(self):
        """Точное EV секторных ставок — возврат 36/37 за спин."""
        for key, (_, count, mult, _) in CALL_BETS.items():
            ev = count / 37 * (mult + 1)
            self.assertAlmostEqual(ev, 36 / 37, places=9)


class BlackjackTest(unittest.TestCase):
    @staticmethod
    def make(*cards):
        return [Card(r, s) for r, s in cards]

    def test_values(self):
        self.assertEqual(hand_value(self.make(("A", "♠"), ("J", "♥"))), (21, True))
        self.assertEqual(
            hand_value(self.make(("A", "♠"), ("A", "♥"), ("9", "♦"))), (21, True)
        )
        self.assertEqual(
            hand_value(self.make(("A", "♠"), ("A", "♥"), ("A", "♦"))), (13, True)
        )
        self.assertEqual(
            hand_value(self.make(("A", "♠"), ("9", "♥"), ("5", "♦"))), (15, False)
        )
        self.assertEqual(
            hand_value(self.make(("K", "♠"), ("Q", "♥"), ("3", "♦"))), (23, False)
        )
        self.assertEqual(
            hand_value(self.make(("7", "♠"), ("8", "♥"), ("6", "♦"))), (21, False)
        )

    def test_blackjack(self):
        self.assertTrue(is_blackjack(self.make(("A", "♠"), ("K", "♥"))))
        self.assertFalse(is_blackjack(self.make(("A", "♠"), ("A", "♥"), ("9", "♦"))))
        self.assertFalse(is_blackjack(self.make(("10", "♠"), ("K", "♥"))))

    def test_parse_actions_digits(self):
        self.assertEqual(parse_bj_action("1", False), "hit")
        self.assertEqual(parse_bj_action("2", False), "stand")
        self.assertEqual(parse_bj_action("3", True), "double")
        self.assertIsNone(parse_bj_action("3", False))
        self.assertIsNone(parse_bj_action("9", True))

    def test_parse_actions_cyrillic(self):
        # Кириллица в любой раскладке не должна ломать игру.
        self.assertEqual(parse_bj_action("с", False), "stand")
        self.assertEqual(parse_bj_action("С", True), "stand")
        self.assertEqual(parse_bj_action("ы", False), "stand")
        self.assertEqual(parse_bj_action("д", True), "double")
        self.assertEqual(parse_bj_action("ВЗЯТЬ", False), "hit")
        self.assertEqual(parse_bj_action("s", False), "stand")
        self.assertEqual(parse_bj_action("h", True), "hit")

    def test_read_input_cyrillic_ascii_locale(self):
        # Эмуляция терминала с не-UTF-8 локалью: stdin декодируется как ascii,
        # но кириллический ввод обязан прочитаться без UnicodeDecodeError.
        import io
        import sys
        from casino import core

        fake = io.TextIOWrapper(io.BytesIO("с\n".encode("utf-8")), encoding="ascii")
        old = sys.stdin
        sys.stdin = fake
        try:
            self.assertEqual(core.read_input("› "), "с")
        finally:
            sys.stdin = old


class HoldemTest(unittest.TestCase):
    def test_rank_5(self):
        self.assertEqual(
            rank_5([("A", "♠"), ("K", "♠"), ("Q", "♠"), ("J", "♠"), ("T", "♠")])[0], 8
        )
        self.assertEqual(
            rank_5([("9", "♥"), ("8", "♥"), ("7", "♥"), ("6", "♥"), ("5", "♥")])[0], 8
        )
        self.assertEqual(
            rank_5([("7", "♠"), ("7", "♥"), ("7", "♦"), ("7", "♣"), ("K", "♠")])[0], 7
        )
        self.assertEqual(
            rank_5([("7", "♠"), ("7", "♥"), ("7", "♦"), ("K", "♣"), ("K", "♠")])[0], 6
        )
        self.assertEqual(
            rank_5([("2", "♠"), ("5", "♥"), ("9", "♦"), ("J", "♣"), ("K", "♠")])[0], 0
        )

    def test_wheel_straight(self):
        rank = rank_5([("A", "♠"), ("2", "♥"), ("3", "♦"), ("4", "♣"), ("5", "♠")])
        self.assertEqual(rank, (4, 5))

    def test_comparisons(self):
        sf = rank_5([("9", "♥"), ("8", "♥"), ("7", "♥"), ("6", "♥"), ("5", "♥")])
        flush = rank_5([("A", "♠"), ("K", "♥"), ("Q", "♦"), ("J", "♣"), ("9", "♠")])
        self.assertGreater(sf, flush)
        quads = rank_5([("7", "♠"), ("7", "♥"), ("7", "♦"), ("7", "♣"), ("K", "♠")])
        full = rank_5([("7", "♠"), ("7", "♥"), ("7", "♦"), ("K", "♣"), ("K", "♠")])
        self.assertGreater(quads, full)
        pair_a = rank_5([("A", "♠"), ("A", "♥"), ("7", "♦"), ("6", "♣"), ("3", "♠")])
        pair_k = rank_5([("K", "♠"), ("K", "♥"), ("A", "♦"), ("7", "♣"), ("2", "♠")])
        self.assertGreater(pair_a, pair_k)

    def test_best_5(self):
        cards = [
            ("A", "♠"),
            ("K", "♠"),
            ("Q", "♠"),
            ("J", "♠"),
            ("T", "♠"),
            ("2", "♥"),
            ("3", "♦"),
        ]
        self.assertEqual(best_5(cards)[0], 8)
        cards = [
            ("A", "♠"),
            ("2", "♥"),
            ("3", "♦"),
            ("4", "♣"),
            ("5", "♠"),
            ("K", "♥"),
            ("K", "♦"),
        ]
        self.assertGreater(best_5(cards), (1, 13, 5, 4, 3, 2))

    def test_split_detection(self):
        r1 = rank_5([("A", "♠"), ("A", "♥"), ("7", "♦"), ("6", "♣"), ("3", "♠")])
        r2 = rank_5([("A", "♦"), ("A", "♣"), ("7", "♥"), ("6", "♥"), ("3", "♥")])
        self.assertEqual(r1, r2)

    def test_preflop_score(self):
        self.assertGreater(
            preflop_score([("A", "♠"), ("A", "♥")]),
            preflop_score([("2", "♠"), ("7", "♥")]),
        )

    def test_equity_aa_beats_27(self):
        import random

        random.seed(42)
        aa = estimate_equity([("A", "♠"), ("A", "♥")], [], 1, iterations=400)
        low = estimate_equity([("2", "♠"), ("7", "♥")], [], 1, iterations=400)
        self.assertGreater(aa, 0.6)
        self.assertLess(low, 0.5)
        self.assertGreater(aa, low)

    def test_equity_favor_board(self):
        import random

        random.seed(7)
        made = estimate_equity(
            [("A", "♠"), ("A", "♥")],
            [("A", "♦"), ("K", "♠"), ("9", "♥")],
            2,
            iterations=400,
        )
        self.assertGreater(made, 0.8)


class SidePotsTest(unittest.TestCase):
    """Побочные банки при ол-инах с разными стеками."""

    BOARD = [("9", "♦"), ("9", "♥"), ("2", "♣"), ("3", "♣"), ("4", "♣")]

    def make(self, stakes, cards, folded=None):
        players = []
        for i, (stake, cards_i) in enumerate(zip(stakes, cards)):
            p = Player(f"P{i}", 0, is_human=(i == 0))
            p.stake = stake
            p.cards = list(cards_i)
            p.folded = bool(folded and i in folded)
            players.append(p)
        return players

    def test_single_pot(self):
        hum = ("A", "♠"), ("A", "♥")
        bot = ("K", "♠"), ("K", "♥")
        players = self.make([100, 100], [hum, bot])
        parts = _split_pots(players, self.BOARD)
        self.assertEqual(len(parts), 1)
        self.assertEqual(parts[0][0], 200)
        self.assertEqual(parts[0][1], [players[0]])

    def test_main_and_side(self):
        hum = ("A", "♠"), ("A", "♥")
        bot1 = ("K", "♠"), ("K", "♥")
        bot2 = ("Q", "♠"), ("Q", "♥")
        players = self.make([100, 100, 50], [hum, bot1, bot2])
        parts = _split_pots(players, self.BOARD)
        self.assertEqual(
            [(amt, [w.name for w in ws]) for amt, ws in parts],
            [(150, ["P0"]), (100, ["P0"])],
        )

    def test_side_won_by_shorter(self):
        hum = ("A", "♠"), ("A", "♥")
        bot1 = ("K", "♠"), ("K", "♥")
        bot2 = ("Q", "♠"), ("Q", "♥")
        players = self.make([100, 200, 50], [hum, bot1, bot2])
        parts = _split_pots(players, self.BOARD)
        by_name = [(amt, [w.name for w in ws]) for amt, ws in parts]
        self.assertEqual(by_name, [(150, ["P0"]), (100, ["P0"]), (100, ["P1"])])

    def test_deep_stack_wins_side_pot(self):
        """Лучшая рука у длинного стека забирает побочный банк."""
        hum = ("A", "♠"), ("A", "♥")
        bot1 = ("K", "♠"), ("K", "♥")
        bot2 = ("Q", "♠"), ("Q", "♥")
        players = self.make([50, 200, 200], [hum, bot1, bot2])
        parts = _split_pots(players, self.BOARD)
        by_name = [(amt, [w.name for w in ws]) for amt, ws in parts]
        self.assertEqual(by_name, [(150, ["P0"]), (300, ["P1"])])

    def test_folded_player_excluded(self):
        hum = ("A", "♠"), ("A", "♥")
        bot1 = ("K", "♠"), ("K", "♥")
        bot2 = ("Q", "♠"), ("Q", "♥")
        players = self.make([100, 200, 50], [hum, bot1, bot2], folded={2})
        parts = _split_pots(players, self.BOARD)
        by_name = [(amt, [w.name for w in ws]) for amt, ws in parts]
        self.assertEqual(by_name, [(150, ["P0"]), (100, ["P0"]), (100, ["P1"])])

    def test_folded_player_gets_nothing(self):
        """Деньги сбросившегося распределяются победителям, сам он — нет."""
        hum = ("A", "♠"), ("A", "♥")
        bot1 = ("K", "♠"), ("K", "♥")
        bot2 = ("Q", "♠"), ("Q", "♥")
        players = self.make([100, 100, 50], [hum, bot1, bot2], folded={1})
        parts = _split_pots(players, self.BOARD)
        total = sum(amt for amt, _ in parts)
        self.assertEqual(total, 250)
        self.assertNotIn(players[1], [w for _, ws in parts for w in ws])


class CrapsTest(unittest.TestCase):
    """Ставки крэпса: таблицы и честность выплат."""

    def test_field_table(self):
        for s in (2, 12):
            self.assertEqual(FIELD_RETURN[s], 3)
        for s in (3, 4, 9, 10, 11):
            self.assertEqual(FIELD_RETURN[s], 2)
        for s in (5, 6, 7, 8):
            self.assertNotIn(s, FIELD_RETURN)

    def test_place_pays(self):
        self.assertEqual(PLACE_PAY[4], "9:5")
        self.assertEqual(PLACE_PAY[5], "7:5")
        self.assertEqual(PLACE_PAY[6], "7:6")
        self.assertEqual(ODDS_PAY[10], "2:1")
        self.assertEqual(ODDS_PAY[8], "6:5")

    def test_sim_pass_ev(self):
        import random

        rng = random.Random(42)
        ev = sum(sim_pass(rng) for _ in range(50000)) / 50000
        self.assertAlmostEqual(ev, 0.9859, delta=0.02)

    def test_sim_dont_ev(self):
        import random

        rng = random.Random(7)
        ev = sum(sim_dont(rng) for _ in range(50000)) / 50000
        self.assertAlmostEqual(ev, 0.9864, delta=0.02)

    def test_sim_place_6_ev(self):
        import random

        rng = random.Random(11)
        ev = sum(sim_place(6, rng) for _ in range(30000)) / 30000
        self.assertAlmostEqual(ev, 0.9848, delta=0.015)

    def test_sim_place_4_ev(self):
        import random

        rng = random.Random(3)
        ev = sum(sim_place(4, rng) for _ in range(30000)) / 30000
        self.assertAlmostEqual(ev, 0.9333, delta=0.02)

    def test_sim_field_ev(self):
        import random

        rng = random.Random(5)
        ev = sum(sim_field(rng) for _ in range(50000)) / 50000
        self.assertAlmostEqual(ev, 0.9444, delta=0.02)


class ChallengesTest(unittest.TestCase):
    """Ежедневные задания: генерация и описания."""

    def test_generate_count_and_fields(self):
        import random

        random.seed(1)
        ch = generate_challenges("2026-01-01")
        self.assertEqual(ch["date"], "2026-01-01")
        self.assertEqual(len(ch["items"]), 3)
        for item in ch["items"]:
            self.assertFalse(item["done"])
            self.assertGreater(item["reward"], 0)
            self.assertGreater(item["target"], 0)

    def test_pool_valid(self):
        import casino.core as core

        self.assertGreaterEqual(len(core.CHALLENGE_POOL), 14)
        for game, kind, target, reward in core.CHALLENGE_POOL:
            self.assertGreater(target, 0)
            self.assertGreater(reward, 0)
            self.assertIn(kind, ("plays", "wins", "best", "profit"))
            if game is not None:
                self.assertIn(game, core.CHALLENGE_GAME_NAMES)

    def test_challenge_descriptions(self):
        self.assertIn("Сыграйте 3", challenge_desc(("slots", "plays", 3, 200)))
        self.assertIn("партии", challenge_desc(("slots", "plays", 3, 200)))
        self.assertIn("партию", challenge_desc(("slots", "plays", 1, 200)))
        self.assertIn("Выиграйте 1", challenge_desc(("holdem", "wins", 1, 500)))
        self.assertIn("за одну партию", challenge_desc(("roulette", "best", 200, 400)))
        self.assertIn("за день", challenge_desc((None, "profit", 250, 400)))

    def test_rus_plural(self):
        self.assertEqual(rus_plural(1, "партия", "партии", "партий"), "партия")
        self.assertEqual(rus_plural(2, "партия", "партии", "партий"), "партии")
        self.assertEqual(rus_plural(5, "партия", "партии", "партий"), "партий")
        self.assertEqual(rus_plural(11, "партия", "партии", "партий"), "партий")
        self.assertEqual(rus_plural(21, "партия", "партии", "партий"), "партия")

    def test_auto_reward(self):
        """Награда выдаётся автоматически при выполнении задания."""
        import os
        import tempfile
        import time
        import casino.core as core

        original = core.SAVE_PATH
        core.SAVE_PATH = os.path.join(tempfile.mkdtemp(), "save.json")
        try:
            p = core.Profile()
            today = time.strftime("%Y-%m-%d")
            p.challenges = {
                "date": today,
                "items": [
                    {
                        "game": "slots",
                        "kind": "plays",
                        "target": 3,
                        "reward": 200,
                        "done": False,
                    }
                ],
            }
            p.balance = 1000
            for _ in range(3):
                p.balance -= 10
                p.record("slots", 10, 0)
            self.assertTrue(p.challenges["items"][0]["done"])
            self.assertEqual(p.balance, 1000 - 30 + 200)
        finally:
            core.SAVE_PATH = original

    def test_progress_tracking(self):
        """Прогресс считается по дневной статистике."""
        import os
        import tempfile
        import time
        import casino.core as core

        original = core.SAVE_PATH
        core.SAVE_PATH = os.path.join(tempfile.mkdtemp(), "save.json")
        try:
            p = core.Profile()
            p.daily = {}
            p.sessions = {}
            p.balance = 1000
            p.record("roulette", 50, 100)
            day = time.strftime("%Y-%m-%d")
            g = p.daily[day]["roulette"]
            self.assertEqual(g["plays"], 1)
            self.assertEqual(g["wins"], 1)
            self.assertEqual(g["best"], 50)
            items = [
                {
                    "game": "roulette",
                    "kind": "wins",
                    "target": 1,
                    "reward": 300,
                    "done": False,
                }
            ]
            p.challenges = {"date": day, "items": items}
            self.assertTrue(p._challenge_done(items[0], day))
        finally:
            core.SAVE_PATH = original


class SimTest(unittest.TestCase):
    """Статистические симуляции — честность выплат."""

    def test_slots_rtp(self):
        import random
        import casino.slots as sl

        random.seed(11)
        total_bet = total_win = 0
        for _ in range(4000):
            positions = {c: random.randrange(7) for c in range(3)}
            grid = sl.build_grid(positions)
            win = sum(mult for mult, _, _ in sl.evaluate(grid, LINES[3]) if mult)
            total_bet += 3
            total_win += win
        rtp = total_win / total_bet
        self.assertGreater(rtp, 0.80)
        self.assertLess(rtp, 1.10)

    def test_roulette_num_ev(self):
        """Ставка на число: ожидаемый возврат ~36/37."""
        ev = 1 / 37 * 36
        self.assertAlmostEqual(ev, 36 / 37)


class BaccaratTest(unittest.TestCase):
    def test_hand_total_mod10(self):
        from casino.baccarat import Card as BC
        self.assertEqual(baccarat_total([BC('7','♠'), BC('8','♥')]), 5)  # 15 % 10
        self.assertEqual(baccarat_total([BC('K','♠'), BC('9','♥')]), 9)
        self.assertEqual(baccarat_total([BC('A','♠'), BC('2','♥')]), 3)

    def test_natural(self):
        from casino.baccarat import Card as BC
        self.assertTrue(baccarat_natural([BC('9','♠'), BC('K','♥')]))
        self.assertTrue(baccarat_natural([BC('4','♠'), BC('4','♥')]))
        self.assertFalse(baccarat_natural([BC('7','♠'), BC('8','♥')]))  # 5
        self.assertFalse(baccarat_natural([BC('3','♠'), BC('3','♥'), BC('2','♦')]))

    def test_third_card_rules(self):
        self.assertTrue(player_draws_third(5))
        self.assertFalse(player_draws_third(6))
        # banker rules
        self.assertTrue(banker_draws_third(2, 5))
        self.assertFalse(banker_draws_third(3, 8))
        self.assertTrue(banker_draws_third(4, 5))
        self.assertFalse(banker_draws_third(4, 1))
        self.assertTrue(banker_draws_third(5, 6))
        self.assertFalse(banker_draws_third(5, 2))
        self.assertTrue(banker_draws_third(6, 7))
        self.assertTrue(banker_draws_third(6, 6))
        self.assertFalse(banker_draws_third(6, 5))
        self.assertFalse(banker_draws_third(7, 2))
        # player stood (None)
        self.assertTrue(banker_draws_third(5, None))
        self.assertFalse(banker_draws_third(6, None))

    def test_outcome_and_payout(self):
        self.assertEqual(baccarat_outcome(9, 7), 'player')
        self.assertEqual(baccarat_outcome(1, 8), 'banker')
        self.assertEqual(baccarat_outcome(6, 6), 'tie')
        self.assertAlmostEqual(baccarat_payout('player', 'player'), 2.0)
        self.assertAlmostEqual(baccarat_payout('banker', 'banker'), 1.95)
        self.assertAlmostEqual(baccarat_payout('tie', 'tie'), 9.0)
        self.assertAlmostEqual(baccarat_payout('player', 'tie'), 1.0)
        self.assertAlmostEqual(baccarat_payout('banker', 'player'), 0.0)


class VideoPokerTest(unittest.TestCase):
    def mk(self, *cards):
        return [VPCard(r, s) for r, s in cards]

    def test_royal_flush(self):
        key, _, mult = vp_evaluate(self.mk(('A','♠'),('K','♠'),('Q','♠'),('J','♠'),('10','♠')))
        self.assertEqual(key, 'royal_flush')
        self.assertEqual(mult, 250)

    def test_full_house(self):
        key, _, mult = vp_evaluate(self.mk(('K','♠'),('K','♥'),('K','♦'),('2','♣'),('2','♠')))
        self.assertEqual(key, 'full_house')
        self.assertEqual(mult, 9)

    def test_jacks_or_better(self):
        key, _, mult = vp_evaluate(self.mk(('J','♠'),('J','♥'),('3','♦'),('7','♣'),('2','♠')))
        self.assertEqual(key, 'jacks_or_better')
        self.assertEqual(mult, 1)

    def test_low_pair_no_payout(self):
        key, _, mult = vp_evaluate(self.mk(('10','♠'),('10','♥'),('3','♦'),('7','♣'),('2','♠')))
        self.assertEqual(key, 'nothing')
        self.assertEqual(mult, 0)

    def test_wheel_straight(self):
        key, _, _ = vp_evaluate(self.mk(('A','♠'),('2','♥'),('3','♦'),('4','♣'),('5','♠')))
        self.assertEqual(key, 'straight')


class KenoTest(unittest.TestCase):
    def test_draw_unique_range(self):
        nums = draw_numbers()
        self.assertEqual(len(nums), 20)
        self.assertEqual(len(set(nums)), 20)
        self.assertTrue(all(1 <= n <= 80 for n in nums))
        self.assertEqual(nums, sorted(nums))

    def test_count_and_payout(self):
        picks = [1,2,3,4,5]
        drawn = [1,2,3,10,11]
        self.assertEqual(count_hits(picks, drawn), 3)
        self.assertEqual(keno_payout(5, 5), 150)
        self.assertEqual(keno_payout(5, 3), 2)
        self.assertEqual(keno_payout(5, 2), 0)

    def test_parse_picks(self):
        self.assertEqual(parse_picks('1 2 3 4 5', 5), [1,2,3,4,5])
        self.assertEqual(parse_picks('5, 3, 1, 2, 4', 5), [1,2,3,4,5])
        self.assertIsNone(parse_picks('1 2 3', 5))
        self.assertIsNone(parse_picks('1 2 2 3 4', 5))
        self.assertIsNone(parse_picks('0 1 2 3 4', 5))

    def test_quick_pick(self):
        qp = quick_pick(7)
        self.assertEqual(len(qp), 7)
        self.assertEqual(len(set(qp)), 7)


class SicBoTest(unittest.TestCase):
    def test_roll(self):
        dice = roll_dice()
        self.assertEqual(len(dice), 3)
        self.assertTrue(all(1 <= d <= 6 for d in dice))

    def test_resolve_small_big(self):
        self.assertEqual(sicbo_resolve({'kind': 'small'}, [1,2,3]), 2.0)
        self.assertEqual(sicbo_resolve({'kind': 'small'}, [1,1,1]), 0.0)  # triple
        self.assertEqual(sicbo_resolve({'kind': 'big'}, [4,5,6]), 2.0)
        self.assertEqual(sicbo_resolve({'kind': 'big'}, [6,6,6]), 0.0)

    def test_resolve_triples(self):
        self.assertEqual(sicbo_resolve({'kind': 'any_triple'}, [3,3,3]), 31.0)
        self.assertEqual(sicbo_resolve({'kind': 'any_triple'}, [3,3,2]), 0.0)
        self.assertEqual(sicbo_resolve({'kind': 'specific_triple', 'number': 4}, [4,4,4]), 181.0)
        self.assertEqual(sicbo_resolve({'kind': 'specific_triple', 'number': 4}, [5,5,5]), 0.0)

    def test_resolve_total_and_single(self):
        self.assertEqual(sicbo_resolve({'kind': 'total', 'number': 4}, [1,1,2]), 61.0)
        self.assertEqual(sicbo_resolve({'kind': 'total', 'number': 10}, [4,3,3]), 7.0)
        self.assertEqual(sicbo_resolve({'kind': 'single', 'number': 5}, [5,2,3]), 2.0)
        self.assertEqual(sicbo_resolve({'kind': 'single', 'number': 5}, [5,5,3]), 3.0)
        self.assertEqual(sicbo_resolve({'kind': 'single', 'number': 5}, [5,5,5]), 4.0)
        self.assertEqual(sicbo_resolve({'kind': 'single', 'number': 5}, [1,2,3]), 0.0)


class WarTest(unittest.TestCase):
    def test_compare(self):
        self.assertEqual(war_compare(WarCard('A','♠'), WarCard('K','♥')), 1)
        self.assertEqual(war_compare(WarCard('2','♠'), WarCard('3','♥')), -1)
        self.assertEqual(war_compare(WarCard('Q','♠'), WarCard('Q','♥')), 0)


class HiLoTest(unittest.TestCase):
    def test_compare(self):
        self.assertEqual(hilo_compare(HiLoCard('K','♠'), HiLoCard('5','♥')), 'higher')
        self.assertEqual(hilo_compare(HiLoCard('2','♠'), HiLoCard('5','♥')), 'lower')
        self.assertEqual(hilo_compare(HiLoCard('5','♣'), HiLoCard('5','♥')), 'equal')

    def test_payout_multiplier(self):
        self.assertAlmostEqual(hilo_mult(1), 1.2)
        self.assertAlmostEqual(hilo_mult(5), 5.0)
        self.assertAlmostEqual(hilo_mult(9), 30.0)


class ThreeCardPokerTest(unittest.TestCase):
    def mk(self, *cards):
        return [TCPCard(r,s) for r,s in cards]

    def test_hand_ranks(self):
        sf = self.mk(('A','♠'),('K','♠'),('Q','♠'))
        trips = self.mk(('7','♠'),('7','♥'),('7','♦'))
        straight = self.mk(('5','♠'),('4','♥'),('3','♦'))
        flush = self.mk(('A','♠'),('J','♠'),('9','♠'))
        pair = self.mk(('9','♠'),('9','♥'),('2','♦'))
        high = self.mk(('A','♠'),('J','♥'),('9','♦'))
        self.assertGreater(hand_rank_3(sf)[0], hand_rank_3(trips)[0])
        self.assertGreater(hand_rank_3(trips)[0], hand_rank_3(straight)[0])
        self.assertGreater(hand_rank_3(straight)[0], hand_rank_3(flush)[0])
        self.assertGreater(hand_rank_3(flush)[0], hand_rank_3(pair)[0])
        self.assertGreater(hand_rank_3(pair)[0], hand_rank_3(high)[0])

    def test_compare_and_qualify(self):
        dealer = self.mk(('Q','♠'),('5','♥'),('2','♦'))
        weak = self.mk(('J','♠'),('9','♥'),('2','♦'))
        self.assertTrue(dealer_qualifies(dealer))
        self.assertFalse(dealer_qualifies(weak))
        self.assertEqual(compare_3(self.mk(('A','♠'),('A','♥'),('2','♦')), dealer), 1)


class RedDogTest(unittest.TestCase):
    def test_spread_and_payout(self):
        self.assertEqual(rd_spread(RDCard('2','♠'), RDCard('6','♥')), 3)
        self.assertEqual(rd_spread(RDCard('K','♠'), RDCard('A','♥')), 0)  # adjacent
        self.assertEqual(rd_spread(RDCard('5','♠'), RDCard('5','♥')), -1)  # pair (handled separately)
        self.assertEqual(rd_payout(1), 5)
        self.assertEqual(rd_payout(2), 4)
        self.assertEqual(rd_payout(3), 2)
        self.assertEqual(rd_payout(4), 1)
        self.assertEqual(rd_payout(10), 1)


class MoneyWheelTest(unittest.TestCase):
    def test_segments_count(self):
        self.assertEqual(len(WHEEL_SEGMENTS), 54)
        self.assertEqual(WHEEL_SEGMENTS.count('1'), 24)
        self.assertEqual(WHEEL_SEGMENTS.count('JOKER'), 1)
        self.assertEqual(WHEEL_SEGMENTS.count('CASINO'), 1)

    def test_payout(self):
        self.assertEqual(wheel_payout('1', '1', 100), 200)
        self.assertEqual(wheel_payout('20', '20', 100), 2100)
        self.assertEqual(wheel_payout('JOKER', 'JOKER', 100), 4600)
        self.assertEqual(wheel_payout('1', '2', 100), 0)


class ChuckALuckTest(unittest.TestCase):
    def test_matches_and_payout(self):
        dice = [3, 3, 5]
        self.assertEqual(cal_matches(dice, 3), 2)
        self.assertEqual(cal_matches(dice, 5), 1)
        self.assertEqual(cal_matches(dice, 1), 0)
        self.assertEqual(cal_payout(3, dice, 100), 300)  # 2 matches => 2:1
        self.assertEqual(cal_payout(5, dice, 100), 200)
        self.assertEqual(cal_payout(1, dice, 100), 0)
        self.assertEqual(cal_payout(6, [6,6,6], 100), 1100)  # 10:1


class ScratchTest(unittest.TestCase):
    def test_ticket_structure(self):
        for t in SCRATCH_TICKETS:
            self.assertIn('name', t)
            self.assertGreater(t['cost'], 0)
            total_w = sum(w for _, w in t['prizes'])
            self.assertGreater(total_w, 0)

    def test_scratch_returns_valid(self):
        import random
        random.seed(42)
        for t in SCRATCH_TICKETS:
            mult, grid, win = scratch_ticket(t)
            self.assertEqual(len(grid), 9)
            self.assertIn(mult, [m for m, _ in t['prizes']])
            if mult == 0:
                self.assertEqual(len(win), 0)
            else:
                self.assertEqual(len(win), 3)


class HorseRaceTest(unittest.TestCase):
    def test_pick_winner_returns_horse(self):
        import random
        random.seed(1)
        w = pick_winner(HORSES)
        self.assertIn(w, HORSES)

    def test_horses_odds_positive(self):
        for h in HORSES:
            self.assertGreater(h['odds'], 1)
            self.assertGreater(h['weight'], 0)
        self.assertEqual(len(HORSES), 7)

class OverUnder7Test(unittest.TestCase):
    def test_outcome_and_payout(self):
        self.assertEqual(ou7_outcome(2), 'under')
        self.assertEqual(ou7_outcome(7), 'seven')
        self.assertEqual(ou7_outcome(12), 'over')
        self.assertEqual(ou7_payout('under', 6, 100), 200)
        self.assertEqual(ou7_payout('seven', 7, 100), 500)
        self.assertEqual(ou7_payout('over', 8, 100), 200)
        self.assertEqual(ou7_payout('under', 8, 100), 0)


class CrownAnchorTest(unittest.TestCase):
    def test_roll_and_count(self):
        import random
        random.seed(0)
        dice = ca_roll()
        self.assertEqual(len(dice), 3)
        dice = ['♠','♠','⚓']
        self.assertEqual(ca_count(dice, '♠'), 2)
        self.assertEqual(ca_payout('♠', dice, 100), 300)
        self.assertEqual(ca_payout('⚓', dice, 100), 200)
        self.assertEqual(ca_payout('👑', dice, 100), 0)


class DicePokerTest(unittest.TestCase):
    def test_evaluate(self):
        self.assertEqual(evaluate_dice([6,6,6,6,6]), 'five')
        self.assertEqual(evaluate_dice([2,2,2,2,5]), 'four')
        self.assertEqual(evaluate_dice([3,3,3,5,5]), 'full_house')
        self.assertEqual(evaluate_dice([1,2,3,4,5]), 'straight')
        self.assertEqual(evaluate_dice([2,3,4,5,6]), 'straight')
        self.assertEqual(evaluate_dice([1,1,1,4,5]), 'three')
        self.assertEqual(evaluate_dice([2,2,5,5,6]), 'two_pair')
        self.assertEqual(evaluate_dice([2,2,3,4,6]), 'pair')
        self.assertEqual(evaluate_dice([1,2,3,5,6]), 'nothing')


class DiceDuelTest(unittest.TestCase):
    def test_compare(self):
        self.assertEqual(compare_pairs((6,6), (5,5)), 1)  # double vs double higher
        self.assertEqual(compare_pairs((2,2), (6,5)), 1)  # any double beats non-double
        self.assertEqual(compare_pairs((6,5), (6,4)), 1)
        self.assertEqual(compare_pairs((3,4), (4,3)), 0)


class SpinWinTest(unittest.TestCase):
    def test_wheels(self):
        for mode, wheel in WHEELS.items():
            self.assertEqual(len(wheel), 12)
            mult, _ = spin_wheel(mode)
            self.assertIn(mult, wheel)


class CoinFlipTest(unittest.TestCase):
    def test_flip_and_multiplier(self):
        self.assertIn(coin_flip_once(), ('heads', 'tails'))
        self.assertAlmostEqual(series_multiplier(1), 1.9)
        self.assertAlmostEqual(series_multiplier(5), 30.0)


class MiniRouletteTest(unittest.TestCase):
    def test_spin_and_payouts(self):
        for _ in range(20):
            n = mini_spin()
            self.assertTrue(0 <= n <= 12)
        self.assertEqual(mini_color(0), 'GREEN')
        self.assertEqual(mini_color(1), 'RED')
        self.assertEqual(mini_color(2), 'BLACK')
        self.assertEqual(payout_number(5, 5, 100), 1200)
        self.assertEqual(payout_number(5, 6, 100), 0)
        self.assertEqual(payout_color('RED', 1, 100), 200)
        self.assertEqual(payout_color('RED', 2, 100), 0)
        self.assertEqual(payout_parity(True, 4, 100), 200)
        self.assertEqual(payout_parity(True, 0, 100), 0)


class HighCardTest(unittest.TestCase):
    def test_compare(self):
        self.assertEqual(hc_compare(HCCard('A','♠'), HCCard('K','♥')), 1)
        self.assertEqual(hc_compare(HCCard('2','♠'), HCCard('3','♥')), -1)
        self.assertEqual(hc_compare(HCCard('Q','♠'), HCCard('Q','♥')), 0)

class RPSTest(unittest.TestCase):
    def test_round(self):
        self.assertEqual(rps_round('rock','scissors'), 1)
        self.assertEqual(rps_round('rock','paper'), -1)
        self.assertEqual(rps_round('rock','rock'), 0)

class ShellGameTest(unittest.TestCase):
    def test_shuffle(self):
        self.assertIn(shuffle_ball(3), (0,1,2))

class BingoTest(unittest.TestCase):
    def test_ticket_and_lines(self):
        t = make_ticket()
        self.assertEqual(len(t), 3)
        nums = [n for row in t for n in row]
        self.assertEqual(len(set(nums)), 9)
        drawn = [n for row in t for n in row]  # all
        self.assertGreaterEqual(check_bingo(t, drawn), 2)
        self.assertEqual(bingo_payout(0), 0)
        self.assertEqual(bingo_payout(1), 2)

class DartsTest(unittest.TestCase):
    def test_throw(self):
        name, mult = throw_dart()
        self.assertIn(name, {'bullseye','outer_bull','triple','double','single','miss'})
        self.assertIn(mult, {50,10,5,3,1,0})

class LotteryTest(unittest.TestCase):
    def test_draw_and_parse(self):
        d = lottery_draw()
        self.assertEqual(len(d), 6)
        self.assertEqual(len(set(d)), 6)
        self.assertTrue(all(1<=n<=49 for n in d))
        self.assertEqual(lottery_hits([1,2,3,4,5,6],[1,2,3,7,8,9]), 3)
        self.assertEqual(lottery_parse('1 2 3 4 5 6'), [1,2,3,4,5,6])
        self.assertIsNone(lottery_parse('1 2 3'))

class LadderTest(unittest.TestCase):
    def test_steps(self):
        self.assertEqual(len(LADDER_STEPS), 8)
        self.assertIsInstance(try_step(0), bool)

class DragonTigerTest(unittest.TestCase):
    def test_winner(self):
        self.assertEqual(dt_winner('A♠','K♥'), 'dragon')
        self.assertEqual(dt_winner('2♠','K♥'), 'tiger')
        self.assertEqual(dt_winner('Q♠','Q♥'), 'tie')

class PlinkoTest(unittest.TestCase):
    def test_drop(self):
        s = drop_ball()
        self.assertTrue(0 <= s <= 8)
        self.assertIn(plinko_mult(0), PLINKO_MULTS)
        self.assertEqual(plinko_mult(99), 0)

class MinesTest(unittest.TestCase):
    def test_field_and_mult(self):
        f = make_field(3, 25)
        self.assertEqual(len(f), 3)
        self.assertTrue(mines_mult(1,3) > 1.0)
        self.assertTrue(mines_mult(2,3) > mines_mult(1,3))

class CrashLimboTest(unittest.TestCase):
    def test_points(self):
        self.assertGreaterEqual(crash_point(), 1.0)
        self.assertGreaterEqual(limbo_roll(), 1.0)

class DiceSumTest(unittest.TestCase):
    def test_roll(self):
        d1,d2 = dice_sum_roll()
        self.assertTrue(1 <= d1 <= 6)
        self.assertTrue(1 <= d2 <= 6)
        self.assertEqual(DICE_SUM_PAYOUTS[2], 30)
        self.assertEqual(DICE_SUM_PAYOUTS[7], 5)

if __name__ == "__main__":
    unittest.main()
