use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet},dice};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct CrapsGame{bet:i64,msg:String,point:Option<i64>}
impl CrapsGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Pass Line: Enter бросить come-out".into(),point:None}}}
impl GameSession for CrapsGame{ fn meta(&self)->GameMeta{GameMeta{id:"craps",name:"Крэпс",category:GameCategory::Dice}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>{ if self.point.is_none(){self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET));}},
  KeyCode::Char('-')=>{ if self.point.is_none(){self.bet=(self.bet-10).max(MIN_BET);}},
  KeyCode::Enter=>{ if self.point.is_none() { if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
      let d=dice::roll_dice(ctx.rng,2); let s=(d[0]+d[1]) as i64;
      if s==7 || s==11 { ctx.profile.balance+=self.bet*2; let ev=ctx.profile.record("craps",self.bet,self.bet*2); self.msg=format!("Come-out {} — Natural! Выигрыш ${}",s,self.bet*2); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} }
      else if s==2||s==3||s==12 { let ev=ctx.profile.record("craps",self.bet,0); self.msg=format!("Come-out {} — Craps. Проигрыш.",s); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} }
      else { self.point=Some(s); self.msg=format!("Point установлен: {}. Бросай дальше (7 = проигрыш).",s); }
    } else {
      let d=dice::roll_dice(ctx.rng,2); let s=(d[0]+d[1]) as i64; let p=self.point.unwrap();
      if s==p { ctx.profile.balance+=self.bet*2; let ev=ctx.profile.record("craps",self.bet,self.bet*2); self.msg=format!("Бросок {} — Point hit! Выигрыш ${}",s,self.bet*2); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.point=None; }
      else if s==7 { let ev=ctx.profile.record("craps",self.bet,0); self.msg=format!("Бросок {} — Seven out. Проигрыш.",s); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.point=None; }
      else { self.msg=format!("Бросок {}. Point {} ещё в игре.",s,p); }
    } }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🎲 Крэпс "); let inner=b.inner(area); f.render_widget(b,area);
  let point = self.point.map(|p|p.to_string()).unwrap_or("нет".into());
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}  Point: {}",profile.balance,self.bet,point)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter бросок | +/- ставка (до point) | q меню")]).wrap(Wrap{trim:false}),inner); }
}
