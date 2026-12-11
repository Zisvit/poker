use crossterm::event::{KeyCode, KeyEvent};
use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct HiLoGame{bet:i64,msg:String,current:u8,streak:i64,active:bool,pot:i64}
impl HiLoGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter начать (снимает ставку), затем H/L".into(),current:7,streak:0,active:false,pot:0}}}
impl GameSession for HiLoGame{
 fn meta(&self)->GameMeta{GameMeta{id:"hilo",name:"Хай-Лоу",category:GameCategory::Cards}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{
  match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
   KeyCode::Char('+')|KeyCode::Char('=')=>{ if !self.active {self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET));}},
   KeyCode::Char('-')=>{ if !self.active {self.bet=(self.bet-10).max(MIN_BET);}},
   KeyCode::Enter=>{ if !self.active { if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Недостаточно средств".into();return GameAction::None;} self.current=ctx.rng.gen_range(2u8..=14); self.active=true; self.streak=0; self.pot=self.bet; self.msg=format!("Карта: {}. H — выше, L — ниже, C — забрать", card_name(self.current)); } },
   KeyCode::Char('c')|KeyCode::Char('C')=>{ if self.active { ctx.profile.balance+=self.pot; let ev=ctx.profile.record("hilo",self.bet,self.pot); self.msg=format!("Забрал ${}.",self.pot); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.active=false; self.pot=0; self.streak=0; } },
   KeyCode::Char('h')|KeyCode::Char('H')|KeyCode::Char('l')|KeyCode::Char('L')=>{ if self.active { let guess_high=matches!(key.code,KeyCode::Char('h')|KeyCode::Char('H')); let next=ctx.rng.gen_range(2u8..=14); let ok=(guess_high && next>self.current)||(!guess_high && next<self.current) || next==self.current;
     if ok { self.streak+=1; self.pot = (self.pot as f64 * 1.35) as i64; self.current=next; if self.streak>=5 {let _=ctx.profile.unlock("hilo_streak");}
       self.msg=format!("Карта: {}. Верно! Серия {}. Банк ${}. H/L дальше или C забрать", card_name(next), self.streak, self.pot);
     } else { let ev=ctx.profile.record("hilo",self.bet,0); self.msg=format!("Карта: {}. Неверно. Потеря ${}.", card_name(next), self.bet); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.active=false; self.pot=0; self.streak=0; } } }
   _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let block=Block::default().borders(Borders::ALL).title(" 📈 Хай-Лоу ");
  let inner=block.inner(area); f.render_widget(block,area);
  let lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}  Банк: ${}",profile.balance,self.bet,self.pot)),Line::from(""),Line::from(format!("Текущая карта: {}", card_name(self.current))),Line::from(format!("Серия: {}", self.streak)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter начать | H выше | L ниже | C забрать | +/- ставка | q меню")];
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
fn card_name(v:u8)->String{ match v {11=>"J".into(),12=>"Q".into(),13=>"K".into(),14=>"A".into(),_=>v.to_string()} }
