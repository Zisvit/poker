use crossterm::event::{KeyCode, KeyEvent};
use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct RpsGame{bet:i64,msg:String,choice:usize,streak:i64}
impl RpsGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter играть, ←/→ выбор, +/- ставка, q меню".into(),choice:0,streak:0}}}
impl GameSession for RpsGame{
 fn meta(&self)->GameMeta{GameMeta{id:"rps",name:"КНБ",category:GameCategory::Quick}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{
  match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
   KeyCode::Left=>{ if self.choice>0{self.choice-=1;} }, KeyCode::Right=>{ if self.choice<2{self.choice+=1;} },
   KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)),
   KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
   KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Недостаточно средств".into();return GameAction::None;}
     let ai=ctx.rng.gen_range(0..3usize); let names=["Камень","Ножницы","Бумага"];
     let (returned, text) = if ai==self.choice {(self.bet, "Ничья, возврат ставки")} else if (self.choice==0&&ai==1)||(self.choice==1&&ai==2)||(self.choice==2&&ai==0) {(self.bet*2,"Победа!")} else {(0,"Проигрыш")};
     if returned>self.bet {self.streak+=1;} else if returned==0 {self.streak=0;}
     ctx.profile.balance+=returned; let ev=ctx.profile.record("rps",self.bet,returned); if self.streak>=3 {let _=ctx.profile.unlock("rps_streak");}
     self.msg=format!("Вы: {} | Казино: {} | {} | серия {}",names[self.choice],names[ai],text,self.streak);
     for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} }
   _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let block=Block::default().borders(Borders::ALL).title(" ✊ КНБ ");
  let inner=block.inner(area); f.render_widget(block,area);
  let names=["Камень","Ножницы","Бумага"];
  let lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(format!("Выбор: {}", names[self.choice])),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ выбор | Enter играть | +/- ставка | q меню")];
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
