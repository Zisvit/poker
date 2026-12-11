use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct DartsGame{bet:i64,msg:String}
impl DartsGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter — бросить дротик".into()}}}
impl GameSession for DartsGame{ fn meta(&self)->GameMeta{GameMeta{id:"darts",name:"Дартс",category:GameCategory::Arcade}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let r=ctx.rng.gen_range(0..100i32); let (mult,name)= match r {0..=4=> (20,"Буллсай!"), 5..=19=>(5,"Красное кольцо"), 20..=44=>(2,"Зелёное кольцо"), 45..=74=>(1,"Чёрное/белое"), _=>(0,"Мимо")};
    let returned=self.bet*mult; if mult==20 {let _=ctx.profile.unlock("darts_bull");}
    ctx.profile.balance+=returned; let mut msg=format!("{} — {}",name, if returned>0{format!("выигрыш ${returned}")}else{"проигрыш".into()});
    let ev=ctx.profile.record("darts",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🎯 Дартс "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from("Буллсай 5% x20 | Красное 15% x5 | Зелёное 25% x2 | Ч/Б 30% x1 | Мимо 25%"),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter бросить | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
