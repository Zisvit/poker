use crossterm::event::{KeyCode, KeyEvent};
use ratatui::prelude::*;
use ratatui::widgets::{Block, Borders, Paragraph, Wrap};
use crate::core::profile::Profile;
use crate::core::rng::RngWrap;
use crate::core::wallet::{MIN_BET, deduct_bet};
use crate::games::{GameAction, GameMeta, GameCategory, PlayContext, GameSession};

const REELS: [&str;7] = ["💎","🔔","💰","⭐","🍇","🍉","🍒"];
fn win_mult(a:&str,b:&str,c:&str)->i64{
    match (a,b,c){
        ("🍒","🍒","🍒")=>5,("🍉","🍉","🍉")=>6,("🍇","🍇","🍇")=>7,("🔔","🔔","🔔")=>10,("💰","💰","💰")=>12,("⭐","⭐","⭐")=>15,("💎","💎","💎")=>20,
        _=>{
            if a==b || b==c || a==c {2} else {0}
        }
    }
}

#[derive(Clone)]
enum Phase { Bet, Result }

pub struct SlotsGame { phase: Phase, bet_per_line: i64, lines: i64, grid: [[&'static str;3];3], msg: String }
impl SlotsGame {
    pub fn new() -> Self { Self { phase: Phase::Bet, bet_per_line: MIN_BET, lines: 3, grid: [["🍒";3];3], msg: "Enter — крутить, +/- ставка, l линии (1/3/5), q меню".into() } }
    fn spin(&mut self, ctx: &mut PlayContext<'_>) {
        let total = self.bet_per_line * self.lines;
        if deduct_bet(&mut ctx.profile.balance, total).is_err() { self.msg = "Недостаточно средств".into(); return; }
        // build grid
        for col in 0..3 { let start = ctx.rng.gen_range(0usize..REELS.len()); for row in 0..3 { self.grid[row][col]=REELS[(start+row)%REELS.len()]; } }
        // evaluate lines
        let line_defs: Vec<Vec<(usize,usize)>> = match self.lines {
            1 => vec![vec![(1,0),(1,1),(1,2)]],
            3 => vec![vec![(0,0),(0,1),(0,2)], vec![(1,0),(1,1),(1,2)], vec![(2,0),(2,1),(2,2)]],
            _ => vec![vec![(0,0),(0,1),(0,2)], vec![(1,0),(1,1),(1,2)], vec![(2,0),(2,1),(2,2)], vec![(0,0),(1,1),(2,2)], vec![(2,0),(1,1),(0,2)]],
        };
        let mut win = 0i64;
        let mut hits = Vec::new();
        for (i,line) in line_defs.iter().enumerate() {
            let s = [self.grid[line[0].0][line[0].1], self.grid[line[1].0][line[1].1], self.grid[line[2].0][line[2].1]];
            let m = win_mult(s[0],s[1],s[2]);
            if m>0 { win += m*self.bet_per_line; hits.push(format!("Линия {}: {} {} {} x{}", i+1, s[0],s[1],s[2], m)); }
        }
        ctx.profile.balance += win;
        let ev = ctx.profile.record("slots", total, win);
        if win >= 20*self.bet_per_line { let _ = ctx.profile.unlock("slots_jackpot"); }
        if total >= 1000 { let _ = ctx.profile.unlock("high_roller"); }
        let mut msg = if win>0 { format!("🎉 Выигрыш ${}! (ставка ${})", win, total) } else { format!("😢 Проигрыш ${}.", total) };
        if !hits.is_empty() { msg.push_str(" | "); msg.push_str(&hits.join(", ")); }
        for m in ev.messages { msg.push_str(" | "); msg.push_str(&m); }
        self.msg = msg;
        self.phase = Phase::Result;
    }
}

impl GameSession for SlotsGame {
    fn meta(&self) -> GameMeta { GameMeta { id:"slots", name:"Слоты", category:GameCategory::Arcade } }
    fn handle_key(&mut self, key: KeyEvent, ctx: &mut PlayContext<'_>) -> GameAction {
        match key.code {
            KeyCode::Esc | KeyCode::Char('q') => return GameAction::QuitToMenu,
            KeyCode::Char('+') | KeyCode::Char('=') => { self.bet_per_line = (self.bet_per_line + 10).min(ctx.profile.balance.max(MIN_BET)); }
            KeyCode::Char('-') => { self.bet_per_line = (self.bet_per_line - 10).max(MIN_BET); }
            KeyCode::Char('l') => { self.lines = match self.lines {1=>3,3=>5,_=>1}; }
            KeyCode::Enter => { self.spin(ctx); }
            _ => {}
        }
        GameAction::None
    }
    fn render(&self, f: &mut Frame, area: Rect, profile: &Profile) {
        let block = Block::default().title(" 🎰 Слоты 3x3 ").borders(Borders::ALL);
        let inner = block.inner(area);
        f.render_widget(block, area);
        let mut lines = Vec::new();
        lines.push(Line::from(format!("Баланс: ${}   Ставка/линию: ${}   Линий: {}   Итого: ${}", profile.balance, self.bet_per_line, self.lines, self.bet_per_line*self.lines)));
        lines.push(Line::from(""));
        lines.push(Line::from("┌────┬────┬────┐"));
        for r in 0..3 {
            lines.push(Line::from(format!("│ {} │ {} │ {} │", self.grid[r][0], self.grid[r][1], self.grid[r][2])));
            if r<2 { lines.push(Line::from("├────┼────┼────┤")); }
        }
        lines.push(Line::from("└────┴────┴────┘"));
        lines.push(Line::from(""));
        lines.push(Line::from(self.msg.clone()));
        lines.push(Line::from(""));
        lines.push(Line::from("Enter крутить | +/- ставка | l линии 1/3/5 | q/Esc меню"));
        f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}), inner);
    }
}
