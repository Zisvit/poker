use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet},dice};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct ChuckALuckGame{bet:i64,msg:String,number:u8}
impl ChuckALuckGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Выбери число 1-6. Выплата по количеству совпадений".into(),number:1}}}
impl GameSession for ChuckALuckGame{ fn meta(&self)->GameMeta{GameMeta{id:"chuck_a_luck",name:"Чак-а-лак",category:GameCategory::Dice}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Left=>{ if self.number>1{self.number-=1;} }, KeyCode::Right=>{ if self.number<6{self.number+=1;} },
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let d=dice::roll_dice(ctx.rng,3); let matches=d.iter().filter(|&&x|x==self.number).count() as i64;
    let returned = if matches>0 { self.bet*(1+matches) } else {0};
    ctx.profile.balance+=returned; let mut msg=format!("Кости: {} {} {} | число {} | совпадений {} — {}", d[0],d[1],d[2], self.number, matches, if returned>0{format!("выигрыш ${returned}")}else{"проигрыш".into()});
    let ev=ctx.profile.record("chuck_a_luck",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🎲 Чак-а-лак "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(format!("Число: {}",self.number)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ число 1-6 | Enter бросок | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
