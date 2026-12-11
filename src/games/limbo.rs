use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct LimboGame{bet:i64,msg:String,target_x:i64}
impl LimboGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Выбери цель x и нажми Enter".into(),target_x:2}}}
impl GameSession for LimboGame{ fn meta(&self)->GameMeta{GameMeta{id:"limbo",name:"Лимбо",category:GameCategory::Arcade}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Left=>{ if self.target_x>2{self.target_x-=1;} }, KeyCode::Right=>{ if self.target_x<100{self.target_x+=1;} },
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let roll = 1.0 + (ctx.rng.gen_range(0.0f64..1.0) * 100.0); let roll_x = (roll*100.0).floor()/100.0; // 1..101
    let win = roll_x >= self.target_x as f64; let returned = if win { self.bet*self.target_x } else {0};
    if win && self.target_x>=10 { let _=ctx.profile.unlock("limbo_hit"); }
    ctx.profile.balance+=returned; let mut msg=format!("Выпало x{:.2} | цель x{} — {}", roll_x, self.target_x, if win{format!("Выигрыш ${returned}")}else{"Проигрыш".into()});
    let ev=ctx.profile.record("limbo",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🎯 Лимбо "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(format!("Цель: x{}",self.target_x)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ цель | Enter играть | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
