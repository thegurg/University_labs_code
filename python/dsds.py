
MASK = 0xFFF

SBOX = [2, 0, 6, 5, 1, 7, 3, 4]

KEY = 0xA53

DELTA_X = 0b001000000000


def to_bin(value, width=12):
    return format(value, f"0{width}b")


def print_state(label, value):
    binary = to_bin(value)
    chunks = " ".join(binary[i:i + 3] for i in range(0, 12, 3))
    print(f"{label}: {chunks}  (0x{value:03X})")


def substitute(state):
    result = 0

    for shift in (9, 6, 3, 0):
        chunk = (state >> shift) & 0b111
        substituted = SBOX[chunk]
        result |= substituted << shift

    return result


def rotate_left_12(value, shift=5):
    shift %= 12
    return ((value << shift) | (value >> (12 - shift))) & MASK


def encrypt(plaintext, key, verbose=False):
    state = plaintext

    if verbose:
        print_state("Открытый текст", state)
        print_state("Ключ", key)

    for round_number in range(1, 3):
        if verbose:
            print(f"\n--- Раунд {round_number} ---")

        state ^= key

        if verbose:
            print_state("После XOR с ключом", state)

        state = substitute(state)

        if verbose:
            print_state("После S-box", state)

        state = rotate_left_12(state, 5)

        if verbose:
            print_state("После ROL5", state)

    return state


def build_ddt():
    table = [[0] * 8 for _ in range(8)]

    for dx in range(8):
        for x in range(8):
            dy = SBOX[x] ^ SBOX[x ^ dx]
            table[dx][dy] += 1

    return table


def print_ddt(table):
    print("\n=== DDT ===")
    print("ΔX | " + " ".join(f"{i:2}" for i in range(8)))
    print("-" * 32)

    for dx, row in enumerate(table):
        print(f"{dx:2}  | " + " ".join(f"{v:2}" for v in row))


def analyze_differential(key, delta_x):
    counts = [0] * 4096

    for plaintext in range(4096):
        c1 = encrypt(plaintext, key)
        c2 = encrypt(plaintext ^ delta_x, key)

        delta_y = c1 ^ c2
        counts[delta_y] += 1

    print("\n=== Дифференциальный анализ двух раундов ===")
    print_state("ΔX", delta_x)

    print("\nНаиболее частые выходные разности:")

    results = sorted(
        enumerate(counts),
        key=lambda item: item[1],
        reverse=True
    )

    for delta_y, count in results[:10]:
        if count == 0:
            break

        probability = count / 4096

        print(
            f"ΔY = {to_bin(delta_y)}  "
            f"({count}/4096 = {probability:.4f})"
        )


def main():
    print("=== Параметры SP-сети ===")
    print(f"S-box: {SBOX}")
    print_state("Ключ", KEY)
    print_state("ΔX", DELTA_X)

    plaintext = 0b101110010101

    print("\n=== Демонстрация шифрования ===")

    ciphertext = encrypt(plaintext, KEY, verbose=True)

    print("\n=== Результат ===")
    print_state("Шифртекст", ciphertext)

    ddt = build_ddt()
    print_ddt(ddt)

    analyze_differential(KEY, DELTA_X)


if __name__ == "__main__":
    main()

