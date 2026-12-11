use crossterm::event::{KeyCode, KeyEvent};
use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet},dice};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct OverUnder7Game{bet:i64,msg:String,choice:usize}
impl OverUnder7Game{pub fn new()->Self{Self{bet:MIN_BET,msg:"Выбери: Меньше 7 / Ровно 7 / Больше 7".into(),choice:0}}}
impl GameSession for OverUnder7Game{
 fn meta(&self)->GameMeta{GameMeta{id:"over_under_7",name:"Больше/Меньше 7",category:GameCategory::Dice}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{
  match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
   KeyCode::Left=>{if self.choice>0{self.choice-=1;}}, KeyCode::Right=>{if self.choice<2{self.choice+=1;}},
   KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)),
   KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
   KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Недостаточно средств".into();return GameAction::None;}
     let d=dice::roll_dice(ctx.rng,2); let s=(d[0]+d[1]) as i64; let actual= if s<7{0}else if s==7{1}else{2};
     let names=["Меньше 7","Ровно 7","Больше 7"]; let mult=[2,4,2]; let win=actual==self.choice;
     let returned= if win {self.bet*mult[self.choice]} else {0};
     ctx.profile.balance+=returned; let ev=ctx.profile.record("over_under_7",self.bet,returned);
     if s==7 && win { let _=ctx.profile.unlock("over7_lucky7"); }
     self.msg=format!("Кости: {}+{} = {} | выбор {} | {}", d[0],d[1],s,names[self.choice], if win{format!("Выигрыш ${returned}")}else{"Проигрыш".into()});
     for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} }
   _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let block=Block::default().borders(Borders::ALL).title(" 7️⃣ Больше/Меньше 7 ");
  let inner=block.inner(area); f.render_widget(block,area);
  let names=["Меньше 7 (x2)","Ровно 7 (x4)","Больше 7 (x2)"];
  let lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(format!("Выбор: {}", names[self.choice])),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ выбор | Enter бросок | +/- ставка | q меню")];
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
