"""🃏 Блэкджек — дилер против игрока, сплит, удвоение, блэкджек 3:2."""

import random

from .core import (MIN_BET, a_sleep, beep, c, clear_screen, confirm, flush,
                   frame, money, phase, press_enter, read_input, read_int,
                   title)

SUITS = ['♠', '♥', '♦', '♣']
RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
RED_SUITS = {'♥', '♦'}
DECKS = 6

HIDDEN_CARD = ['┌───┐', '│▓▓▓│', '│▓▓▓│', '│▓▓▓│', '└───┘']


class Card:
    __slots__ = ('rank', 'suit')

    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

    def value(self):
        if self.rank in 'JQK':
            return 10
        if self.rank == 'A':
            return 11
        return int(self.rank)

    def __repr__(self):
        return f'{self.rank}{self.suit}'


def hand_value(cards):
    """Очки руки и признак мягкой руки (туз как 11)."""
    total = 0
    aces = 0
    for card in cards:
        if card.rank == 'A':
            aces += 1
            total += 11
        else:
            total += card.value()
    while total > 21 and aces:
        total -= 10
        aces -= 1
    return total, aces > 0


def is_blackjack(cards):
    return len(cards) == 2 and hand_value(cards)[0] == 21


def new_shoe():
    shoe = [Card(r, s) for _ in range(DECKS) for s in SUITS for r in RANKS]
    random.shuffle(shoe)
    return shoe


def card_lines(card, hidden=False, hot=False):
    if hidden:
        return HIDDEN_CARD
    color = 'RED' if card.suit in RED_SUITS else 'WHITE'
    rank = c(card.rank.ljust(2), color)
    suit = c(card.suit, color)
    lines = ['┌───┐', f'│{rank} │', f'│ {suit} │', '│   │', '└───┘']
    if hot:
        R = '\033[0m'
        REV = '\033[7m'
        lines = [REV + line + R for line in lines]
    return lines


def show_table(balance, stake, player_hands, dealer_cards, hidden=True, note='', hot=None):
    """hot — (номер руки, индекс карты) для подсветки свежей карты."""
    clear_screen()
    title('🃏  Б Л Э К Д Ж Е К', 'PURPLE')
    print(c(f"💰 Баланс: {money(balance)} | Ставка: {money(stake)}", 'GREEN'))
    print()
    if hidden:
        vis, _ = hand_value(dealer_cards[:1])
        print(c(f'🎩 Дилер (видно {vis} очков)', 'YELLOW'))
        groups = [card_lines(card) for card in dealer_cards]
        if len(dealer_cards) < 2:
            groups.append(HIDDEN_CARD)
    else:
        vis, _ = hand_value(dealer_cards)
        print(c(f'🎩 Дилер ({vis})', 'YELLOW'))
        groups = [card_lines(card) for card in dealer_cards]
    for i in range(5):
        print('   '.join(g[i] for g in groups))
    print()
    for idx, hand in enumerate(player_hands):
        total, soft = hand_value(hand)
        suffix = ' мягкая' if soft else ''
        label = f'🃏 Ваша рука {idx + 1} ({total}{suffix})'
        print(c(label, 'GREEN' if total <= 21 else 'RED'))
        groups = [card_lines(card, hot=(hot == (idx, i))) for i, card in enumerate(hand)]
        for i in range(5):
            print('   '.join(g[i] for g in groups))
    if note:
        print()
        print(c(note, 'BLUE'))


def deal_card_effect(balance, stake, player_hands, dealer, hand, note=''):
    """Выдача карты с анимацией «выхода» свжей карты."""
    hot = None
    for h_idx, h in enumerate(player_hands):
        if h is hand:
            hot = (h_idx, len(h) - 1)
    show_table(balance, stake, player_hands, dealer, note=note, hot=hot)
    a_sleep(0.22)
    show_table(balance, stake, player_hands, dealer, note=note)
    a_sleep(0.3)


def reveal_hole(balance, stake, player_hands, dealer, note='Открываем карту дилера...'):
    """Переворот закрытой карты дилера: ▓ → ▒ → ░ → лицо."""
    for _ in range(3):
        show_table(balance, stake, player_hands, dealer, note=note)
        a_sleep(0.18)
    show_table(balance, stake, player_hands, dealer, hidden=False, note=note)
    a_sleep(0.5)


def play_blackjack(profile):
    clear_screen()
    while True:
        clear_screen()
        title('🃏  Б Л Э К Д Ж Е К', 'PURPLE')
        print(c(f"💰 Баланс: {money(profile.balance)}", 'GREEN'))
        print(c(profile.stats_line('blackjack', '📊 Блэкджек'), 'GRAY'))
        print(c('Правила: дилер берёт до 17, блэкджек платит 3:2.', 'GRAY'))
        if profile.balance < MIN_BET:
            print(c('💥 Деньги закончились! Пополните баланс в меню.', 'RED'))
            press_enter()
            return
        last = profile.last_bet.get('blackjack', 0)
        default = max(MIN_BET, min(last, profile.balance)) if last else min(100, profile.balance)
        bet = read_int(f"💸 Ставка ($ {MIN_BET}-{profile.balance}, Enter = {default}): ",
                       MIN_BET, profile.balance, allow_empty=True,
                       empty_value=default)
        if bet is None:
            return
        profile.last_bet['blackjack'] = bet
        shoe = new_shoe()
        profile.balance -= bet

        player = []
        dealer = []
        phase('РАЗДАЧА КАРТ')
        for _ in range(2):
            player.append(shoe.pop())
            deal_card_effect(profile.balance, bet, [player], dealer, player, 'Ваша карта')
        dealer.append(shoe.pop())
        deal_card_effect(profile.balance, bet, [player], dealer, dealer, 'Карта дилера')
        dealer.append(shoe.pop())
        a_sleep(0.3)

        stake_total = bet
        if bet >= 1000:
            profile.unlock('high_roller')
        split = False
        if len(player) == 2 and player[0].value() == player[1].value() and profile.balance >= bet:
            phase('СПЛИТ')
            if confirm('💥 Разделить пару (сплит)?'):
                split = True
                profile.balance -= bet
                stake_total += bet

        insurance = 0
        if not split and dealer[0].rank == 'A' and profile.balance >= bet // 2:
            phase('СТРАХОВКА')
            if confirm(f'🛡 Страховка от блэкджека дилера (половина ставки: {money(bet // 2)})?'):
                insurance = bet // 2
                profile.balance -= insurance

        if split:
            hands = [[player[0]], [player[1]]]
            for hand in hands:
                hand.append(shoe.pop())
                deal_card_effect(profile.balance, stake_total, hands, dealer, hand, 'Добор карт')
        else:
            hands = [player]

        blackjacks = {i for i, hand in enumerate(hands)
                      if not split and len(hand) == 2 and is_blackjack(hand)}

        phase('ВАШ ХОД')
        for idx, hand in enumerate(hands):
            while True:
                total, _ = hand_value(hand)
                if total > 21 or total == 21:
                    break
                note = f'Рука {idx + 1} из {len(hands)}'
                can_double = not split and len(hand) == 2 and profile.balance >= bet
                prompt = '👉 [H]ит / [S]тэнд'
                if can_double:
                    prompt += ' / [D]абл'
                show_table(profile.balance, stake_total, hands, dealer, note=note)
                action = read_input(c(prompt + '  › ', 'YELLOW'))
                if action is None:
                    return
                action = action.strip().lower()
                if action in ('h', 'н', 'х'):
                    card = shoe.pop()
                    hand.append(card)
                    deal_card_effect(profile.balance, stake_total, hands, dealer, hand, 'Ваша карта')
                elif action in ('s', 'т'):
                    break
                elif action in ('d', 'д') and can_double:
                    profile.balance -= bet
                    stake_total += bet
                    card = shoe.pop()
                    hand.append(card)
                    deal_card_effect(profile.balance, stake_total, hands, dealer, hand, 'Удвоение!')
                    break
                else:
                    print(c('❌ H — взять карту, S — стоп.', 'RED'))

        dealer_total, _ = hand_value(dealer)
        any_alive = any(hand_value(h)[0] <= 21 for h in hands)
        phase('ХОД ДИЛЕРА')
        if any_alive:
            reveal_hole(profile.balance, stake_total, hands, dealer)
            while dealer_total < 17:
                dealer.append(shoe.pop())
                dealer_total, _ = hand_value(dealer)
                show_table(profile.balance, stake_total, hands, dealer, hidden=False,
                           note='Дилер берёт карту...')
                a_sleep(0.6)
        else:
            reveal_hole(profile.balance, stake_total, hands, dealer, note='Все руки перебрали.')

        dealer_blackjack = len(dealer) == 2 and hand_value(dealer)[0] == 21
        returned = insurance * 3 if (insurance and dealer_blackjack) else 0
        phase('ИТОГ РАЗДАЧИ')
        show_table(profile.balance, stake_total, hands, dealer, hidden=False)
        outcome_lines = []
        for idx, hand in enumerate(hands):
            htotal, _ = hand_value(hand)
            result = 0
            reason = ''
            if htotal > 21:
                reason = 'перебор'
            elif dealer_blackjack:
                reason = 'у дилера блэкджек'
                result = bet if idx in blackjacks else 0
            elif idx in blackjacks:
                reason = 'БЛЭКДЖЕК!'
                result = bet * 5 // 2
            elif dealer_total > 21 or htotal > dealer_total:
                reason = 'победа'
                result = bet * 2
            elif htotal == dealer_total:
                reason = 'ничья'
                result = bet
            else:
                reason = 'проигрыш'
            returned += result
            if idx in blackjacks and result > 0:
                profile.unlock('bj_natural')
            diff = result - bet
            if diff > 0:
                icon, color = '✓', 'GREEN'
            elif result == bet:
                icon, color = '🤝', 'YELLOW'
            else:
                icon, color = '✗', 'RED'
            outcome_lines.append(c(f'  {icon} Рука {idx + 1}: {reason}, {money(diff)}', color))
        if insurance:
            if dealer_blackjack:
                outcome_lines.append(c(f'  🛡 Страховка: сработала, +{money(insurance * 2)}', 'GREEN'))
            else:
                outcome_lines.append(c(f'  🛡 Страховка: дилер без блэкджека, -{money(insurance)}', 'RED'))
        profile.balance += returned
        profit = returned - stake_total - insurance
        profile.record('blackjack', stake_total + insurance, returned)
        if profit > 0:
            beep()
        outcome_lines.append('')
        outcome_lines.append(c(f'💰 Баланс: {money(profile.balance)}', 'BLUE'))
        outcome_lines.append(c(f'📈 Итог раздачи: {money(profit)}', 'GREEN' if profit >= 0 else 'RED', ))
        for line in frame(outcome_lines, title='│  🃏 БЛЭКДЖЕК  │', color='WHITE', width=44):
            print(line)
        again = read_input(c('\nEnter — новая раздача, M — в меню: ', 'GREEN'))
        if again is None or again.strip().lower() == 'm':
            return