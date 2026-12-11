use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct RouletteGame{bet:i64,msg:String,choice:usize,number:i64}
impl RouletteGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Выбери тип ставки".into(),choice:0,number:0}}}
impl GameSession for RouletteGame{ fn meta(&self)->GameMeta{GameMeta{id:"roulette",name:"Рулетка",category:GameCategory::Wheel}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Left=>{ if self.choice>0{self.choice-=1;} }, KeyCode::Right=>{ if self.choice<4{self.choice+=1;} },
  KeyCode::Up=>{ if self.choice==4 && self.number<36 {self.number+=1;} }, KeyCode::Down=>{ if self.choice==4 && self.number>0 {self.number-=1;} },
  KeyCode::Char('+')|KeyCode::Char('=')=>self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET)), KeyCode::Char('-')=>self.bet=(self.bet-10).max(MIN_BET),
  KeyCode::Enter=>{ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return GameAction::None;}
    let roll=ctx.rng.gen_range(0i64..=36); let red = matches!(roll,1|3|5|7|9|12|14|16|18|19|21|23|25|27|30|32|34|36);
    let (win,mult,label) = match self.choice { 0 => (roll!=0 && red,2,"Красное"), 1 => (roll!=0 && !red,2,"Чёрное"), 2 => (roll!=0 && roll%2==0,2,"Чёт"), 3 => (roll%2==1,2,"Нечёт"), 4 => (roll==self.number,36, "Число"), _=>(false,0,"") };
    let returned = if win {self.bet*mult}else{0}; if win && self.choice==4 { let _=ctx.profile.unlock("wheel_strike"); } if self.bet>=1000 { let _=ctx.profile.unlock("high_roller"); }
    ctx.profile.balance+=returned; let mut msg=format!("Выпало: {} {} | ставка: {} — {}", roll, if roll==0{"(zero)"} else if red{"красное"} else {"чёрное"}, label, if win{format!("выигрыш ${returned}")}else{"проигрыш".into()});
    let ev=ctx.profile.record("roulette",self.bet,returned); for m in ev.messages{msg.push_str(" | "); msg.push_str(&m);} self.msg=msg; }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 🎡 Рулетка "); let inner=b.inner(area); f.render_widget(b,area);
  let opts=["Красное x2","Чёрное x2","Чёт x2","Нечёт x2","Число x36"];
  let mut lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}",profile.balance,self.bet)),Line::from(""),Line::from(format!("Ставка: {}{}", opts[self.choice], if self.choice==4 {format!(" (число {})",self.number)} else {"".into()})),Line::from(""),Line::from(self.msg.clone()),Line::from(""),Line::from("←/→ тип ставки | ↑/↓ число (для числа) | Enter спин | +/- ставка | q меню")];
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
