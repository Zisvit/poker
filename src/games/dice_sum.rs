use crossterm::event::{KeyCode, KeyEvent};
use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet},dice};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct DiceSumGame{bet:i64,msg:String,guess:i64}
impl DiceSumGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Угадай сумму 2d6 (2-12)".into(),guess:7}}}
impl GameSession for DiceSumGame{
 fn meta(&self)->GameMeta{GameMeta{id:"dice_sum",name:"Сумма костей",category:GameCategory::Dice}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{
  match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
   KeyCode::Left|KeyCode::Down=>{if self.guess>2{self.guess-=1;}}, KeyCode::Right|KeyCode::Up=>{if self.guess<12{self.guess+=1;}},
   KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)),
   KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
   KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Недостаточно средств".into();return GameAction::None;}
     let d=dice::roll_dice(ctx.rng,2); let s=(d[0]+d[1]) as i64;
     let mult = match (s-self.guess).abs() {0=>6,1=>3,2=>2,_=>0};
     let returned=self.bet*mult; ctx.profile.balance+=returned; let ev=ctx.profile.record("dice_sum",self.bet,returned);
     if s==12 && mult>0 {let _=ctx.profile.unlock("dice_sum12");}
     self.msg=format!("Кости: {}+{} = {} | цель {} | {}", d[0],d[1],s,self.guess, if returned>0{format!("Выигрыш ${returned} (x{mult})")}else{"Мимо".into()});
     for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} }
   _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let block=Block::default().borders(Borders::ALL).title(" 🎲 Сумма костей ");
  let inner=block.inner(area); f.render_widget(block,area);
  let lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(format!("Цель суммы: {} (точно x6, ±1 x3, ±2 x2)", self.guess)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ цель | Enter бросок | +/- ставка | q меню")];
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
