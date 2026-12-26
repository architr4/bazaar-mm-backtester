use std::fs::File;
use std::io::{BufRead, BufReader};
use std::path::Path;

fn main() {
    let path = Path::new("data/snapshots.jsonl");
    let file = match File::open(path) {
        Ok(f) => f,
        Err(e) => {
            eprintln!("could not open {}: {e}", path.display());
            return;
        }
    };

    let mut reader = BufReader::new(file);
    let mut line = String::new();
    let mut lines = 0usize;
    let mut item_hits = 0usize;

    loop {
        line.clear();
        match reader.read_line(&mut line) {
            Ok(0) => break,
            Ok(_) => {
                let trimmed = line.trim();
                if trimmed.is_empty() {
                    continue;
                }
                lines += 1;
                if trimmed.contains("\"item\"") {
                    item_hits += 1;
                }
            }
            Err(e) => {
                eprintln!("read error: {e}");
                break;
            }
        }
    }

    println!("snapshots: {lines} lines, {item_hits} with item field");
}
