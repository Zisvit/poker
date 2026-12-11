use crossterm::event::{KeyCode,KeyEvent}; use ratatui::prelude::*; use ratatui::widgets::{Block,Borders,Paragraph,Wrap};
use crate::core::{profile::Profile,rng::RngWrap,wallet::{MIN_BET,deduct_bet}};
use crate::games::{GameAction,GameCategory,GameMeta,GameSession,PlayContext};
pub struct MinesGame{bet:i64,msg:String,grid:[u8;25],revealed:[bool;25],mines:usize,cursor:usize,active:bool,safe_opened:i64}
impl MinesGame{pub fn new()->Self{Self{bet:MIN_BET,msg:"Enter начать (3 мины). Стрелки курсор, Space открыть, C забрать".into(),grid:[0;25],revealed:[false;25],mines:3,cursor:12,active:false,safe_opened:0}}}
impl MinesGame{ fn start(&mut self,ctx:&mut PlayContext<'_>){ if deduct_bet(&mut ctx.profile.balance,self.bet).is_err(){self.msg="Нет средств".into(); return;} self.grid=[0;25]; self.revealed=[false;25]; let mut placed=0; while placed<self.mines{ let i=ctx.rng.gen_range(0usize..25); if self.grid[i]==0{self.grid[i]=1; placed+=1;} } self.active=true; self.safe_opened=0; self.msg="Игра началась. Открывай безопасные клетки.".into(); }
 fn multiplier(&self)->f64{ let safe = (25-self.mines) as f64; let mut m=1.0; for i in 0..self.safe_opened { let rem_safe = safe - i as f64; let rem_total = 25.0 - i as f64; m *= rem_total/rem_safe; } (m*0.97*100.0).floor()/100.0 }
}
impl GameSession for MinesGame{ fn meta(&self)->GameMeta{GameMeta{id:"mines",name:"Мины",category:GameCategory::Arcade}}
 fn handle_key(&mut self,key:KeyEvent,ctx:&mut PlayContext<'_>)->GameAction{ match key.code{KeyCode::Esc|KeyCode::Char('q')=>return GameAction::QuitToMenu,
  KeyCode::Char('+')|KeyCode::Char('=')=>{if !self.active{self.bet=(self.bet+10).min(ctx.profile.balance.max(MIN_BET));}},
  KeyCode::Char('-')=>{if !self.active{self.bet=(self.bet-10).max(MIN_BET);}},
  KeyCode::Left=>{ if self.cursor%5>0{self.cursor-=1;} }, KeyCode::Right=>{ if self.cursor%5<4{self.cursor+=1;} },
  KeyCode::Up=>{ if self.cursor>=5{self.cursor-=5;} }, KeyCode::Down=>{ if self.cursor+5<25{self.cursor+=5;} },
  KeyCode::Enter=>{ if !self.active { self.start(ctx); } },
  KeyCode::Char('m')=>{ if !self.active { self.mines = match self.mines {3=>5,5=>10,_=>3}; self.msg=format!("Мин: {}",self.mines);} },
  KeyCode::Char('c')|KeyCode::Char('C')=>{ if self.active && self.safe_opened>0 { let ret = ((self.bet as f64)*self.multiplier()) as i64; ctx.profile.balance+=ret; let ev=ctx.profile.record("mines",self.bet,ret); self.msg=format!("Забрал ${ret} (x{:.2}, открыто {})", self.multiplier(), self.safe_opened); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.active=false; } },
  KeyCode::Char(' ')=>{ if self.active && !self.revealed[self.cursor] { self.revealed[self.cursor]=true; if self.grid[self.cursor]==1 { // boom
      for i in 0..25{self.revealed[i]=true;} let ev=ctx.profile.record("mines",self.bet,0); self.msg=format!("💥 Мина! Проигрыш ${}.",self.bet); for m in ev.messages{self.msg.push_str(" | "); self.msg.push_str(&m);} self.active=false;
    } else { self.safe_opened+=1; if self.safe_opened>=5 { let _=ctx.profile.unlock("mines_clean"); } self.msg=format!("Безопасно. Открыто {}. Текущий множитель x{:.2}. Space ещё / C забрать", self.safe_opened, self.multiplier()); } } }
  _=>{} } GameAction::None }
 fn render(&self,f:&mut Frame,area:Rect,profile:&Profile){ let b=Block::default().borders(Borders::ALL).title(" 💣 Мины "); let inner=b.inner(area); f.render_widget(b,area);
  let mut lines=vec![Line::from(format!("Баланс: ${}  Ставка: ${}  Мин: {}  Открыто: {}",profile.balance,self.bet,self.mines,self.safe_opened)),Line::from("")];
  for r in 0..5 { let mut row=String::new(); for c in 0..5 { let i=r*5+c; let ch = if self.revealed[i] { if self.grid[i]==1 {" * "} else {" · "} } else {" ▢ " }; if i==self.cursor { row.push_str(&format!("[{}]", ch.trim())); } else { row.push_str(ch); } row.push(' '); } lines.push(Line::from(row)); }
  lines.push(Line::from("")); lines.push(Line::from(self.msg.clone())); lines.push(Line::from("")); lines.push(Line::from("Enter старт | стрелки курсор | Space открыть | C забрать | m мины | q меню"));
  f.render_widget(Paragraph::new(lines).wrap(Wrap{trim:false}),inner); }
}
