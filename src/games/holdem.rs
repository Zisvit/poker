use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet},cards::*};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
fn rank5(cards:&mut [Card])->(i32,Vec<u8>){ cards.sort_by(|a,b|b.rank.cmp(&a.rank)); let r:Vec<u8>=cards.iter().map(|c|c.rank as u8).collect(); let flush=cards.iter().all(|c|c.suit==cards[0].suit);
 let straight = r.windows(2).all(|w|w[0]==w[1]+1) || (r==vec![14,5,4,3,2]); let mut counts=[0i32;15]; for &x in &r {counts[x as usize]+=1;} let mut groups:Vec<(i32,u8)>=r.iter().map(|&x|(counts[x as usize],x)).collect(); groups.sort_by(|a,b|b.0.cmp(&a.0).then(b.1.cmp(&a.1))); groups.dedup();
 let mut cv:Vec<i32>=counts.iter().copied().filter(|&x|x>0).collect(); cv.sort_by(|a,b|b.cmp(a));
 let cat = if straight && flush {8} else if cv==vec![4,1]{7} else if cv==vec![3,2]{6} else if flush{5} else if straight{4} else if cv==vec![3,1,1]{3} else if cv==vec![2,2,1]{2} else if cv==vec![2,1,1,1]{1} else {0};
 (cat, groups.iter().map(|g|g.1).collect()) }
fn best_of7(cards:&[Card])->(i32,Vec<u8>){ let n=cards.len(); let mut best=( -1, vec![] ); for a in 0..n { for b in (a+1)..n { let mut five:Vec<Card>=Vec::new(); for i in 0..n { if i!=a && i!=b { five.push(cards[i]); } } let r=rank5(&mut five); if r.0>best.0 || (r.0==best.0 && r.1>best.1) {best=r;} } } best }
fn cat_name(c:i32)->&'static str{ match c{8=>"Стрит-флеш",7=>"Каре",6=>"Фулл-хаус",5=>"Флеш",4=>"Стрит",3=>"Сет",2=>"Две пары",1=>"Пара",_=>"Старшая"} }
pub struct HoldemGame{bet:i64,msg:String,deck:Vec<Card>,player:Vec<Card>,dealer:Vec<Card>,board:Vec<Card>,stage:u8,active:bool,pot:i64}
impl HoldemGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter — начать раздачу (ante = ставка)".into(),deck:vec![],player:vec![],dealer:vec![],board:vec![],stage:0,active:false,pot:0}}}
impl HoldemGame{
 fn start(&mut self,ctx:&mut PlayContext<'_>){ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return;} self.deck=standard_deck(); ctx.rng.shuffle(&mut self.deck); self.player=vec![self.deck.pop().unwrap(),self.deck.pop().unwrap()]; self.dealer=vec![self.deck.pop().unwrap(),self.deck.pop().unwrap()]; self.board=vec![]; self.stage=1; self.active=true; self.pot=self.bet*2; self.msg="Префлоп. C — колл (+ставка), F — фолд, K — чек".into(); }
 fn showdown(&mut self,ctx:&mut PlayContext<'_>){ while self.board.len()<5 { self.board.push(self.deck.pop().unwrap()); }
  let mut p7=self.player.clone(); p7.extend(self.board.clone()); let mut d7=self.dealer.clone(); d7.extend(self.board.clone());
  let pr=best_of7(&p7); let dr=best_of7(&d7); let (ret,txt)= if pr.0>dr.0 || (pr.0==dr.0 && pr.1>dr.1) {(self.pot,"Победа")} else if pr.0<dr.0 || (pr.0==dr.0 && pr.1<dr.1) {(0,"Проигрыш")} else {(self.pot/2,"Ничья")};
  if pr.0==8 && pr.1.first().copied().unwrap_or(0)==14 { let _=ctx.profile.unlock("holdem_royal"); }
  ctx.profile.balance+=ret; let ev=ctx.profile.record("holdem",self.pot/2,ret); self.msg=format!("Шоудаун: {} vs {} — {} ${}", cat_name(pr.0), cat_name(dr.0), txt, ret); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.active=false; self.stage=0; }
}
impl GameSession for HoldemGame{ fn meta(&self)->GameMeta{GameMeta{id:"holdem",name:"Холдем",category:GameCategory::Cards}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>{ if !self.active {self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET));}},
  KeyCode::Char('-')=>{ if !self.active {self.bet=(self.bet-10).max(MIN_BET);}},
  KeyCode::Enter=>{ if !self.active { self.start(ctx); } },
  KeyCode::Char('f')|KeyCode::Char('F')=>{ if self.active { let ev=ctx.profile.record("holdem",self.pot/2,0); self.msg="Фолд. Вы скинули карты.".into(); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.active=false; self.stage=0; } },
  KeyCode::Char('k')|KeyCode::Char('K')=>{ if self.active { // check / advance
      if self.stage==1 { for _ in 0..3 {self.board.push(self.deck.pop().unwrap());} self.stage=2; self.msg="Флоп. C колл/ставка, K чек, F фолд".into(); }
      else if self.stage==2 { self.board.push(self.deck.pop().unwrap()); self.stage=3; self.msg="Тёрн. C/K/F".into(); }
      else if self.stage==3 { self.board.push(self.deck.pop().unwrap()); self.stage=4; self.msg="Ривер. C/K/F".into(); }
      else if self.stage==4 { self.showdown(ctx); }
    } },
  KeyCode::Char('c')|KeyCode::Char('C')=>{ if self.active { if ctx.profile.balance < self.bet { self.msg="Нет средств на колл, можно K/F".into(); } else { ctx.profile.balance-=self.bet; self.pot+=self.bet*2;
      if self.stage==1 { for _ in 0..3 {self.board.push(self.deck.pop().unwrap());} self.stage=2; self.msg="Колл. Флоп открыт.".into(); }
      else if self.stage==2 { self.board.push(self.deck.pop().unwrap()); self.stage=3; self.msg="Колл. Тёрн.".into(); }
      else if self.stage==3 { self.board.push(self.deck.pop().unwrap()); self.stage=4; self.msg="Колл. Ривер.".into(); }
      else if self.stage==4 { self.showdown(ctx); }
  } } },
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" ♠️ Холдем "); let inner=b.inner(area); f.render_widget(b,area);
  let mut lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}  Банк: ${}",profile.balance,self.bet,self.pot)),Line::from("")];
  if !self.player.is_empty(){ lines.push(Line::from(format!("Ваши карты: {} {}", self.player[0].label(), self.player[1].label()))); }
  if !self.board.is_empty(){ let board:Vec<String>=self.board.iter().map(|c|c.label()).collect(); lines.push(Line::from(format!("Борд: {}", board.join(" ")))); }
  if !self.active && !self.dealer.is_empty(){ lines.push(Line::from(format!("Дилер: {} {}", self.dealer[0].label(), self.dealer[1].label()))); }
  lines.push(Line::from("")); lines.push(Line::from(self.msg.clone())); lines.push(Line::from("")); lines.push(Line::from("Enter раздать | C колл/ставка | K чек | F фолд | q меню"));
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
