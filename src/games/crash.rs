use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct CrashGame{bet:i64,msg:String,cashout_x:i64}
impl CrashGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Выбери точку кэшаута и запускай ракету".into(),cashout_x:2}}}
impl GameSession for CrashGame{ fn meta(&self)->GameMeta{GameMeta{id:"crash",name:"Краш",category:GameCategory::Arcade}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Left=>{ if self.cashout_x>2{self.cashout_x-=1;} }, KeyCode::Right=>{ if self.cashout_x<100{self.cashout_x+=1;} },
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    // crash point: heavy tail
    let r = ctx.rng.gen_range(0.0f64..1.0);
    let crash = (1.0/(1.0-r)).min(100.0); let crash = (crash*100.0).floor()/100.0;
    let win = crash >= self.cashout_x as f64;
    let returned = if win { self.bet*self.cashout_x } else {0};
    if win && self.cashout_x>=10 { let _=ctx.profile.unlock("crash_moon"); }
    ctx.profile.balance+=returned; let mut msg=format!("Ракета упала на x{:.2} | цель x{} — {}", crash, self.cashout_x, if win{format!("Успел! +${returned}")}else{"Краш!".into()});
    let ev=ctx.profile.record("crash",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🚀 Краш "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(format!("Кэшаут на: x{}",self.cashout_x)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ цель | Enter запуск | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
