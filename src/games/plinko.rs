use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct PlinkoGame{bet:i64,msg:String}
impl PlinkoGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter — бросить шар".into()}}}
impl GameSession for PlinkoGame{ fn meta(&self)->GameMeta{GameMeta{id:"plinko",name:"Плинко",category:GameCategory::Arcade}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let mut pos:i32=0; for _ in 0..8 { if ctx.rng.gen_bool(0.5) {pos+=1;} else {pos-=1;} }
    let slot = ((pos+8)/2).clamp(0,8) as usize; let mults=[10,5,2,1,0,1,2,5,10];
    let m=mults[slot]; let returned=self.bet*m; if (slot==0||slot==8) && m>0 {let _=ctx.profile.unlock("plinko_max");}
    ctx.profile.balance+=returned; let mut msg=format!("Слот {} | x{} | {}",slot,m, if returned>0{format!("выигрыш ${returned}")}else{"мимо".into()});
    let ev=ctx.profile.record("plinko",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🔻 Плинко "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from("Слоты: [10][5][2][1][0][1][2][5][10]"),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter бросить | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
