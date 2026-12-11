use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct SpinWinGame{bet:i64,msg:String}
impl SpinWinGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter — крутить колесо множителей".into()}}}
impl GameSession for SpinWinGame{ fn meta(&self)->GameMeta{GameMeta{id:"spin_win",name:"Spin & Win",category:GameCategory::Wheel}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let roll=ctx.rng.gen_range(0..100i32); let (mult,label) = match roll { 0..=39=>(0,"x0"), 40..=64=>(1,"x1 возврат"), 65..=84=>(2,"x2"), 85..=94=>(3,"x3"), 95..=98=>(5,"x5"), _=>(10,"x10") };
    let returned=self.bet*mult; if mult==10 {let _=ctx.profile.unlock("spin_x10");}
    ctx.profile.balance+=returned; let mut msg=format!("Колесо: {} — {}",label, if returned>0{format!("выигрыш ${returned}")}else{"проигрыш".into()});
    let ev=ctx.profile.record("spin_win",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🌀 Spin & Win "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from("Сегменты: x0(40%) x1(25%) x2(20%) x3(10%) x5(4%) x10(1%)"),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter крутить | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
