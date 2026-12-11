use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet},cards::*};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
fn bv(c:Card)->u8{ match c.rank as u8 {10..=13=>0,14=>1,v=>v} }
fn total(hand:&[Card])->u8{ hand.iter().map(|&c|bv(c) as u16).sum::<u16>() as u8 % 10 }
pub struct BaccaratGame{bet:i64,msg:String,choice:usize}
impl BaccaratGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Ставка: Player/Banker/Tie".into(),choice:0}}}
impl GameSession for BaccaratGame{ fn meta(&self)->GameMeta{GameMeta{id:"baccarat",name:"Баккара",category:GameCategory::Cards}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Left=>{ if self.choice>0{self.choice-=1;} }, KeyCode::Right=>{ if self.choice<2{self.choice+=1;} },
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let mut deck=standard_deck(); ctx.rng.shuffle(&mut deck); let mut p=vec![deck[0],deck[2]]; let mut b=vec![deck[1],deck[3]]; let mut idx=4;
    let mut pt=total(&p); let mut bt=total(&b); let natural = pt>=8 || bt>=8;
    if !natural {
      let mut player_third:Option<u8>=None;
      if pt<=5 { let c=deck[idx]; idx+=1; p.push(c); player_third=Some(bv(c)); pt=total(&p); }
      let banker_draw = match player_third { None => bt<=5, Some(t3)=> match bt {0..=2=>true,3=>t3!=8,4=>(2..=7).contains(&t3),5=>(4..=7).contains(&t3),6=>(6..=7).contains(&t3),_=>false } };
      if banker_draw { b.push(deck[idx]); bt=total(&b); }
    }
    let outcome = if pt>bt {0} else if bt>pt {1} else {2};
    let names=["Player","Banker","Tie"]; let returned = match (self.choice,outcome) { (0,0)=>self.bet*2,(1,1)=>((self.bet as f64*1.95) as i64),(2,2)=>self.bet*9,(0,2)|(1,2)=>self.bet,_=>0 };
    if natural && (pt>=8 || bt>=8) && outcome!=2 && self.choice==outcome { let _=ctx.profile.unlock("baccarat_natural"); }
    ctx.profile.balance+=returned; let mut msg=format!("Player {} vs Banker {} — {}. Ставка: {} => {}", pt,bt,names[outcome],names[self.choice], if returned>0{format!("${returned}")}else{"проигрыш".into()});
    let ev=ctx.profile.record("baccarat",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🎴 Баккара "); let inner=b.inner(area); f.render_widget(b,area);
  let names=["Player (x2)","Banker (x1.95)","Tie (x9)"];
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(format!("Выбор: {}",names[self.choice])),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ выбор | Enter раздать | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
