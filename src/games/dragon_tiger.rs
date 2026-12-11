use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
fn rv(v:u8)->String{match v{11=>"J".into(),12=>"Q".into(),13=>"K".into(),14=>"A".into(),_=>v.to_string()}}
pub struct DragonTigerGame{bet:i64,msg:String,choice:usize}
impl DragonTigerGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Ставка на Дракона / Тигра / Ничью".into(),choice:0}}}
impl GameSession for DragonTigerGame{ fn meta(&self)->GameMeta{GameMeta{id:"dragon_tiger",name:"Dragon Tiger",category:GameCategory::Cards}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Left=>{if self.choice>0{self.choice-=1;}}, KeyCode::Right=>{if self.choice<2{self.choice+=1;}},
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let dr=ctx.rng.gen_range(2u8..=14); let tg=ctx.rng.gen_range(2u8..=14);
    let outcome = if dr>tg {0} else if tg>dr {1} else {2};
    let mult = [2,2,8][self.choice]; let win = outcome==self.choice; let returned = if win {self.bet*mult} else {0};
    if win && outcome==2 { let _=ctx.profile.unlock("dt_tie"); }
    ctx.profile.balance+=returned; let names=["Дракон","Тигр","Ничья"];
    let mut msg=format!("Дракон: {}  Тигр: {}  Итог: {}. Ставка: {} — {}", rv(dr),rv(tg),names[outcome],names[self.choice], if win{format!("Выигрыш ${returned}")}else{"Проигрыш".into()});
    let ev=ctx.profile.record("dragon_tiger",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🐉 Dragon Tiger "); let inner=b.inner(area); f.render_widget(b,area);
  let names=["Дракон (x2)","Тигр (x2)","Ничья (x8)"];
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(format!("Выбор: {}", names[self.choice])),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ выбор | Enter играть | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
