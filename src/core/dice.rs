use crate::core::rng::RngWrap;

pub fn roll_die(rng: &mut RngWrap) -> u8 { rng.gen_range(1u8..=6) }
pub fn roll_dice(rng: &mut RngWrap, n: usize) -> Vec<u8> { (0..n).map(|_| roll_die(rng)).collect() }
pub fn sum(dice: &[u8]) -> u16 { dice.iter().map(|&d| d as u16).sum() }
