// A tiny server: / gives a random value, /sum adds up its data, /add adds one item and gives the count.
use rand::{rngs::SmallRng, Rng, SeedableRng};
use std::collections::BTreeMap;
use std::io::{Read, Write};
use std::net::TcpListener;
use std::sync::{Arc, Mutex};

struct State {
    rng: SmallRng,
    data: BTreeMap<u64, u64>,
}

fn main() {
    let data = (1..=2000).map(|i| (i, i * 7)).collect();
    let state = Arc::new(Mutex::new(State { rng: SmallRng::from_entropy(), data }));
    for stream in TcpListener::bind("0.0.0.0:3000").unwrap().incoming() {
        let (Ok(mut stream), state) = (stream, state.clone()) else { continue };
        std::thread::spawn(move || {
            let mut buf = [0u8; 2048];
            let n = stream.read(&mut buf).unwrap_or(0);
            let asked = String::from_utf8_lossy(&buf[..n]).to_string();
            let mut s = state.lock().unwrap();
            let body = match asked.split(' ').nth(1) {
                Some("/sum") => format!("{}:{}\n", s.data.len(), s.data.iter().map(|(k, v)| k ^ v).sum::<u64>()),
                Some("/add") => {
                    let next = s.data.len() as u64 + 1;
                    s.data.insert(next, 1);
                    format!("{}\n", s.data.len())
                }
                _ => format!("{:016x}{:016x}\n", s.rng.gen::<u64>(), s.rng.gen::<u64>()),
            };
            drop(s);
            let _ = write!(stream, "HTTP/1.0 200 OK\r\nContent-Length: {}\r\n\r\n{}", body.len(), body);
        });
    }
}
