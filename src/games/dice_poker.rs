use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet},dice};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct DicePokerGame{bet:i64,msg:String,last:String}
impl DicePokerGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Брось 5 костей и собери комбинацию".into(),last:String::new()}}}
fn score(d:&[u8])->(i64,&'static str){ let mut counts=[0i32;7]; for &x in d {counts[x as usize]+=1;} let mut c=counts.to_vec(); c.sort_by(|a,b|b.cmp(a));
  if c[0]==5 {(20,"Покер")} else if c[0]==4 {(8,"Каре")} else if c[0]==3 && c[1]==2 {(6,"Фулл-хаус")} else if c[0]==3 {(3,"Сет")} else if c[0]==2 && c[1]==2 {(2,"Две пары")} else if c[0]==2 {(1,"Пара")} else {
    let mut v=d.to_vec(); v.sort(); let s=v.windows(2).all(|w| w[1]==w[0]+1); if s {(4,"Стрит")} else {(0,"Ничего")}
  }
}
impl GameSession for DicePokerGame{ fn meta(&self)->GameMeta{GameMeta{id:"dice_poker",name:"Покер на костях",category:GameCategory::Dice}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let d=dice::roll_dice(ctx.rng,5); let (mult,name)=score(&d); let returned=self.bet*mult; if name=="Покер"{let _=ctx.profile.unlock("dice_poker_five");}
    ctx.profile.balance+=returned; let mut msg=format!("Кости: {} {} {} {} {} | {} | {}", d[0],d[1],d[2],d[3],d[4], name, if returned>0{format!("выигрыш ${returned} (x{mult})")}else{"проигрыш".into()});
    let ev=ctx.profile.record("dice_poker",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; self.last=format!("{} {} {} {} {}",d[0],d[1],d[2],d[3],d[4]); }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🎲 Покер на костях "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(if self.last.is_empty(){"Брось кости".to_string()} else {format!("Последний бросок: {}",self.last)}),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter бросить | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
