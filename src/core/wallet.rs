pub const START_BALANCE: i64 = 1000;
pub const MIN_BET: i64 = 10;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum BetError {
    TooSmall,
    TooLarge,
    Invalid,
}

pub fn validate_bet(bet: i64, balance: i64, min_bet: i64) -> Result<i64, BetError> {
    if bet <= 0 { return Err(BetError::Invalid); }
    if bet < min_bet { return Err(BetError::TooSmall); }
    if bet > balance { return Err(BetError::TooLarge); }
    Ok(bet)
}

pub fn apply_payout(balance: &mut i64, bet: i64, returned: i64) {
    // balance was already debited by bet in games that do so; but to keep simple:
    // we use model: deduct bet before game, add returned after.
    let _ = bet;
    *balance += returned;
}

pub fn deduct_bet(balance: &mut i64, bet: i64) -> Result<(), BetError> {
    if bet > *balance { return Err(BetError::TooLarge); }
    *balance -= bet;
    Ok(())
}
