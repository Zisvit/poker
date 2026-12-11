pub mod slots;
pub mod roulette;
pub mod blackjack;
pub mod holdem;
pub mod craps;
pub mod baccarat;
pub mod video_poker;
pub mod keno;
pub mod sicbo;
pub mod war;
pub mod hilo;
pub mod three_card_poker;
pub mod red_dog;
pub mod money_wheel;
pub mod chuck_a_luck;
pub mod scratch;
pub mod horse_race;
pub mod over_under_7;
pub mod crown_anchor;
pub mod dice_poker;
pub mod dice_duel;
pub mod spin_win;
pub mod coin_flip;
pub mod mini_roulette;
pub mod high_card;
pub mod rps;
pub mod shell_game;
pub mod bingo;
pub mod darts;
pub mod lottery;
pub mod ladder;
pub mod dragon_tiger;
pub mod plinko;
pub mod mines;
pub mod crash;
pub mod limbo;
pub mod dice_sum;

use crossterm::event::KeyEvent;
use ratatui::Frame;
use ratatui::layout::Rect;
use crate::core::profile::Profile;
use crate::core::rng::RngWrap;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum GameCategory { Cards, Dice, Wheel, Quick, Arcade }

impl GameCategory {
    pub fn name(&self) -> &'static str {
        match self { GameCategory::Cards=>"Карты", GameCategory::Dice=>"Кости/Колёса", GameCategory::Wheel=>"Колёса/Шанс", GameCategory::Quick=>"Быстрые", GameCategory::Arcade=>"Аркады" }
    }
}

#[derive(Debug, Clone, Copy)]
pub struct GameMeta {
    pub id: &'static str,
    pub name: &'static str,
    pub category: GameCategory,
}

pub fn all_games() -> Vec<GameMeta> {
    vec![
        GameMeta { id:"slots", name:"Слоты", category:GameCategory::Arcade },
        GameMeta { id:"roulette", name:"Рулетка", category:GameCategory::Wheel },
        GameMeta { id:"blackjack", name:"Блэкджек", category:GameCategory::Cards },
        GameMeta { id:"holdem", name:"Холдем", category:GameCategory::Cards },
        GameMeta { id:"craps", name:"Крэпс", category:GameCategory::Dice },
        GameMeta { id:"baccarat", name:"Баккара", category:GameCategory::Cards },
        GameMeta { id:"video_poker", name:"Видео-покер", category:GameCategory::Cards },
        GameMeta { id:"keno", name:"Кено", category:GameCategory::Arcade },
        GameMeta { id:"sicbo", name:"Сик Бо", category:GameCategory::Dice },
        GameMeta { id:"war", name:"Казино Война", category:GameCategory::Cards },
        GameMeta { id:"hilo", name:"Хай-Лоу", category:GameCategory::Cards },
        GameMeta { id:"three_card_poker", name:"3-карточный покер", category:GameCategory::Cards },
        GameMeta { id:"red_dog", name:"Ред Дог", category:GameCategory::Cards },
        GameMeta { id:"money_wheel", name:"Колесо фортуны", category:GameCategory::Wheel },
        GameMeta { id:"chuck_a_luck", name:"Чак-а-лак", category:GameCategory::Dice },
        GameMeta { id:"scratch", name:"Скретч-карты", category:GameCategory::Quick },
        GameMeta { id:"horse_race", name:"Скачки", category:GameCategory::Arcade },
        GameMeta { id:"over_under_7", name:"Больше/Меньше 7", category:GameCategory::Dice },
        GameMeta { id:"crown_anchor", name:"Коронка и Якорь", category:GameCategory::Dice },
        GameMeta { id:"dice_poker", name:"Покер на костях", category:GameCategory::Dice },
        GameMeta { id:"dice_duel", name:"Дуэль костей", category:GameCategory::Dice },
        GameMeta { id:"spin_win", name:"Spin & Win", category:GameCategory::Wheel },
        GameMeta { id:"coin_flip", name:"Коин-флип", category:GameCategory::Quick },
        GameMeta { id:"mini_roulette", name:"Мини-рулетка", category:GameCategory::Wheel },
        GameMeta { id:"high_card", name:"Высшая карта", category:GameCategory::Cards },
        GameMeta { id:"rps", name:"КНБ", category:GameCategory::Quick },
        GameMeta { id:"shell_game", name:"Напёрстки", category:GameCategory::Quick },
        GameMeta { id:"bingo", name:"Бинго", category:GameCategory::Arcade },
        GameMeta { id:"darts", name:"Дартс", category:GameCategory::Arcade },
        GameMeta { id:"lottery", name:"Лотерея 6/49", category:GameCategory::Arcade },
        GameMeta { id:"ladder", name:"Лестница", category:GameCategory::Arcade },
        GameMeta { id:"dragon_tiger", name:"Dragon Tiger", category:GameCategory::Cards },
        GameMeta { id:"plinko", name:"Плинко", category:GameCategory::Arcade },
        GameMeta { id:"mines", name:"Мины", category:GameCategory::Arcade },
        GameMeta { id:"crash", name:"Краш", category:GameCategory::Arcade },
        GameMeta { id:"limbo", name:"Лимбо", category:GameCategory::Arcade },
        GameMeta { id:"dice_sum", name:"Сумма костей", category:GameCategory::Dice },
    ]
}

pub struct PlayContext<'a> {
    pub profile: &'a mut Profile,
    pub rng: &'a mut RngWrap,
}

pub trait GameSession {
    fn meta(&self) -> GameMeta;
    fn handle_key(&mut self, key: KeyEvent, ctx: &mut PlayContext<'_>) -> GameAction;
    fn render(&self, f: &mut Frame, area: Rect, profile: &Profile);
}

#[derive(Debug, Clone)]
pub enum GameAction { None, QuitToMenu, Message(String) }

pub fn create_session(id: &str) -> Box<dyn GameSession> {
    match id {
        "slots" => Box::new(slots::SlotsGame::new()),
        "roulette" => Box::new(roulette::RouletteGame::new()),
        "blackjack" => Box::new(blackjack::BlackjackGame::new()),
        "holdem" => Box::new(holdem::HoldemGame::new()),
        "craps" => Box::new(craps::CrapsGame::new()),
        "baccarat" => Box::new(baccarat::BaccaratGame::new()),
        "video_poker" => Box::new(video_poker::VideoPokerGame::new()),
        "keno" => Box::new(keno::KenoGame::new()),
        "sicbo" => Box::new(sicbo::SicBoGame::new()),
        "war" => Box::new(war::WarGame::new()),
        "hilo" => Box::new(hilo::HiLoGame::new()),
        "three_card_poker" => Box::new(three_card_poker::ThreeCardPokerGame::new()),
        "red_dog" => Box::new(red_dog::RedDogGame::new()),
        "money_wheel" => Box::new(money_wheel::MoneyWheelGame::new()),
        "chuck_a_luck" => Box::new(chuck_a_luck::ChuckALuckGame::new()),
        "scratch" => Box::new(scratch::ScratchGame::new()),
        "horse_race" => Box::new(horse_race::HorseRaceGame::new()),
        "over_under_7" => Box::new(over_under_7::OverUnder7Game::new()),
        "crown_anchor" => Box::new(crown_anchor::CrownAnchorGame::new()),
        "dice_poker" => Box::new(dice_poker::DicePokerGame::new()),
        "dice_duel" => Box::new(dice_duel::DiceDuelGame::new()),
        "spin_win" => Box::new(spin_win::SpinWinGame::new()),
        "coin_flip" => Box::new(coin_flip::CoinFlipGame::new()),
        "mini_roulette" => Box::new(mini_roulette::MiniRouletteGame::new()),
        "high_card" => Box::new(high_card::HighCardGame::new()),
        "rps" => Box::new(rps::RpsGame::new()),
        "shell_game" => Box::new(shell_game::ShellGame::new()),
        "bingo" => Box::new(bingo::BingoGame::new()),
        "darts" => Box::new(darts::DartsGame::new()),
        "lottery" => Box::new(lottery::LotteryGame::new()),
        "ladder" => Box::new(ladder::LadderGame::new()),
        "dragon_tiger" => Box::new(dragon_tiger::DragonTigerGame::new()),
        "plinko" => Box::new(plinko::PlinkoGame::new()),
        "mines" => Box::new(mines::MinesGame::new()),
        "crash" => Box::new(crash::CrashGame::new()),
        "limbo" => Box::new(limbo::LimboGame::new()),
        "dice_sum" => Box::new(dice_sum::DiceSumGame::new()),
        _ => Box::new(slots::SlotsGame::new()),
    }
}
