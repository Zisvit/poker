use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet},cards::*};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
fn hand_rank(cards:&mut [Card])->(i32, &'static str){ cards.sort_by(|a,b|b.rank.cmp(&a.rank)); let r:Vec<u8>=cards.iter().map(|c|c.rank as u8).collect(); let flush = cards.iter().all(|c| c.suit==cards[0].suit);
  let straight = (r[0]==r[1]+1 && r[1]==r[2]+1) || (r[0]==14 && r[1]==3 && r[2]==2);
  let trips = r[0]==r[2]; let pair = r[0]==r[1] || r[1]==r[2];
  if straight && flush { (6,"Стрит-флеш") } else if trips {(5,"Тройка")} else if straight {(4,"Стрит")} else if flush {(3,"Флеш")} else if pair {(2,"Пара")} else {(1,"Старшая")}
}
pub struct ThreeCardPokerGame{bet:i64,msg:String}
impl ThreeCardPokerGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Ante + Play: сравнение с дилером (Q-high квалификация)".into()}}}
impl GameSession for ThreeCardPokerGame{ fn meta(&self)->GameMeta{GameMeta{id:"three_card_poker",name:"3-карточный покер",category:GameCategory::Cards}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min((ctx.profile.balance/2).max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ let total=self.bet*2; if total>ctx.profile.balance {self.msg="Нужно средств на ante+play".into(); return GameAction::None;} ctx.profile.balance-=total;
    let mut deck=standard_deck(); ctx.rng.shuffle(&mut deck); let mut ph=[deck[0],deck[1],deck[2]]; let mut dh=[deck[3],deck[4],deck[5]];
    let (pr, pn)=hand_rank(&mut ph); let (dr, dn)=hand_rank(&mut dh); let dealer_q = dh.iter().any(|c| (c.rank as u8)>=12) || dr>=2;
    let ante_bonus = match pr {6=>self.bet*5,5=>self.bet*4,4=>self.bet, _=>0};
    let mut returned=ante_bonus; let mut result;
    if !dealer_q { returned += self.bet*2 + self.bet; result="Дилер не квалифицировался (ante+play возврат)"; }
    else if pr>dr || (pr==dr && ph[0].rank>dh[0].rank) { returned += self.bet*4; result="Победа!"; if pn=="Тройка"{let _=ctx.profile.unlock("tcp_trips");} }
    else if pr==dr && ph[0].rank==dh[0].rank { returned += self.bet*2; result="Ничья, возврат"; }
    else { result="Проигрыш"; }
    ctx.profile.balance+=returned; let mut msg=format!("Вы: {} {} {} ({}) | Дилер: {} {} {} ({}) — {}. Бонус ${}", ph[0].label(),ph[1].label(),ph[2].label(),pn, dh[0].label(),dh[1].label(),dh[2].label(),dn, result, ante_bonus);
    let ev=ctx.profile.record("three_card_poker",total,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🃏 3-карточный покер "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ante/Play: ${} (всего ${})",profile.balance,self.bet,self.bet*2)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter раздать | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
