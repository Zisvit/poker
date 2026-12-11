use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
fn rv(v:u8)->String{match v{11=>"J".into(),12=>"Q".into(),13=>"K".into(),14=>"A".into(),_=>v.to_string()}}
pub struct HighCardGame{bet:i64,msg:String}
impl HighCardGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter — вытянуть карту против дилера".into()}}}
impl GameSession for HighCardGame{ fn meta(&self)->GameMeta{GameMeta{id:"high_card",name:"Высшая карта",category:GameCategory::Cards}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let p=ctx.rng.gen_range(2u8..=14); let d=ctx.rng.gen_range(2u8..=14);
    let (returned,txt)= if p>d {(self.bet*2, "Победа")} else if p<d {(0,"Проигрыш")} else {(self.bet,"Ничья, возврат")};
    if p==14 && returned>self.bet { let _=ctx.profile.unlock("high_card_ace"); }
    ctx.profile.balance+=returned; let mut msg=format!("Вы: {}  Дилер: {} — {}",rv(p),rv(d),txt);
    let ev=ctx.profile.record("high_card",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🂡 Высшая карта "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter играть | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
