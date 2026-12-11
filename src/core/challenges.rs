use rand::seq::SliceRandom;
use rand::rngs::StdRng;
use rand::SeedableRng;
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ChallengeItem {
    pub game: Option<String>,
    pub kind: String,
    pub target: i64,
    pub reward: i64,
    pub done: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct ChallengesState {
    pub date: String,
    pub items: Vec<ChallengeItem>,
}

pub fn rus_plural(n: i64, one: &str, few: &str, many: &str) -> &'static str {
    let n = (n.abs() % 100) as i64;
    if (11..=19).contains(&n) { return Box::leak(many.to_string().into_boxed_str()); }
    match n % 10 { 1 => Box::leak(one.to_string().into_boxed_str()), 2|3|4 => Box::leak(few.to_string().into_boxed_str()), _ => Box::leak(many.to_string().into_boxed_str()) }
}

// simple non-leaky version
pub fn rus_plural_s(n: i64, one: &'static str, few: &'static str, many: &'static str) -> &'static str {
    let n = n.abs() % 100;
    if (11..=19).contains(&n) { return many; }
    match n % 10 { 1 => one, 2|3|4 => few, _ => many }
}

pub fn game_place(game: Option<&str>) -> &'static str {
    match game.unwrap_or("") {
        "slots"=>"в СЛОТАХ","roulette"=>"в РУЛЕТКЕ","craps"=>"в КРЭПСЕ","blackjack"=>"в БЛЭКДЖЕКЕ","holdem"=>"в ХОЛДЕМЕ","tournament"=>"в ТУРНИРЕ","baccarat"=>"в БАККАРЕ","video_poker"=>"в ВИДЕО-ПОКЕРЕ","keno"=>"в КЕНО","sicbo"=>"в СИК БО","war"=>"в КАЗИНО ВОЙНЕ","hilo"=>"в ХАЙ-ЛОУ","three_card_poker"=>"в 3-КАРТОЧНОМ ПОКЕРЕ","red_dog"=>"в РЕД ДОГ","money_wheel"=>"на КОЛЕСЕ ФОРТУНЫ","chuck_a_luck"=>"в ЧАК-А-ЛАК","scratch"=>"в СКРЕТЧ-КАРТАХ","horse_race"=>"на СКАЧКАХ","over_under_7"=>"в БОЛЬШЕ/МЕНЬШЕ 7","crown_anchor"=>"в КОРОНКЕ И ЯКОРЕ","dice_poker"=>"в ПОКЕРЕ НА КОСТЯХ","dice_duel"=>"в ДУЭЛИ КОСТЕЙ","spin_win"=>"в SPIN & WIN","coin_flip"=>"в КОИН-ФЛИПЕ","mini_roulette"=>"в МИНИ-РУЛЕТКЕ","high_card"=>"в ВЫСШЕЙ КАРТЕ","rps"=>"в КАМЕНЬ-НОЖНИЦЫ-БУМАГА","shell_game"=>"в НАПЁРСТКАХ","bingo"=>"в БИНГО","darts"=>"в ДАРТСЕ","lottery"=>"в ЛОТЕРЕЕ","ladder"=>"в ЛЕСТНИЦЕ","dragon_tiger"=>"в ДРАКОН ПРОТИВ ТИГРА","plinko"=>"в ПЛИНКО","mines"=>"в МИНАХ","crash"=>"в КРАШЕ","limbo"=>"в ЛИМБО","dice_sum"=>"в СУММЕ КОСТЕЙ", _=>""
    }
}

pub fn challenge_desc(item: &ChallengeItem) -> String {
    let place = game_place(item.game.as_deref());
    match item.kind.as_str() {
        "plays" => format!("Сыграйте {} {} {}", item.target, rus_plural_s(item.target, "партию", "партии", "партий"), place),
        "wins" => format!("Выиграйте {} {} {}", item.target, rus_plural_s(item.target, "партию", "партии", "партий"), place),
        "best" => format!("Выиграйте ${} за одну партию {}", item.target, place),
        "profit" => format!("Достигните прибыли ${} за день", item.target),
        _ => "Задание".to_string(),
    }
}

struct PoolEntry(&'static str, &'static str, i64, i64); // game "" = none, kind, target, reward

const POOL: &[PoolEntry] = &[
    PoolEntry("slots","plays",3,200),PoolEntry("slots","wins",1,300),
    PoolEntry("roulette","plays",3,200),PoolEntry("roulette","wins",1,300),PoolEntry("roulette","best",200,400),
    PoolEntry("craps","plays",3,200),PoolEntry("craps","wins",1,300),
    PoolEntry("blackjack","plays",3,200),PoolEntry("blackjack","wins",1,350),
    PoolEntry("holdem","plays",1,300),PoolEntry("holdem","wins",1,500),PoolEntry("holdem","best",400,500),
    PoolEntry("tournament","plays",1,400),
    PoolEntry("baccarat","plays",3,200),PoolEntry("baccarat","wins",1,300),
    PoolEntry("video_poker","plays",2,250),PoolEntry("video_poker","best",300,450),
    PoolEntry("keno","plays",3,200),PoolEntry("keno","best",400,500),
    PoolEntry("sicbo","plays",3,200),PoolEntry("sicbo","wins",1,300),
    PoolEntry("war","plays",3,200),PoolEntry("war","wins",2,250),
    PoolEntry("hilo","plays",2,200),PoolEntry("hilo","best",300,450),
    PoolEntry("three_card_poker","plays",2,250),PoolEntry("three_card_poker","wins",1,350),
    PoolEntry("red_dog","plays",3,200),PoolEntry("red_dog","wins",1,300),
    PoolEntry("money_wheel","plays",3,200),PoolEntry("money_wheel","best",300,450),
    PoolEntry("chuck_a_luck","plays",3,200),PoolEntry("chuck_a_luck","wins",1,300),
    PoolEntry("scratch","plays",3,200),PoolEntry("scratch","best",300,450),
    PoolEntry("horse_race","plays",2,250),PoolEntry("horse_race","wins",1,350),
    PoolEntry("over_under_7","plays",3,200),PoolEntry("over_under_7","wins",2,250),
    PoolEntry("crown_anchor","plays",3,200),PoolEntry("crown_anchor","wins",1,300),
    PoolEntry("dice_poker","plays",2,250),PoolEntry("dice_poker","best",300,450),
    PoolEntry("dice_duel","plays",3,200),PoolEntry("dice_duel","wins",2,250),
    PoolEntry("spin_win","plays",3,200),PoolEntry("spin_win","best",300,450),
    PoolEntry("coin_flip","plays",3,200),PoolEntry("coin_flip","best",300,450),
    PoolEntry("mini_roulette","plays",3,200),PoolEntry("mini_roulette","wins",1,300),
    PoolEntry("high_card","plays",3,200),PoolEntry("high_card","wins",2,250),
    PoolEntry("rps","plays",3,200),PoolEntry("rps","wins",2,250),
    PoolEntry("shell_game","plays",3,200),PoolEntry("shell_game","wins",2,250),
    PoolEntry("bingo","plays",2,250),PoolEntry("bingo","wins",1,350),
    PoolEntry("darts","plays",3,200),PoolEntry("darts","best",300,450),
    PoolEntry("lottery","plays",2,200),PoolEntry("lottery","best",500,600),
    PoolEntry("ladder","plays",2,250),PoolEntry("ladder","best",400,500),
    PoolEntry("dragon_tiger","plays",3,200),
    PoolEntry("plinko","plays",3,200),
    PoolEntry("mines","wins",2,300),
    PoolEntry("crash","best",500,500),
    PoolEntry("limbo","plays",3,200),
    PoolEntry("dice_sum","plays",3,200),
    PoolEntry("","profit",250,400),
];

pub fn generate_challenges(day: &str) -> ChallengesState {
    // deterministic-ish by day seed for stability? Python used random.sample; we'll use day hash seed.
    let mut seed: u64 = 0;
    for b in day.bytes() { seed = seed.wrapping_mul(131).wrapping_add(b as u64); }
    let mut rng = StdRng::seed_from_u64(seed);
    let mut indices: Vec<usize> = (0..POOL.len()).collect();
    indices.shuffle(&mut rng);
    let items = indices.into_iter().take(3).map(|i| {
        let p = &POOL[i];
        ChallengeItem { game: if p.0.is_empty(){None}else{Some(p.0.to_string())}, kind: p.1.to_string(), target: p.2, reward: p.3, done: false }
    }).collect();
    ChallengesState { date: day.to_string(), items }
}
