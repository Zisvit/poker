use rand::rngs::StdRng;
use rand::{Rng, SeedableRng};

pub struct RngWrap {
    rng: StdRng,
}

impl RngWrap {
    pub fn new() -> Self {
        Self { rng: StdRng::from_entropy() }
    }

    pub fn seeded(seed: u64) -> Self {
        Self { rng: StdRng::seed_from_u64(seed) }
    }

    pub fn gen_range<T, R>(&mut self, range: R) -> T
    where
        T: rand::distributions::uniform::SampleUniform,
        R: rand::distributions::uniform::SampleRange<T>,
    {
        self.rng.gen_range(range)
    }

    pub fn gen_bool(&mut self, p: f64) -> bool {
        self.rng.gen_bool(p.clamp(0.0, 1.0))
    }

    pub fn shuffle<T>(&mut self, slice: &mut [T]) {
        use rand::seq::SliceRandom;
        slice.shuffle(&mut self.rng);
    }

    pub fn pick<'a, T>(&mut self, slice: &'a [T]) -> &'a T {
        use rand::seq::SliceRandom;
        slice.choose(&mut self.rng).expect("non-empty")
    }
}

impl Default for RngWrap {
    fn default() -> Self { Self::new() }
}
