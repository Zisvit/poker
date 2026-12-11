use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
const SEGS:[(&str,i64,i32);6]=[("x1",1,40),("x2",2,25),("x5",5,18),("x10",10,10),("x20",20,6),("x45",45,1)];
pub struct MoneyWheelGame{bet:i64,msg:String,choice:usize}
impl MoneyWheelGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Ставка на сектор".into(),choice:0}}}
impl GameSession for MoneyWheelGame{ fn meta(&self)->GameMeta{GameMeta{id:"money_wheel",name:"Колесо фортуны",category:GameCategory::Wheel}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Left=>{ if self.choice>0{self.choice-=1;} }, KeyCode::Right=>{ if self.choice<SEGS.len()-1{self.choice+=1;} },
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let roll=ctx.rng.gen_range(0..100i32); let mut acc=0; let mut landed=0usize; for (i,(_,_,w)) in SEGS.iter().enumerate(){acc+=*w; if roll<acc {landed=i; break;}}
    let win = landed==self.choice; let returned = if win {self.bet*SEGS[self.choice].1}else{0}; if win && SEGS[landed].1==45 {let _=ctx.profile.unlock("wheel_jackpot");}
    ctx.profile.balance+=returned; let mut msg=format!("Выпало: {} | выбор {} — {}", SEGS[landed].0, SEGS[self.choice].0, if win{format!("+${returned}")}else{"проигрыш".into()});
    let ev=ctx.profile.record("money_wheel",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🎡 Колесо фортуны "); let inner=b.inner(area); f.render_widget(b,area);
  let opts:Vec<String>=SEGS.iter().enumerate().map(|(i,(name,_,_))| if i==self.choice {format!("[{}]",name)} else {name.to_string()}).collect();
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(opts.join(" ")),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ сектор | Enter крутить | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
