fn main() -> std::io::Result<()> {
    let mut terminal = casino_royale::ui::setup_terminal()?;
    let result = casino_royale::app::run(&mut terminal);
    casino_royale::ui::restore_terminal(&mut terminal)?;
    result
}
