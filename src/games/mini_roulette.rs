use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct MiniRouletteGame{bet:i64,msg:String,choice:i64}
impl MiniRouletteGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Выбери число 0-12 (0 — зеро)".into(),choice:1}}}
impl GameSession for MiniRouletteGame{ fn meta(&self)->GameMeta{GameMeta{id:"mini_roulette",name:"Мини-рулетка",category:GameCategory::Wheel}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Left=>{ if self.choice>0{self.choice-=1;} }, KeyCode::Right=>{ if self.choice<12{self.choice+=1;} },
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let roll=ctx.rng.gen_range(0i64..=12); let win=roll==self.choice; let returned= if win {self.bet*12} else {0};
    if win {let _=ctx.profile.unlock("mini_roulette_hit");}
    ctx.profile.balance+=returned; let mut msg=format!("Выпало: {} | выбор {} — {}", roll, self.choice, if win{format!("Точно! +${returned}")}else{"Мимо".into()});
    let ev=ctx.profile.record("mini_roulette",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🎯 Мини-рулетка "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(format!("Выбранное число: {} (выплата x12)",self.choice)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ число 0-12 | Enter спин | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
