from __future__ import annotations

import argparse
import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RSAKeys:
    p: int
    q: int
    n: int
    phi: int
    e: int
    d: int


def is_prime(n: int) -> bool:
    if n < 2:
        return False

    if n in (2, 3):
        return True

    if n % 2 == 0 or n % 3 == 0:
        return False

    limit = int(math.isqrt(n))
    i = 5

    while i <= limit:
        if n % i == 0 or n % (i + 2) == 0:
            return False

        i += 6

    return True


def generate_random_prime(a: int = 101, b: int = 499) -> int:
    arr = [i for i in range(a, b + 1) if is_prime(i)]

    if not arr:
        raise ValueError(f"No prime numbers available in range {a}..{b}")

    return random.choice(arr)


def gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b

    return abs(a)


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    if b == 0:
        return a, 1, 0

    g, x1, y1 = extended_gcd(b, a % b)

    return g, y1, x1 - (a // b) * y1


def mod_inverse(a: int, m: int) -> int:
    g, x, _ = extended_gcd(a, m)

    if g != 1:
        raise ValueError(f"No modular inverse exists for e={a} and phi={m}")

    return x % m


def choose_e(phi: int) -> int:
    e = 65537

    if e < phi and gcd(e, phi) == 1:
        return e

    for i in range(3, phi, 2):
        if gcd(i, phi) == 1:
            return i

    raise ValueError("Could not find valid e")


def generate_keys(p: int, q: int) -> RSAKeys:
    if p == q:
        raise ValueError("Prime numbers must be different")

    if not is_prime(p) or not is_prime(q):
        raise ValueError("Both values must be prime")

    n = p * q
    phi = (p - 1) * (q - 1)

    e = choose_e(phi)
    d = mod_inverse(e, phi)

    return RSAKeys(
        p=p,
        q=q,
        n=n,
        phi=phi,
        e=e,
        d=d
    )


def encrypt_message(text: str, e: int, n: int) -> list[int]:
    data = text.encode("utf-8")

    if any(i >= n for i in data):
        raise ValueError(
            "n is too small for UTF-8 bytes. Use larger primes."
        )

    arr = []

    for i in data:
        c = pow(i, e, n)
        arr.append(c)

    return arr


def decrypt_message(arr: list[int], d: int, n: int) -> str:
    data = bytes(pow(i, d, n) for i in arr)

    return data.decode("utf-8")


def format_ciphertext(arr: list[int]) -> str:
    return "[" + ", ".join(str(i) for i in arr) + "]"


def format_encrypted_text(arr: list[int]) -> str:
    return " ".join(str(i) for i in arr)


def print_step_by_step(text: str, arr: list[int], dec: str) -> None:
    print("\nStep-by-step conversion:")

    data = text.encode("utf-8")

    for j, (m, c) in enumerate(zip(data, arr), start=1):
        print(f"  byte {j}: m={m} -> c={c}")

    print("\nDecryption result:")
    print(f"  recovered text: {dec}")


def save_report(path: str, keys: RSAKeys, text: str, arr: list[int], dec: str) -> None:
    file = Path(path)

    file.write_text(
        "RSA Encryption & Decryption Report\n"
        f"Prime numbers: p={keys.p}, q={keys.q}\n"
        f"n = {keys.n}\n"
        f"phi(n) = {keys.phi}\n"
        f"Public key: (e, n) = ({keys.e}, {keys.n})\n"
        f"Private key: (d, n) = ({keys.d}, {keys.n})\n"
        f"Plaintext: {text}\n"
        f"Encrypted text: {format_encrypted_text(arr)}\n"
        f"Ciphertext: {format_ciphertext(arr)}\n"
        f"Decrypted text: {dec}\n",
        encoding="utf-8",
    )


def prompt_int(text: str) -> int:
    while True:
        x = input(text).strip()

        try:
            return int(x)

        except ValueError:
            print("Please enter a whole number")


def prompt_prime(name: str) -> int:
    while True:
        x = prompt_int(f"Enter prime number {name}: ")

        if is_prime(x):
            return x

        print(f"{x} is not prime. Try again.")


def prompt_message() -> str:
    return input("Enter plaintext message: ")


def build_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="RSA encryption and decryption simulator"
    )

    parser.add_argument(
        "--random",
        action="store_true",
        help="Generate random prime numbers"
    )

    parser.add_argument(
        "--p",
        type=int,
        help="First prime number"
    )

    parser.add_argument(
        "--q",
        type=int,
        help="Second prime number"
    )

    parser.add_argument(
        "--text",
        type=str,
        help="Plaintext message"
    )

    parser.add_argument(
        "--save",
        type=str,
        help="Save report file"
    )

    parser.add_argument(
        "--lower",
        type=int,
        default=101,
        help="Lower range for random prime"
    )

    parser.add_argument(
        "--upper",
        type=int,
        default=499,
        help="Upper range for random prime"
    )

    return parser.parse_args()


def resolve_inputs(args: argparse.Namespace) -> tuple[int, int, str]:

    if args.random:
        p = generate_random_prime(args.lower, args.upper)
        q = generate_random_prime(args.lower, args.upper)

        while q == p:
            q = generate_random_prime(args.lower, args.upper)

        text = args.text if args.text is not None else prompt_message()

        print(f"Generated primes: p={p}, q={q}")

        return p, q, text

    if args.p is not None and args.q is not None:
        text = args.text if args.text is not None else prompt_message()

        return args.p, args.q, text

    if not sys.stdin.isatty():

        p = generate_random_prime(args.lower, args.upper)
        q = generate_random_prime(args.lower, args.upper)

        while q == p:
            q = generate_random_prime(args.lower, args.upper)

        text = args.text if args.text is not None else "Hello RSA"

        print("Non-interactive session detected")
        print(f"Generated primes: p={p}, q={q}")

        return p, q, text

    print("RSA Encryption & Decryption Simulator")
    print("Choose an input mode:")
    print("1. Enter prime numbers manually")
    print("2. Generate random prime numbers")

    try:
        ch = input("Select 1 or 2: ").strip()

    except (EOFError, KeyboardInterrupt):
        print("\nNo input detected — defaulting to random primes")
        ch = "2"

    if ch == "2":
        p = generate_random_prime(args.lower, args.upper)
        q = generate_random_prime(args.lower, args.upper)

        while q == p:
            q = generate_random_prime(args.lower, args.upper)

        print(f"Generated primes: p={p}, q={q}")

    else:
        p = prompt_prime("p")
        q = prompt_prime("q")

    text = prompt_message()

    return p, q, text


def main() -> None:
    args = build_args()

    p, q, text = resolve_inputs(args)

    keys = generate_keys(p, q)

    arr = encrypt_message(text, keys.e, keys.n)

    dec = decrypt_message(arr, keys.d, keys.n)

    print("\nRSA Key Generation")

    print(f"Prime numbers used: p={keys.p}, q={keys.q}")
    print(f"n = p * q = {keys.n}")
    print(f"phi(n) = {keys.phi}")

    print(f"Public key (e, n) = ({keys.e}, {keys.n})")
    print(f"Private key (d, n) = ({keys.d}, {keys.n})")

    print("\nEncryption")
    print(f"Plaintext: {text}")
    print(f"Encrypted text: {format_encrypted_text(arr)}")
    print(f"Ciphertext: {format_ciphertext(arr)}")

    print("\nDecryption")
    print(f"Decrypted message: {dec}")

    print_step_by_step(text, arr, dec)

    if args.save:
        save_report(args.save, keys, text, arr, dec)

        print(f"\nReport saved to: {Path(args.save).resolve()}")


if __name__ == "__main__":
    main()