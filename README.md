# RSA Encryption & Decryption Simulator

This project is a simple Python console application that demonstrates RSA public-key cryptography without a GUI.

## Features

- Generate RSA public and private keys
- Accept plaintext input from the user
- Encrypt plaintext with the public key
- Decrypt ciphertext with the private key
- Display prime numbers, keys, encrypted message, and decrypted message
- Validate prime inputs
- Generate random primes
- Show step-by-step RSA calculations
- Save a report to a text file

## How It Works

The program uses the standard RSA steps:

- Choose two prime numbers, `p` and `q`
- Compute `n = p * q`
- Compute `phi(n) = (p - 1) * (q - 1)`
- Choose `e` so that `gcd(e, phi(n)) = 1`
- Compute `d` as the modular inverse of `e` modulo `phi(n)`
- Encrypt with `c = m^e mod n`
- Decrypt with `m = c^d mod n`

For the demo, the message is encoded as UTF-8 bytes and encrypted byte by byte.

## Run

From the project folder:

```bash
python rsa_simulator.py
```

## Example Options

Use random primes and provide text from the command line:

```bash
python rsa_simulator.py --random --text "Hello RSA"
```

Provide your own primes:

```bash
python rsa_simulator.py --p 61 --q 53 --text "Hello RSA"
```

Save the RSA report to a file:

```bash
python rsa_simulator.py --random --text "Hello RSA" --save report.txt
```