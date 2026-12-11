use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
fn rv(v:u8)->String{match v{11=>"J".into(),12=>"Q".into(),13=>"K".into(),14=>"A".into(),_=>v.to_string()}}
pub struct WarGame{bet:i64,msg:String}
impl WarGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter сыграть. При ничьей — война (ставка удваивается автоматически)".into()}}}
impl GameSession for WarGame{ fn meta(&self)->GameMeta{GameMeta{id:"war",name:"Казино Война",category:GameCategory::Cards}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let mut p=ctx.rng.gen_range(2u8..=14); let mut d=ctx.rng.gen_range(2u8..=14);
    let (returned,mut msg)= if p>d {(self.bet*2, format!("Вы: {}  Дилер: {} — Победа!",rv(p),rv(d)))} else if p<d {(0, format!("Вы: {}  Дилер: {} — Проигрыш.",rv(p),rv(d)))} else {
      // war
      if ctx.profile.balance < self.bet { (self.bet, format!("Вы: {}  Дилер: {} — Ничья, ставка возвращена (нет средств на войну)",rv(p),rv(d))) } else {
        ctx.profile.balance -= self.bet; // extra war bet
        p=ctx.rng.gen_range(2u8..=14); d=ctx.rng.gen_range(2u8..=14);
        if p>=d { let _=ctx.profile.unlock("war_win"); ((self.bet*2)*2, format!("Война! Вы: {}  Дилер: {} — Победа в войне! (x2 ставки)",rv(p),rv(d))) } else {(0, format!("Война! Вы: {}  Дилер: {} — Поражение в войне.",rv(p),rv(d))) }
      }
    };
    ctx.profile.balance+=returned; let total_bet = if msg.contains("Война!") {self.bet*2} else {self.bet};
    let ev=ctx.profile.record("war",total_bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" ⚔️ Казино Война "); let inner=b.inner(area); f.render_widget(b,area);
  let lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("Enter сыграть | +/- ставка | q меню")];
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
