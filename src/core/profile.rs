use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use crate::core::achievements;
use crate::core::challenges::{self, ChallengesState};
use crate::core::wallet::START_BALANCE;

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct GameStat {
    pub plays: i64,
    pub wins: i64,
    pub profit: i64,
    #[serde(default)]
    pub best: i64,
}

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct SessionStat { pub plays: i64, pub wins: i64, pub profit: i64 }

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct DailyGameStat { pub plays: i64, pub wins: i64, pub best: i64 }

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BoardEntry { pub game: String, pub profit: i64, pub date: String }

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Profile {
    pub schema_version: u32,
    pub balance: i64,
    pub stats: HashMap<String, GameStat>,
    pub biggest: i64,
    pub achievements: Vec<String>,
    pub history: Vec<i64>,
    pub sessions: HashMap<String, SessionStat>,
    pub board: Vec<BoardEntry>,
    pub daily: HashMap<String, HashMap<String, DailyGameStat>>,
    pub last_bet: HashMap<String, i64>,
    pub challenges: ChallengesState,
}

impl Default for Profile {
    fn default() -> Self {
        Self {
            schema_version: 2,
            balance: START_BALANCE,
            stats: HashMap::new(),
            biggest: 0,
            achievements: Vec::new(),
            history: Vec::new(),
            sessions: HashMap::new(),
            board: Vec::new(),
            daily: HashMap::new(),
            last_bet: HashMap::new(),
            challenges: ChallengesState::default(),
        }
    }
}

#[derive(Debug, Clone)]
pub struct RecordEvent { pub messages: Vec<String> }

impl Profile {
    pub fn new() -> Self {
        let mut p = Self::default();
        p.ensure_challenges(today().as_str());
        p
    }

    pub fn stat_mut(&mut self, game: &str) -> &mut GameStat {
        self.stats.entry(game.to_string()).or_default()
    }
    pub fn stat(&self, game: &str) -> GameStat { self.stats.get(game).cloned().unwrap_or_default() }

    pub fn ensure_challenges(&mut self, day: &str) {
        if self.challenges.date != day || self.challenges.items.is_empty() {
            self.challenges = challenges::generate_challenges(day);
        }
    }

    pub fn record(&mut self, game: &str, bet: i64, returned: i64) -> RecordEvent {
        let day = today();
        self.ensure_challenges(&day);
        let profit = returned - bet;
        let s = self.stat_mut(game);
        s.plays += 1;
        if profit > 0 { s.wins += 1; }
        s.profit += profit;
        if profit > s.best { s.best = profit; }
        self.biggest = self.biggest.max(returned);
        self.balance += 0; // balance already updated by game flow; we track history
        self.history.push(self.balance);
        if self.history.len() > 100 { let drain = self.history.len()-100; self.history.drain(0..drain); }
        let sess = self.sessions.entry(day.clone()).or_default();
        sess.plays += 1; if profit > 0 { sess.wins += 1; } sess.profit += profit;
        let day_map = self.daily.entry(day.clone()).or_default();
        let dg = day_map.entry(game.to_string()).or_default();
        dg.plays += 1; if profit > 0 { dg.wins += 1; } dg.best = dg.best.max(profit);
        if profit > 0 {
            self.board.push(BoardEntry { game: game.to_string(), profit, date: day.clone() });
            self.board.sort_by(|a,b| b.profit.cmp(&a.profit));
            self.board.truncate(10);
        }
        let mut messages = Vec::new();
        if self.stat(game).wins > 0 { if self.unlock("first_win") { messages.push(unlock_msg("first_win")); } }
        if self.balance >= 5000 { if self.unlock("rich") { messages.push(unlock_msg("rich")); } }
        // challenge checks
        let mut rewards = 0i64;
        let mut completed: Vec<usize> = Vec::new();
        for (idx, item) in self.challenges.items.iter().enumerate() {
            if item.done { continue; }
            if challenge_done(item, self, &day) { completed.push(idx); }
        }
        for idx in completed {
            if let Some(item) = self.challenges.items.get_mut(idx) {
                item.done = true;
                rewards += item.reward;
                messages.push(format!("🎯 Задание выполнено: {} — награда +${}!", challenges::challenge_desc(item), item.reward));
            }
        }
        if rewards > 0 { self.balance += rewards; self.history.push(self.balance); if self.history.len()>100 { let d=self.history.len()-100; self.history.drain(0..d);} }
        RecordEvent { messages }
    }

    pub fn unlock(&mut self, id: &str) -> bool {
        if achievements::find(id).is_none() { return false; }
        if self.achievements.iter().any(|a| a==id) { return false; }
        self.achievements.push(id.to_string());
        true
    }

    pub fn has_achievement(&self, id: &str) -> bool { self.achievements.iter().any(|a| a==id) }
}

fn unlock_msg(id: &str) -> String {
    if let Some(a) = achievements::find(id) { format!("🏆 Новое достижение: {} — {}", a.name, a.desc) } else { format!("🏆 Достижение: {}", id) }
}

fn challenge_done(item: &challenges::ChallengeItem, profile: &Profile, day: &str) -> bool {
    match item.kind.as_str() {
        "profit" => profile.sessions.get(day).map(|s| s.profit).unwrap_or(0) >= item.target,
        "plays" => {
            let g = item.game.as_deref().unwrap_or("");
            profile.daily.get(day).and_then(|m| m.get(g)).map(|s| s.plays).unwrap_or(0) >= item.target
        }
        "wins" => {
            let g = item.game.as_deref().unwrap_or("");
            profile.daily.get(day).and_then(|m| m.get(g)).map(|s| s.wins).unwrap_or(0) >= item.target
        }
        "best" => {
            let g = item.game.as_deref().unwrap_or("");
            profile.daily.get(day).and_then(|m| m.get(g)).map(|s| s.best).unwrap_or(0) >= item.target
        }
        _ => false,
    }
}

pub fn today() -> String {
    // simple local date without chrono dependency complications
    let now = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap_or_default().as_secs() as i64;
    // UTC date is fine for a game
    let days = now / 86400;
    // civil date from days since epoch (algorithm)
    civil_date(days)
}

fn civil_date(days_since_epoch: i64) -> String {
    // Howard Hinnant civil_from_days
    let z = days_since_epoch + 719468;
    let era = if z >= 0 { z } else { z - 146096 } / 146097;
    let doe = (z - era * 146097) as u64;
    let yoe = (doe - doe/1460 + doe/36524 - doe/146096) / 365;
    let y = (yoe as i64) + era * 400;
    let doy = doe - (365*yoe + yoe/4 - yoe/100);
    let mp = (5*doy + 2)/153;
    let d = doy - (153*mp+2)/5 + 1;
    let m = if mp < 10 { mp+3 } else { mp-9 };
    let year = y + if m <= 2 { 1 } else { 0 };
    format!("{:04}-{:02}-{:02}", year, m, d)
}
