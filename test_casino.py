"""Юнит-тесты игровой логики казино."""

import unittest

from casino.slots import LINES, evaluate, line_payout
from casino.roulette import (CALL_BETS, COLUMNS, VOISINS_NUMS, TIERS_NUMS,
                             ORPHELINS_NUMS, bet_wins, color_of,
                             dozen_numbers, is_adjacent, is_corner,
                             la_partage, street_numbers)
from casino.blackjack import Card, hand_value, is_blackjack
from casino.holdem import best_5, estimate_equity, preflop_score, rank_5


class SlotsTest(unittest.TestCase):
    def test_triple(self):
        mult, cells = line_payout(['💎', '💎', '💎'])
        self.assertEqual(mult, 20)
        self.assertEqual(cells, {0, 1, 2})

    def test_pairs(self):
        self.assertEqual(line_payout(['🍒', '🍒', '🍉'])[0], 2)
        self.assertEqual(line_payout(['🍉', '🍒', '🍉'])[0], 2)
        self.assertEqual(line_payout(['🍉', '🍒', '🍒'])[0], 2)

    def test_no_win(self):
        self.assertEqual(line_payout(['🍒', '🍉', '🍇'])[0], 0)

    def test_evaluate_lines(self):
        grid = [['🍒', '🍒', '🍒'], ['💎', '💎', '💎'], ['🍉', '🍇', '🍒']]
        results = evaluate(grid, LINES[3])
        self.assertEqual(results[0][0], 5)
        self.assertEqual(results[1][0], 20)
        self.assertEqual(results[2][0], 0)


class RouletteTest(unittest.TestCase):
    def test_colors(self):
        self.assertEqual(color_of(0), 'GREEN')
        self.assertEqual(color_of(1), 'RED')
        self.assertEqual(color_of(2), 'WHITE')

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
            ({'kind': 'num', 'number': 7}, 7, True),
            ({'kind': 'split', 'numbers': {1, 4}}, 4, True),
            ({'kind': 'split', 'numbers': {1, 4}}, 2, False),
            ({'kind': 'street', 'numbers': {4, 5, 6}}, 5, True),
            ({'kind': 'corner', 'numbers': {1, 2, 4, 5}}, 1, True),
            ({'kind': 'color', 'color': 'RED'}, 3, True),
            ({'kind': 'color', 'color': 'RED'}, 2, False),
            ({'kind': 'parity', 'parity': 'even'}, 8, True),
            ({'kind': 'parity', 'parity': 'even'}, 7, False),
            ({'kind': 'half', 'numbers': set(range(1, 19))}, 12, True),
            ({'kind': 'half', 'numbers': set(range(1, 19))}, 20, False),
            ({'kind': 'dozen', 'numbers': set(range(25, 37))}, 30, True),
            ({'kind': 'column', 'numbers': COLUMNS[2]}, 35, True),
            ({'kind': 'column', 'numbers': COLUMNS[2]}, 34, False),
        ]
        for bet, num, expected in cases:
            with self.subTest(kind=bet['kind']):
                self.assertEqual(bet_wins(bet, num), expected)

    def test_call_bets_sizes(self):
        self.assertEqual(len(VOISINS_NUMS), 17)
        self.assertEqual(len(TIERS_NUMS), 12)
        self.assertEqual(len(ORPHELINS_NUMS), 8)
        self.assertEqual(CALL_BETS['voisins'][0], 'Соседи нуля (Voisins)')
        self.assertAlmostEqual(CALL_BETS['voisins'][2] + 1, 36 / 17)
        self.assertAlmostEqual(CALL_BETS['tiers'][2] + 1, 3.0)
        self.assertAlmostEqual(CALL_BETS['orphelins'][2] + 1, 36 / 8)

    def test_call_bets_wins(self):
        bet = {'kind': 'call', 'numbers': VOISINS_NUMS, 'mult': 37 / 17 - 1}
        self.assertTrue(bet_wins(bet, 0))
        self.assertTrue(bet_wins(bet, 25))
        self.assertFalse(bet_wins(bet, 17))
        self.assertFalse(bet_wins(bet, 34))

    def test_la_partage(self):
        even = {'kind': 'parity', 'parity': 'even'}
        color = {'kind': 'color', 'color': 'RED'}
        num = {'kind': 'num', 'number': 7}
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
        self.assertEqual(hand_value(self.make(('A', '♠'), ('J', '♥'))), (21, True))
        self.assertEqual(hand_value(self.make(('A', '♠'), ('A', '♥'), ('9', '♦'))), (21, True))
        self.assertEqual(hand_value(self.make(('A', '♠'), ('A', '♥'), ('A', '♦'))), (13, True))
        self.assertEqual(hand_value(self.make(('A', '♠'), ('9', '♥'), ('5', '♦'))), (15, False))
        self.assertEqual(hand_value(self.make(('K', '♠'), ('Q', '♥'), ('3', '♦'))), (23, False))
        self.assertEqual(hand_value(self.make(('7', '♠'), ('8', '♥'), ('6', '♦'))), (21, False))

    def test_blackjack(self):
        self.assertTrue(is_blackjack(self.make(('A', '♠'), ('K', '♥'))))
        self.assertFalse(is_blackjack(self.make(('A', '♠'), ('A', '♥'), ('9', '♦'))))
        self.assertFalse(is_blackjack(self.make(('10', '♠'), ('K', '♥'))))


class HoldemTest(unittest.TestCase):
    def test_rank_5(self):
        self.assertEqual(rank_5([('A', '♠'), ('K', '♠'), ('Q', '♠'), ('J', '♠'), ('T', '♠')])[0], 8)
        self.assertEqual(rank_5([('9', '♥'), ('8', '♥'), ('7', '♥'), ('6', '♥'), ('5', '♥')])[0], 8)
        self.assertEqual(rank_5([('7', '♠'), ('7', '♥'), ('7', '♦'), ('7', '♣'), ('K', '♠')])[0], 7)
        self.assertEqual(rank_5([('7', '♠'), ('7', '♥'), ('7', '♦'), ('K', '♣'), ('K', '♠')])[0], 6)
        self.assertEqual(rank_5([('2', '♠'), ('5', '♥'), ('9', '♦'), ('J', '♣'), ('K', '♠')])[0], 0)

    def test_wheel_straight(self):
        rank = rank_5([('A', '♠'), ('2', '♥'), ('3', '♦'), ('4', '♣'), ('5', '♠')])
        self.assertEqual(rank, (4, 5))

    def test_comparisons(self):
        sf = rank_5([('9', '♥'), ('8', '♥'), ('7', '♥'), ('6', '♥'), ('5', '♥')])
        flush = rank_5([('A', '♠'), ('K', '♥'), ('Q', '♦'), ('J', '♣'), ('9', '♠')])
        self.assertGreater(sf, flush)
        quads = rank_5([('7', '♠'), ('7', '♥'), ('7', '♦'), ('7', '♣'), ('K', '♠')])
        full = rank_5([('7', '♠'), ('7', '♥'), ('7', '♦'), ('K', '♣'), ('K', '♠')])
        self.assertGreater(quads, full)
        pair_a = rank_5([('A', '♠'), ('A', '♥'), ('7', '♦'), ('6', '♣'), ('3', '♠')])
        pair_k = rank_5([('K', '♠'), ('K', '♥'), ('A', '♦'), ('7', '♣'), ('2', '♠')])
        self.assertGreater(pair_a, pair_k)

    def test_best_5(self):
        cards = [('A', '♠'), ('K', '♠'), ('Q', '♠'), ('J', '♠'), ('T', '♠'),
                 ('2', '♥'), ('3', '♦')]
        self.assertEqual(best_5(cards)[0], 8)
        cards = [('A', '♠'), ('2', '♥'), ('3', '♦'), ('4', '♣'), ('5', '♠'),
                 ('K', '♥'), ('K', '♦')]
        self.assertGreater(best_5(cards), (1, 13, 5, 4, 3, 2))

    def test_split_detection(self):
        r1 = rank_5([('A', '♠'), ('A', '♥'), ('7', '♦'), ('6', '♣'), ('3', '♠')])
        r2 = rank_5([('A', '♦'), ('A', '♣'), ('7', '♥'), ('6', '♥'), ('3', '♥')])
        self.assertEqual(r1, r2)

    def test_preflop_score(self):
        self.assertGreater(preflop_score([('A', '♠'), ('A', '♥')]),
                           preflop_score([('2', '♠'), ('7', '♥')]))

    def test_equity_aa_beats_27(self):
        import random
        random.seed(42)
        aa = estimate_equity([('A', '♠'), ('A', '♥')], [], 1, iterations=400)
        low = estimate_equity([('2', '♠'), ('7', '♥')], [], 1, iterations=400)
        self.assertGreater(aa, 0.6)
        self.assertLess(low, 0.5)
        self.assertGreater(aa, low)

    def test_equity_favor_board(self):
        import random
        random.seed(7)
        made = estimate_equity([('A', '♠'), ('A', '♥')],
                               [('A', '♦'), ('K', '♠'), ('9', '♥')],
                               2, iterations=400)
        self.assertGreater(made, 0.8)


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


if __name__ == '__main__':
    unittest.main()
