use std::io;
use std::time::Duration;
use crossterm::event::{self, Event, KeyCode, KeyEventKind};
use ratatui::prelude::*;
use ratatui::widgets::{Block, Borders, Clear, List, ListItem, ListState, Paragraph, Wrap};
use crate::core::{profile::Profile, save, rng::RngWrap};
use crate::games::{self, GameAction, GameSession, PlayContext};
use crate::ui::Tui;

enum Screen {
    Menu,
    Game(Box<dyn GameSession>),
    Stats,
    Achievements,
    Challenges,
}

pub fn run(terminal: &mut Tui) -> io::Result<()> {
    let mut profile = save::load();
    let mut rng = RngWrap::new();
    let mut screen = Screen::Menu;
    let mut menu_state = ListState::default();
    menu_state.select(Some(0));
    let games = games::all_games();
    let mut status = String::from("Добро пожаловать в CASINO ROYALE (Rust)!");
    let mut show_quit = false;

    loop {
        terminal.draw(|f| {
            let area = f.size();
            let chunks = Layout::default().direction(Direction::Vertical)
                .constraints([Constraint::Length(3), Constraint::Min(5), Constraint::Length(3)])
                .split(area);
            let header = Paragraph::new(format!(" CASINO ROYALE  |  Баланс: ${}  |  Игр: {}  |  Достижений: {}/{}", profile.balance, games.len(), profile.achievements.len(), crate::core::achievements::ACHIEVEMENTS.len()))
                .block(Block::default().borders(Borders::ALL).title(" 🎰 Casino Royale "));
            f.render_widget(header, chunks[0]);

            match &screen {
                Screen::Menu => {
                    let items: Vec<ListItem> = games.iter().map(|g| {
                        let st = profile.stat(g.id);
                        ListItem::new(format!("{:<20}  {:<10}  игр:{:<4} профит:${}", g.name, g.category.name(), st.plays, st.profit))
                    }).collect();
                    let list = List::new(items)
                        .block(Block::default().borders(Borders::ALL).title(" Меню игр (Enter — играть, S — статы, A — достижения, C — задания, Q — выход) "))
                        .highlight_style(Style::default().fg(Color::Yellow).add_modifier(Modifier::BOLD))
                        .highlight_symbol(">> ");
                    f.render_stateful_widget(list, chunks[1], &mut menu_state);
                }
                Screen::Game(sess) => {
                    sess.render(f, chunks[1], &profile);
                }
                Screen::Stats => {
                    let mut lines = vec![Line::from(format!("Баланс: ${}   Крупнейший выигрыш: ${}", profile.balance, profile.biggest)), Line::from("")];
                    for g in &games {
                        let st = profile.stat(g.id);
                        if st.plays > 0 {
                            let wr = (st.wins as f64 / st.plays as f64 * 100.0) as i64;
                            lines.push(Line::from(format!("{:<20} игр {:<4} побед {:<4} ({}%) профит ${}", g.name, st.plays, st.wins, wr, st.profit)));
                        }
                    }
                    if lines.len() == 2 { lines.push(Line::from("Пока нет сыгранных игр.")); }
                    lines.push(Line::from("")); lines.push(Line::from("Esc/q — назад"));
                    f.render_widget(Paragraph::new(lines).block(Block::default().borders(Borders::ALL).title(" Статистика ")).wrap(Wrap{trim:false}), chunks[1]);
                }
                Screen::Achievements => {
                    let mut lines = Vec::new();
                    for a in crate::core::achievements::ACHIEVEMENTS {
                        let ok = if profile.has_achievement(a.id) {"[x]"} else {"[ ]"};
                        lines.push(Line::from(format!("{} {} — {}", ok, a.name, a.desc)));
                    }
                    lines.push(Line::from("")); lines.push(Line::from("Esc/q — назад"));
                    f.render_widget(Paragraph::new(lines).block(Block::default().borders(Borders::ALL).title(" Достижения ")).wrap(Wrap{trim:false}), chunks[1]);
                }
                Screen::Challenges => {
                    let mut lines = vec![Line::from(format!("Дата: {}", profile.challenges.date)), Line::from("")];
                    for item in &profile.challenges.items {
                        let mark = if item.done {"[x]"} else {"[ ]"};
                        lines.push(Line::from(format!("{} {} (награда ${})", mark, crate::core::challenges::challenge_desc(item), item.reward)));
                    }
                    lines.push(Line::from("")); lines.push(Line::from("Esc/q — назад"));
                    f.render_widget(Paragraph::new(lines).block(Block::default().borders(Borders::ALL).title(" Задания ")).wrap(Wrap{trim:false}), chunks[1]);
                }
            }

            let footer = Paragraph::new(status.clone()).block(Block::default().borders(Borders::ALL).title(" Статус "));
            f.render_widget(footer, chunks[2]);

            if show_quit {
                let area = crate::ui::layout::centered_rect(40, 20, area);
                f.render_widget(Clear, area);
                f.render_widget(Paragraph::new("Выйти? (y/n)\nСейв сохранится.").block(Block::default().borders(Borders::ALL).title(" Выход ")), area);
            }
        })?;

        if event::poll(Duration::from_millis(100))? {
            if let Event::Key(key) = event::read()? {
                if key.kind != KeyEventKind::Press { continue; }
                if show_quit {
                    match key.code { KeyCode::Char('y')|KeyCode::Char('Y')|KeyCode::Enter => { let _ = save::save(&profile); return Ok(()); }, _ => { show_quit=false; status="Отмена выхода".into(); } }
                    continue;
                }
                match &mut screen {
                    Screen::Menu => match key.code {
                        KeyCode::Char('q')|KeyCode::Char('Q') => { show_quit = true; }
                        KeyCode::Down | KeyCode::Char('j') => { let i = menu_state.selected().unwrap_or(0); let n = (i+1).min(games.len().saturating_sub(1)); menu_state.select(Some(n)); }
                        KeyCode::Up | KeyCode::Char('k') => { let i = menu_state.selected().unwrap_or(0); let n = i.saturating_sub(1); menu_state.select(Some(n)); }
                        KeyCode::Enter => { let i = menu_state.selected().unwrap_or(0); if let Some(g) = games.get(i) { screen = Screen::Game(games::create_session(g.id)); status = format!("Игра: {}", g.name); } }
                        KeyCode::Char('s')|KeyCode::Char('S') => { screen = Screen::Stats; }
                        KeyCode::Char('a')|KeyCode::Char('A') => { screen = Screen::Achievements; }
                        KeyCode::Char('c')|KeyCode::Char('C') => { screen = Screen::Challenges; }
                        _ => {}
                    },
                    Screen::Game(sess) => {
                        let mut ctx = PlayContext { profile: &mut profile, rng: &mut rng };
                        let action = sess.handle_key(key, &mut ctx);
                        drop(ctx);
                        match action {
                            GameAction::QuitToMenu => { let _ = save::save(&profile); screen = Screen::Menu; status = "Возврат в меню (сейв сохранён)".into(); }
                            GameAction::Message(m) => { status = m; let _ = save::save(&profile); }
                            GameAction::None => { let _ = save::save(&profile); }
                        }
                    }
                    Screen::Stats | Screen::Achievements | Screen::Challenges => match key.code {
                        KeyCode::Esc | KeyCode::Char('q') | KeyCode::Enter => { screen = Screen::Menu; }
                        _ => {}
                    }
                }
            }
        }
    }
}
