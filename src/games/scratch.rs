use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct ScratchGame{bet:i64,msg:String,grid:Vec<String>}
impl ScratchGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter — купить и стереть скретч-карту".into(),grid:vec!["?".into();9]}}}
impl GameSession for ScratchGame{ fn meta(&self)->GameMeta{GameMeta{id:"scratch",name:"Скретч-карты",category:GameCategory::Quick}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let syms=["$","★","7","♦","🍒","💎"]; let mut g:Vec<String>=(0..9).map(|_| syms[ctx.rng.gen_range(0usize..syms.len())].to_string()).collect();
    // count matches
    let mut best=(0usize,"".to_string()); for s in &syms { let c=g.iter().filter(|x|x==s).count(); if c>best.0 {best=(c,s.to_string());} }
    let mult = match best.0 { 9=>50, 6|7|8=>20, 5=>10, 4=>3, 3=>1, _=>0 };
    let returned=self.bet*(mult as i64); if mult>=20 {let _=ctx.profile.unlock("scratch_jackpot");}
    ctx.profile.balance+=returned; let mut msg=format!("Совпадений {}x{} | {}",best.0,best.1, if returned>0{format!("выигрыш ${returned}")}else{"без выигрыша".into()});
    self.grid=g; let ev=ctx.profile.record("scratch",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🎫 Скретч-карты "); let inner=b.inner(area); f.render_widget(b,area);
  let mut lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from("")];
  for r in 0..3 { lines.push(Line::from(format!(" {}  {}  {}", self.grid[r*3], self.grid[r*3+1], self.grid[r*3+2]))); }
  lines.push(Line::from("")); lines.push(Line::from(self.msg.clone())); lines.push(Line::from("")); lines.push(Line::from("Enter стереть | +/- ставка | q меню"));
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
