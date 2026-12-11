use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
fn rv(v:u8)->String{match v{11=>"J".into(),12=>"Q".into(),13=>"K".into(),14=>"A".into(),_=>v.to_string()}}
pub struct RedDogGame{bet:i64,msg:String}
impl RedDogGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Red Dog: две карты, третья должна попасть в спред".into()}}}
impl GameSession for RedDogGame{ fn meta(&self)->GameMeta{GameMeta{id:"red_dog",name:"Ред Дог",category:GameCategory::Cards}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let a=ctx.rng.gen_range(2u8..=14); let b=ctx.rng.gen_range(2u8..=14); let (lo,hi)= if a<=b {(a,b)} else {(b,a)};
    let spread = hi as i64 - lo as i64 - 1;
    let (returned,mut msg) = if spread < 0 { (self.bet, format!("Карты: {} {} — пара, возврат", rv(lo),rv(hi))) }
      else if spread == 0 {
        let c=ctx.rng.gen_range(2u8..=14);
        if c==lo { (self.bet*12, format!("Карты: {} {} третья {} — тройка! x11",rv(lo),rv(hi),rv(c))) } else { (self.bet, format!("Карты: {} {} третья {} — пуш",rv(lo),rv(hi),rv(c))) }
      } else {
        let c=ctx.rng.gen_range(2u8..=14); let win = c>lo && c<hi;
        let mult = match spread {1=>5,2=>4,3=>2,_=>1};
        if win && spread==4 { let _=ctx.profile.unlock("reddog_big"); }
        (if win {self.bet*(1+mult)} else {0}, format!("Карты: {} {} | третья {} | спред {} — {}", rv(lo),rv(hi),rv(c),spread, if win{format!("попал! x{mult}")}else{"мимо".into()}))
      };
    ctx.profile.balance+=returned; let ev=ctx.profile.record("red_dog",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🐕 Ред Дог "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter раздать | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
