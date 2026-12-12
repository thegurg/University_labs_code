fn main() {
    //let sbox: [usize; 8] = [2, 0, 6, 5, 1, 7, 3, 4];

    //let plaintext = [0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 0, 1];

    let key = [1, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1, 1];

    let k1 = &key[0..6];
    let k2 = &key[6..12];

    println!("{:?}", k1);
    println!("{:?}", k2);
}
