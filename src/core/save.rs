use std::fs;
use std::io::Write;
use std::path::PathBuf;
use crate::core::profile::Profile;

pub fn save_path() -> PathBuf {
    if let Ok(home) = std::env::var("HOME") {
        return PathBuf::from(home).join(".casino_royale_rs.json");
    }
    PathBuf::from(".casino_royale_rs.json")
}

pub fn load() -> Profile {
    let path = save_path();
    let data = match fs::read(&path) { Ok(d) => d, Err(_) => return Profile::new() };
    match serde_json::from_slice::<Profile>(&data) {
        Ok(mut p) => { p.ensure_challenges(&crate::core::profile::today()); p }
        Err(_) => Profile::new(),
    }
}

pub fn save(profile: &Profile) -> std::io::Result<()> {
    let path = save_path();
    let dir = path.parent().unwrap_or_else(|| std::path::Path::new("."));
    let mut tmp = dir.to_path_buf();
    tmp.push(".casino_royale_rs.tmp");
    let data = serde_json::to_vec_pretty(profile).map_err(|e| std::io::Error::new(std::io::ErrorKind::Other, e))?;
    let mut f = fs::File::create(&tmp)?;
    f.write_all(&data)?;
    f.sync_all()?;
    fs::rename(tmp, path)?;
    Ok(())
}
