use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
const HORSES:[(&str,i64,i32);5]=[("Молния",2,28),("Комета",3,24),("Буран",4,20),("Тень",6,16),("Аутсайдер",10,12)];
pub struct HorseRaceGame{bet:i64,msg:String,choice:usize,last:Vec<(String,i32)>}
impl HorseRaceGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Выбери лошадь и запусти скачку".into(),choice:0,last:vec![]}}}
impl GameSession for HorseRaceGame{ fn meta(&self)->GameMeta{GameMeta{id:"horse_race",name:"Скачки",category:GameCategory::Arcade}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Up=>{ if self.choice>0{self.choice-=1;} }, KeyCode::Down=>{ if self.choice<HORSES.len()-1{self.choice+=1;} },
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let mut scores:Vec<(usize,i32)>=HORSES.iter().enumerate().map(|(i,(_,_,w))| (i, ctx.rng.gen_range(0..100)+*w)).collect();
    scores.sort_by(|a,b|b.1.cmp(&a.1)); let winner=scores[0].0;
    let win=winner==self.choice; let returned= if win {self.bet*HORSES[self.choice].1} else {0};
    if win && self.choice==4 { let _=ctx.profile.unlock("horse_longshot"); }
    ctx.profile.balance+=returned; self.last = scores.iter().map(|(i,s)|(HORSES[*i].0.to_string(),*s)).collect();
    let mut msg=format!("Победил: {}. Вы ставили на {} — {}", HORSES[winner].0, HORSES[self.choice].0, if win{format!("+${returned}")}else{"проигрыш".into()});
    let ev=ctx.profile.record("horse_race",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🏇 Скачки "); let inner=b.inner(area); f.render_widget(b,area);
  let mut lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from("")];
  for (i,(name,mult,_)) in HORSES.iter().enumerate(){ let mark = if i==self.choice {"=>"} else {"  "}; lines.push(Line::from(format!("{} {} (x{})",mark,name,mult))); }
  if !self.last.is_empty(){ lines.push(Line::from("")); lines.push(Line::from("Финиш:")); for (n,s) in &self.last { lines.push(Line::from(format!("  {} — {}",n,s))); } }
  lines.push(Line::from("")); lines.push(Line::from(self.msg.clone())); lines.push(Line::from("")); lines.push(Line::from("↑/↓ выбор | Enter старт | +/- ставка | q меню"));
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
