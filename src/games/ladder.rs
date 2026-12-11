use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct LadderGame{bet:i64,msg:String,level:usize,active:bool,pot:i64}
impl LadderGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter начать подъём по лестнице".into(),level:0,active:false,pot:0}}}
fn mult(level:usize)->i64{ match level {0=>1,1=>2,2=>3,3=>4,4=>5,5=>7,6=>10,7=>14,8=>20,_=>20} }
impl GameSession for LadderGame{ fn meta(&self)->GameMeta{GameMeta{id:"ladder",name:"Лестница",category:GameCategory::Arcade}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>{if !self.active{self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET));}},
  KeyCode::Char('-')=>{if !self.active{self.bet=(self.bet-10).max(MIN_BET);}},
  KeyCode::Enter=>{ if !self.active { if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;} self.active=true; self.level=0; self.pot=self.bet; self.msg="Лестница началась. Enter — шаг вверх, C — забрать".into(); } else {
      let ok = ctx.rng.gen_bool(0.62); if ok { self.level+=1; self.pot=self.bet*mult(self.level); if self.level>=8 { let _=ctx.profile.unlock("ladder_top"); ctx.profile.balance+=self.pot; let ev=ctx.profile.record("ladder",self.bet,self.pot); self.msg=format!("Вершина! Забрал ${}",self.pot); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.active=false; } else { self.msg=format!("Успех! Уровень {} (x{}), банк ${}. Enter дальше / C забрать",self.level,mult(self.level),self.pot); } }
      else { let ev=ctx.profile.record("ladder",self.bet,0); self.msg=format!("Срыв на уровне {}. Потеря ${}.", self.level+1, self.bet); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.active=false; self.level=0; self.pot=0; }
  }},
  KeyCode::Char('c')|KeyCode::Char('C')=>{ if self.active { ctx.profile.balance+=self.pot; let ev=ctx.profile.record("ladder",self.bet,self.pot); self.msg=format!("Забрал ${} на уровне {}.",self.pot,self.level); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.active=false; self.level=0; self.pot=0; } }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🪜 Лестница "); let inner=b.inner(area); f.render_widget(b,area);
  let mut lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}  Банк: ${}",profile.balance,self.bet,self.pot)),Line::from("")];
  for lvl in (0..=8).rev() { let mark = if self.active && self.level==lvl {"<=="} else {""}; lines.push(Line::from(format!("{} x{} {}", if self.active && self.level==lvl{">"}else{" "}, mult(lvl), mark))); }
  lines.push(Line::from("")); lines.push(Line::from(self.msg.clone())); lines.push(Line::from("")); lines.push(Line::from("Enter старт/шаг | C забрать | +/- ставка | q меню"));
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
