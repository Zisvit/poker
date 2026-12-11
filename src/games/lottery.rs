use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct LotteryGame{bet:i64,msg:String}
impl LotteryGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter — купить билет 6/49".into()}}}
impl GameSession for LotteryGame{ fn meta(&self)->GameMeta{GameMeta{id:"lottery",name:"Лотерея 6/49",category:GameCategory::Arcade}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let mut pool:Vec<i32>=(1..=49).collect(); ctx.rng.shuffle(&mut pool); let ticket:Vec<i32>=pool[0..6].to_vec(); let draw:Vec<i32>=pool[6..12].to_vec();
    let hits = ticket.iter().filter(|n| draw.contains(n)).count() as i64;
    let mult = match hits {6=>5000,5=>200,4=>20,3=>3,_=>0}; let returned=self.bet*mult; if hits==6 {let _=ctx.profile.unlock("lottery_jackpot");}
    ctx.profile.balance+=returned; let mut msg=format!("Совпадений: {} — {}",hits, if returned>0{format!("выигрыш ${returned}")}else{"без выигрыша".into()});
    let ev=ctx.profile.record("lottery",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🍀 Лотерея 6/49 "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from("Совпадения: 3=x3 4=x20 5=x200 6=x5000"),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter розыгрыш | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
