use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet},cards::*};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
fn hand_value(hand:&[Card])->(i32,bool){ let mut sum=0i32; let mut aces=0; for c in hand { let v = match c.rank as u8 {2..=10=>c.rank as i32, 11..=13=>10, 14=>{aces+=1;11}, _=>0}; sum+=v; } while sum>21 && aces>0 {sum-=10; aces-=1;} (sum, aces>0 && sum==21) }
fn is_blackjack(hand:&[Card])->bool{ hand.len()==2 && hand_value(hand).0==21 }
pub struct BlackjackGame{bet:i64,msg:String,deck:Vec<Card>,player:Vec<Card>,dealer:Vec<Card>,active:bool}
impl BlackjackGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter — раздать".into(),deck:vec![],player:vec![],dealer:vec![],active:false}}}
impl BlackjackGame{
 fn deal(&mut self,ctx:&mut PlayContext<'_>){ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return;} self.deck=standard_deck(); ctx.rng.shuffle(&mut self.deck);
  self.player=vec![self.deck.pop().unwrap(), self.deck.pop().unwrap()]; self.dealer=vec![self.deck.pop().unwrap(), self.deck.pop().unwrap()]; self.active=true;
  if is_blackjack(&self.player) { let ret = (self.bet as f64 * 2.5) as i64; ctx.profile.balance+=ret; let ev=ctx.profile.record("blackjack",self.bet,ret); let _=ctx.profile.unlock("bj_natural"); self.msg=format!("Блэкджек! Выигрыш ${ret}"); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.active=false; }
  else { self.msg="H — взять, S — стоп, D — удвоить".into(); }
 }
 fn finish(&mut self,ctx:&mut PlayContext<'_>, doubled:bool){ while hand_value(&self.dealer).0 < 17 { if let Some(c)=self.deck.pop(){self.dealer.push(c);} else {break;} }
  let (pv,_) = hand_value(&self.player); let (dv,_) = hand_value(&self.dealer); let bet = if doubled {self.bet*2} else {self.bet};
  let (ret,txt) = if pv>21 {(0,"Перебор — проигрыш")} else if dv>21 {(bet*2,"Дилер перебрал — победа")} else if pv>dv {(bet*2,"Победа")} else if pv<dv {(0,"Проигрыш")} else {(bet,"Пуш")};
  ctx.profile.balance+=ret; let ev=ctx.profile.record("blackjack",bet,ret); self.msg=format!("Вы {} vs Дилер {} — {}. ${}",pv,dv,txt, if ret>0{ret}else{0}); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.active=false;
 }
 fn show(hand:&[Card])->String{ hand.iter().map(|c|c.label()).collect::<Vec<_>>().join(" ") }
}
impl GameSession for BlackjackGame{ fn meta(&self)->GameMeta{GameMeta{id:"blackjack",name:"Блэкджек",category:GameCategory::Cards}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>{ if !self.active {self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET));}},
  KeyCode::Char('-')=>{ if !self.active {self.bet=(self.bet-10).max(MIN_BET);}},
  KeyCode::Enter=>{ if !self.active { self.deal(ctx); } },
  KeyCode::Char('h')|KeyCode::Char('H')=>{ if self.active { if let Some(c)=self.deck.pop(){self.player.push(c);} let (pv,_) = hand_value(&self.player); if pv>21 { self.finish(ctx,false); } else { self.msg=format!("Сумма {}. H/S/D",pv); } } },
  KeyCode::Char('s')|KeyCode::Char('S')=>{ if self.active { self.finish(ctx,false); } },
  KeyCode::Char('d')|KeyCode::Char('D')=>{ if self.active && self.player.len()==2 && ctx.profile.balance>=self.bet { ctx.profile.balance-=self.bet; if let Some(c)=self.deck.pop(){self.player.push(c);} self.finish(ctx,true); } },
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🃏 Блэкджек "); let inner=b.inner(area); f.render_widget(b,area);
  let mut lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)), Line::from("")];
  if !self.player.is_empty(){ lines.push(Line::from(format!("Вы: {} ({})", Self::show(&self.player), hand_value(&self.player).0))); }
  if !self.dealer.is_empty(){ if self.active { lines.push(Line::from(format!("Дилер: {} ??", self.dealer[0].label()))); } else { lines.push(Line::from(format!("Дилер: {} ({})", Self::show(&self.dealer), hand_value(&self.dealer).0))); } }
  lines.push(Line::from("")); lines.push(Line::from(self.msg.clone())); lines.push(Line::from("")); lines.push(Line::from("Enter раздать | H взять | S стоп | D удвоить | +/- ставка | q меню"));
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
