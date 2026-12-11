#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Suit { Spades, Hearts, Diamonds, Clubs }

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum Rank { Two=2, Three=3, Four=4, Five=5, Six=6, Seven=7, Eight=8, Nine=9, Ten=10, Jack=11, Queen=12, King=13, Ace=14 }

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub struct Card { pub rank: Rank, pub suit: Suit }

impl Card {
    pub fn new(rank: Rank, suit: Suit) -> Self { Self { rank, suit } }
    pub fn rank_str(&self) -> &'static str {
        match self.rank { Rank::Two=>"2",Rank::Three=>"3",Rank::Four=>"4",Rank::Five=>"5",Rank::Six=>"6",Rank::Seven=>"7",Rank::Eight=>"8",Rank::Nine=>"9",Rank::Ten=>"10",Rank::Jack=>"J",Rank::Queen=>"Q",Rank::King=>"K",Rank::Ace=>"A" }
    }
    pub fn suit_char(&self) -> char { match self.suit { Suit::Spades=>'♠', Suit::Hearts=>'♥', Suit::Diamonds=>'♦', Suit::Clubs=>'♣' } }
    pub fn is_red(&self) -> bool { matches!(self.suit, Suit::Hearts | Suit::Diamonds) }
    pub fn label(&self) -> String { format!("{}{}", self.rank_str(), self.suit_char()) }
}

pub fn standard_deck() -> Vec<Card> {
    let suits = [Suit::Spades, Suit::Hearts, Suit::Diamonds, Suit::Clubs];
    let ranks = [Rank::Two,Rank::Three,Rank::Four,Rank::Five,Rank::Six,Rank::Seven,Rank::Eight,Rank::Nine,Rank::Ten,Rank::Jack,Rank::Queen,Rank::King,Rank::Ace];
    let mut d = Vec::with_capacity(52);
    for s in suits { for r in ranks { d.push(Card::new(r,s)); } }
    d
}

pub fn rank_value_ace_low(rank: Rank) -> u8 {
    match rank { Rank::Ace=>1, Rank::Two=>2, Rank::Three=>3, Rank::Four=>4, Rank::Five=>5, Rank::Six=>6, Rank::Seven=>7, Rank::Eight=>8, Rank::Nine=>9, Rank::Ten=>10, Rank::Jack=>11, Rank::Queen=>12, Rank::King=>13 }
}
