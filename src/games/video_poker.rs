use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet},cards::*};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
fn eval_hand(cards:&mut [Card])->(i64,&'static str){ cards.sort_by(|a,b|b.rank.cmp(&a.rank)); let r:Vec<u8>=cards.iter().map(|c|c.rank as u8).collect(); let flush=cards.iter().all(|c|c.suit==cards[0].suit);
  let straight = r.windows(2).all(|w|w[0]==w[1]+1) || (r==vec![14,5,4,3,2]); let mut counts=[0i32;15]; for &x in &r {counts[x as usize]+=1;} let mut cv:Vec<i32>=counts.into_iter().filter(|&x|x>0).collect(); cv.sort_by(|a,b|b.cmp(a));
  let royal = flush && r==vec![14,13,12,11,10];
  if royal {(800,"Роял-флеш")} else if straight && flush {(50,"Стрит-флеш")} else if cv==vec![4,1] {(25,"Каре")} else if cv==vec![3,2] {(9,"Фулл-хаус")} else if flush {(6,"Флеш")} else if straight {(4,"Стрит")} else if cv==vec![3,1,1] {(3,"Сет")} else if cv==vec![2,2,1] {(2,"Две пары")} else if cv==vec![2,1,1,1] {
    let pair_rank = r.iter().find(|&&x| r.iter().filter(|&&y|y==x).count()==2).copied().unwrap_or(0); if pair_rank>=11 {(1,"Пара J+")} else {(0,"Пара (малая)")}
  } else {(0,"Ничего")}
}
pub struct VideoPokerGame{bet:i64,msg:String,deck:Vec<Card>,hand:Vec<Card>,held:[bool;5],phase:u8}
impl VideoPokerGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter — раздать 5 карт".into(),deck:vec![],hand:vec![],held:[false;5],phase:0}}}
impl GameSession for VideoPokerGame{ fn meta(&self)->GameMeta{GameMeta{id:"video_poker",name:"Видео-покер",category:GameCategory::Cards}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>{ if self.phase==0 {self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET));}},
  KeyCode::Char('-')=>{ if self.phase==0 {self.bet=(self.bet-10).max(MIN_BET);}},
  KeyCode::Enter=>{ if self.phase==0 { if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;} self.deck=standard_deck(); ctx.rng.shuffle(&mut self.deck); self.hand=(0..5).map(|_|self.deck.pop().unwrap()).collect(); self.held=[false;5]; self.phase=1; self.msg="1-5 удержать карты, Enter — обмен".into(); }
    else { for i in 0..5 { if !self.held[i] { if let Some(c)=self.deck.pop(){self.hand[i]=c;} } } let mut h=self.hand.clone(); let (mult,name)=eval_hand(&mut h); let returned=self.bet*mult; if name=="Роял-флеш"{let _=ctx.profile.unlock("vp_royal");}
      ctx.profile.balance+=returned; let ev=ctx.profile.record("video_poker",self.bet,returned); self.msg=format!("{} — {}",name, if returned>0{format!("выигрыш ${returned} (x{mult})")}else{"проигрыш".into()}); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.phase=0; self.held=[false;5]; } },
  KeyCode::Char(c @ '1'..='5')=>{ if self.phase==1 { let i=(c as u8 - b'1') as usize; self.held[i]=!self.held[i]; } },
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 👑 Видео-покер "); let inner=b.inner(area); f.render_widget(b,area);
  let mut lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from("")];
  if !self.hand.is_empty(){ let cards:Vec<String>=self.hand.iter().map(|c|c.label()).collect(); lines.push(Line::from(format!("Карты: {}", cards.join("  "))));
    let holds:Vec<String>=(0..5).map(|i| if self.held[i] {"[HOLD]".into()} else {format!("[{}]",i+1)}).collect(); lines.push(Line::from(holds.join(" "))); }
  lines.push(Line::from("")); lines.push(Line::from(self.msg.clone())); lines.push(Line::from("")); lines.push(Line::from("Enter раздать/обмен | 1-5 hold | +/- ставка | q меню"));
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
