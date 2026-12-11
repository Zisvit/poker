use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet},dice};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct SicBoGame{bet:i64,msg:String,choice:usize}
impl SicBoGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Ставка: Мал (4-10) / Больш (11-17) / Трипл".into(),choice:0}}}
impl GameSession for SicBoGame{ fn meta(&self)->GameMeta{GameMeta{id:"sicbo",name:"Сик Бо",category:GameCategory::Dice}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Left=>{ if self.choice>0{self.choice-=1;} }, KeyCode::Right=>{ if self.choice<2{self.choice+=1;} },
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let d=dice::roll_dice(ctx.rng,3); let s=(d[0]+d[1]+d[2]) as i64; let triple = d[0]==d[1] && d[1]==d[2];
    let (win, mult) = match self.choice { 0 => (!triple && s>=4 && s<=10, 2), 1 => (!triple && s>=11 && s<=17, 2), 2 => (triple, 30), _=>(false,0)};
    let returned = if win {self.bet*mult}else{0}; if win && triple { let _=ctx.profile.unlock("sicbo_triple"); }
    ctx.profile.balance+=returned; let names=["Мал","Больш","Трипл"];
    let mut msg=format!("Кости: {} {} {} (сумма {}) | {} — {}", d[0],d[1],d[2],s,names[self.choice], if win{format!("+${returned}")}else{"проигрыш".into()});
    let ev=ctx.profile.record("sicbo",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🎲 Сик Бо "); let inner=b.inner(area); f.render_widget(b,area);
  let names=["Мал 4-10 (x2)","Больш 11-17 (x2)","Трипл (x30)"];
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(format!("Выбор: {}",names[self.choice])),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ выбор | Enter бросок | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
