use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct BingoGame{bet:i64,msg:String}
impl BingoGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter — купить билет и сыграть раунд бинго".into()}}}
impl GameSession for BingoGame{ fn meta(&self)->GameMeta{GameMeta{id:"bingo",name:"Бинго",category:GameCategory::Arcade}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let mut pool:Vec<i32>=(1..=50).collect(); ctx.rng.shuffle(&mut pool); let ticket:Vec<i32>=pool[0..9].to_vec(); let draws:Vec<i32>=pool[9..29].to_vec();
    let mut marked=[false;9]; for d in &draws { for i in 0..9 { if ticket[i]==*d {marked[i]=true;} } }
    let lines = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
    let line_count = lines.iter().filter(|l| l.iter().all(|&i|marked[i])).count() as i64;
    let mult = match line_count {0=>0,1=>2,2=>5,_=>15};
    let returned=self.bet*mult; if line_count>=1 {let _=ctx.profile.unlock("bingo_line");}
    ctx.profile.balance+=returned; let mut msg=format!("Линий: {} | {}", line_count, if returned>0{format!("выигрыш ${returned}")}else{"без выигрыша".into()});
    let ev=ctx.profile.record("bingo",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🎱 Бинго "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from("Билет 3x3, розыгрыш 20 чисел из 50. 1 линия x2, 2 линии x5, 3+ x15."),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter сыграть | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
