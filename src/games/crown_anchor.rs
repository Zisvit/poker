use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
const SYMS:[&str;6]=["Корона","Якорь","Бубны","Пики","Червы","Трефы"];
pub struct CrownAnchorGame{bet:i64,msg:String,choice:usize}
impl CrownAnchorGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Ставка на символ (выплата 1:1/2:1/3:1 по совпадениям)".into(),choice:0}}}
impl GameSession for CrownAnchorGame{ fn meta(&self)->GameMeta{GameMeta{id:"crown_anchor",name:"Коронка и Якорь",category:GameCategory::Dice}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Left=>{ if self.choice>0{self.choice-=1;} }, KeyCode::Right=>{ if self.choice<5{self.choice+=1;} },
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let rolls:Vec<usize>=(0..3).map(|_|ctx.rng.gen_range(0usize..6)).collect();
    let matches = rolls.iter().filter(|&&x|x==self.choice).count() as i64;
    let returned = if matches>0 { self.bet*(1+matches) } else {0};
    if matches==3 { let _=ctx.profile.unlock("ca_jackpot"); }
    ctx.profile.balance+=returned; let names:Vec<String>=rolls.iter().map(|&i|SYMS[i].to_string()).collect();
    let mut msg=format!("Выпало: {} | ставка на {} | совпадений {} — {}", names.join(", "), SYMS[self.choice], matches, if returned>0{format!("+${returned}")}else{"проигрыш".into()});
    let ev=ctx.profile.record("crown_anchor",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" ⚓ Коронка и Якорь "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(format!("Символ: {}",SYMS[self.choice])),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ символ | Enter бросок | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
