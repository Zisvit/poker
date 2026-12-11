use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet},dice};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct DiceDuelGame{bet:i64,msg:String,streak:i64}
impl DiceDuelGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Брось 2d6 против дилера".into(),streak:0}}}
impl GameSession for DiceDuelGame{ fn meta(&self)->GameMeta{GameMeta{id:"dice_duel",name:"Дуэль костей",category:GameCategory::Dice}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let p=dice::roll_dice(ctx.rng,2); let d=dice::roll_dice(ctx.rng,2); let ps=dice::sum(&p) as i64; let ds=dice::sum(&d) as i64;
    let (returned,txt)= if ps>ds {(self.bet*2,"Победа")} else if ps<ds {(0,"Проигрыш")} else {(self.bet,"Ничья")};
    if returned>self.bet {self.streak+=1;} else if returned==0 {self.streak=0;}
    if self.streak>=3 { let _=ctx.profile.unlock("dice_duel_streak"); }
    ctx.profile.balance+=returned; let mut msg=format!("Вы: {}+{}={}  Дилер: {}+{}={} — {} | серия {}", p[0],p[1],ps,d[0],d[1],ds,txt,self.streak);
    let ev=ctx.profile.record("dice_duel",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🤺 Дуэль костей "); let inner=b.inner(area); f.render_widget(b,area);
  f.render_widget(Paragraph::new(vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter бросить | +/- ставка | q меню")]).wrap(Wrap{trim:false}),inner); }
}
