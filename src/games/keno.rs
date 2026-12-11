use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct KenoGame{bet:i64,msg:String,picks:usize}
impl KenoGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Выбери количество номеров (1-10)".into(),picks:5}}}
impl GameSession for KenoGame{ fn meta(&self)->GameMeta{GameMeta{id:"keno",name:"Кено",category:GameCategory::Arcade}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Left=>{ if self.picks>1{self.picks-=1;} }, KeyCode::Right=>{ if self.picks<10{self.picks+=1;} },
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let mut pool:Vec<i32>=(1..=40).collect(); ctx.rng.shuffle(&mut pool); let chosen:Vec<i32>=pool[0..self.picks].to_vec(); let draw:Vec<i32>=pool[10..20].to_vec();
    let hits = chosen.iter().filter(|n| draw.contains(n)).count() as i64;
    let mult = match (self.picks as i64, hits) { (_,h) if h>=7=>100, (_,6)=>30, (_,5)=>10, (_,4)=>3, (_,3)=>1, _=>0 };
    let returned=self.bet*mult; if hits>=7 {let _=ctx.profile.unlock("keno_big");}
    ctx.profile.balance+=returned; let mut msg=format!("Выбрано {} номеров, совпадений {} — {}", self.picks, hits, if returned>0{format!("выигрыш ${returned}")}else{"мимо".into()});
    let ev=ctx.profile.record("keno",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🔢 Кено "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(format!("Номеров: {} (из 40, розыгрыш 10)",self.picks)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ кол-во номеров | Enter розыгрыш | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
