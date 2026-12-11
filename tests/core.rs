use casino_royale::core::{wallet, challenges, profile};

#[test]
fn wallet_validate() {
    assert!(wallet::validate_bet(10, 100, 10).is_ok());
    assert!(wallet::validate_bet(5, 100, 10).is_err());
    assert!(wallet::validate_bet(200, 100, 10).is_err());
}

#[test]
fn challenges_generate_three() {
    let c = challenges::generate_challenges("2026-12-11");
    assert_eq!(c.items.len(), 3);
    assert_eq!(c.date, "2026-12-11");
}

#[test]
fn profile_default_balance() {
    let p = profile::Profile::new();
    assert!(p.balance >= 0);
}
