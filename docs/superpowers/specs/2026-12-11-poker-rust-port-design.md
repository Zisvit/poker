# Poker/Casino Royale — Rust + Ratatui Port (Design)

## Goal
Переписать проект `/home/deb/Projects/poker` с Python на Rust, сохранив игровой смысл и полноту фич (полный порт 1:1 по логике), но с новым TUI-интерфейсом на `ratatui`.

## Confirmed decisions
- Scope: **полный порт** — все 37 игр + меню + профиль/баланс/статистика + достижения + задания + турнир/режимы, существующие в Python-версии.
- Формат: замена реализации **в том же репозитории** (`/home/deb/Projects/poker`, git history сохраняется).
- Интерфейс: **TUI на ratatui** (crossterm backend), не CLI-клон.
- Сейвы: **новый формат** (не совместим с `~/.casino_save.json`).
- Явное исключение из старого общего правила «ничего не удалять»: Python-исходники/артефакты удаляются как часть замены реализации по прямому запросу пользователя.

## Non-goals
- Не сохранять совместимость со старым JSON-сейвом.
- Не копировать Python CLI 1:1 пиксель-в-пиксель; важна эквивалентность правил/фич.
- Не добавлять сетевой режим/казино-онлайн.

## Architecture
Один Cargo crate (binary):

```text
Cargo.toml
src/
  main.rs            # terminal setup, event loop bootstrap
  app.rs             # App state machine, screen routing, input dispatch
  ui/
    mod.rs
    layout.rs        # common frames/footer/help
    menu.rs
    game_view.rs
    stats.rs
    widgets.rs       # cards/dice/reels/wheel helpers
  core/
    mod.rs
    profile.rs       # Profile, stats, streaks, progression
    save.rs          # SaveV2 JSON load/save (atomic)
    wallet.rs        # balance/bet validation/payout helpers
    rng.rs           # seeded/random RNG wrapper
    achievements.rs  # definitions + unlock checks
    challenges.rs    # daily/active challenges logic
    cards.rs         # Card/Deck/hand eval helpers
    dice.rs          # dice roll helpers
  games/
    mod.rs           # GameId/GameMeta/registry/trait
    slots.rs
    roulette.rs
    blackjack.rs
    holdem.rs
    craps.rs
    baccarat.rs
    video_poker.rs
    keno.rs
    sicbo.rs
    war.rs
    hilo.rs
    three_card_poker.rs
    red_dog.rs
    money_wheel.rs
    chuck_a_luck.rs
    scratch.rs
    horse_race.rs
    over_under_7.rs
    crown_anchor.rs
    dice_poker.rs
    dice_duel.rs
    spin_win.rs
    coin_flip.rs
    mini_roulette.rs
    high_card.rs
    rps.rs
    shell_game.rs
    bingo.rs
    darts.rs
    lottery.rs
    ladder.rs
    dragon_tiger.rs
    plinko.rs
    mines.rs
    crash.rs
    limbo.rs
    dice_sum.rs
tests/
  core_save.rs
  core_wallet.rs
  games_rules.rs
```

## Core model
- `Profile` (serde): `schema_version=2`, balance, totals, per-game stats, achievements unlocked, challenge state, settings, last_played.
- `SaveV2`: path `~/.casino_royale_rs.json` (home dir). Atomic save via temp file + rename.
- `Wallet`: enforces min bet / insufficient funds / payout application.
- `Rng`: wraps `rand` RNG; supports seeded mode for tests.
- Achievements/challenges: port existing Python rules to Rust functions with unit tests.

## TUI design
- Ratatui + crossterm fullscreen alternate screen.
- App screens/state machine:
  - `MainMenu` (game list grouped by category, balance/profile summary)
  - `Game` (active game session state)
  - `Stats` / `Achievements` / `Challenges` views
  - confirmation/exit popups
- Input: arrows/j/k navigation, Enter select, Esc/back, q quit (with confirm), numeric/text input where game requires.
- Footer shows context keys.

## Game porting strategy
- Define a common trait/interface:
  - metadata (`id`, display name, category, min bet)
  - stateful session (`new`, `handle_key/input`, `tick` optional, `render`, `is_finished/outcome`)
- Each of 37 games gets its own module with game-specific state and rule logic ported from Python.
- Shared helpers (cards/dice/wheel/reels) used where possible to reduce duplication.
- Registry returns all 37 games in menu order/categories matching current product.

## Game list (must all exist)
slots, roulette, blackjack, holdem, craps, baccarat, video_poker, keno, sicbo, war, hilo, three_card_poker, red_dog, money_wheel, chuck_a_luck, scratch, horse_race, over_under_7, crown_anchor, dice_poker, dice_duel, spin_win, coin_flip, mini_roulette, high_card, rps, shell_game, bingo, darts, lottery, ladder, dragon_tiger, plinko, mines, crash, limbo, dice_sum.

## Testing / verification
- `cargo fmt --check` (or fmt applied)
- `cargo test` passes (core + game rule tests)
- `cargo build` passes
- Smoke-run binary in terminal (`cargo run`) is a manual check; automated verification relies on tests/build.

## Migration / replacement steps
1. Add Rust project files (`Cargo.toml`, `src/`, tests, README).
2. Port core + TUI shell + registry.
3. Port all 37 games.
4. Remove Python implementation files no longer used.
5. Run verification and commit.

## Risks
- 37-game full port is large; risk of rule drift. Mitigation: port rules from Python source game-by-game, add deterministic tests for payout/decision logic.
- TUI + game-state complexity. Mitigation: simple state machine, shared widgets, keep game modules isolated.
- Save/profile schema bugs. Mitigation: versioned schema + load/save unit tests.
