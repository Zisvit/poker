use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct ShellGame{bet:i64,msg:String,choice:usize,streak:i64}
impl ShellGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Где шарик? Выбери напёрсток 1-3".into(),choice:0,streak:0}}}
impl GameSession for ShellGame{ fn meta(&self)->GameMeta{GameMeta{id:"shell_game",name:"Напёрстки",category:GameCategory::Quick}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Left=>{if self.choice>0{self.choice-=1;}}, KeyCode::Right=>{if self.choice<2{self.choice+=1;}},
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let ball=ctx.rng.gen_range(0usize..3); let win=ball==self.choice; let returned= if win{self.bet*3}else{0};
    if win{self.streak+=1;} else {self.streak=0;} if self.streak>=3 {let _=ctx.profile.unlock("shell_perfect");}
    ctx.profile.balance+=returned; let mut msg=format!("Шарик под напёрстком {}. Вы выбрали {}. {} | серия {}", ball+1, self.choice+1, if win{"Победа!"}else{"Мимо"}, self.streak);
    let ev=ctx.profile.record("shell_game",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🥤 Напёрстки "); let inner=b.inner(area); f.render_widget(b,area);
  let cups=["[1]","[2]","[3]"]; let mut line=String::new(); for i in 0..3 { if i==self.choice {line.push_str(&format!(" >>{}<< ",cups[i]));} else {line.push_str(&format!("  {}  ",cups[i]));}}
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(line),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ выбор | Enter играть (x3) | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
