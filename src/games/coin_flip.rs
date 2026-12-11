use crossterm::event::{KeyCode, KeyEvent};
use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct CoinFlipGame{bet:i64,msg:String,choice:usize,streak:i64}
impl CoinFlipGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter бросок, ←/→ Орёл/Решка, +/- ставка, q меню".into(),choice:0,streak:0}}}
impl GameSession for CoinFlipGame{
 fn meta(&self)->GameMeta{GameMeta{id:"coin_flip",name:"Коин-флип",category:GameCategory::Quick}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{
  match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
   KeyCode::Left|KeyCode::Right=>self.choice=1-self.choice,
   KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)),
   KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
   KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Недостаточно средств".into();return GameAction::None;}
     let flip=ctx.rng.gen_range(0..2usize); let names=["Орёл","Решка"]; let win=flip==self.choice;
     let returned= if win {self.bet*2}else{0}; if win{self.streak+=1;} else {self.streak=0;}
     ctx.profile.balance+=returned; let ev=ctx.profile.record("coin_flip",self.bet,returned);
     if self.streak>=5 { let _=ctx.profile.unlock("coin_streak"); }
     self.msg=format!("Выпало: {}. {} | серия {}", names[flip], if win{"Победа!"}else{"Проигрыш"}, self.streak);
     for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} }
   _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let block=Block::default().borders(Borders::ALL).title(" 🪙 Коин-флип ");
  let inner=block.inner(area); f.render_widget(block,area);
  let lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(format!("Выбор: {}", if self.choice==0{"Орёл"}else{"Решка"})),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ выбор | Enter бросок | +/- ставка | q меню")];
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
