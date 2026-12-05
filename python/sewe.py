
# ============================================================
# 12-bit SPN: two-round differential cryptanalysis
# ============================================================

MASK = 0xFFF

SBOX = [2, 0, 6, 5, 1, 7, 3, 4]

# Учебный 12-битный ключ
K = 0xB3A

# Выбранная входная разность
DELTA_X = 0b001000000000


# ============================================================
# 1. S-BOX
# ============================================================

def substitute(state):
    result = 0

    for shift in (9, 6, 3, 0):
        block = (state >> shift) & 0b111
        result |= SBOX[block] << shift

    return result


def inverse_substitute(state):
    inverse = [0] * 8

    for i, value in enumerate(SBOX):
        inverse[value] = i

    result = 0

    for shift in (9, 6, 3, 0):
        block = (state >> shift) & 0b111
        result |= inverse[block] << shift

    return result


# ============================================================
# 2. PERMUTATION
# ============================================================

def rotate_left(state):
    return ((state << 5) | (state >> 7)) & MASK


def rotate_right(state):
    return ((state >> 5) | (state << 7)) & MASK


# ============================================================
# 3. ENCRYPTION
# ============================================================

def encrypt(plaintext, key):
    state = plaintext ^ key

    state = substitute(state)
    state = rotate_left(state)

    state ^= key

    state = substitute(state)
    state = rotate_left(state)

    return (state ^ key) & MASK


# ============================================================
# 4. DECRYPTION
# ============================================================

def decrypt(ciphertext, key):
    state = ciphertext ^ key

    state = rotate_right(state)
    state = inverse_substitute(state)

    state ^= key

    state = rotate_right(state)
    state = inverse_substitute(state)

    return (state ^ key) & MASK


# ============================================================
# 5. DIFFERENCE DISTRIBUTION TABLE
# ============================================================

def build_ddt():
    table = [[0] * 8 for _ in range(8)]

    for dx in range(8):
        for x in range(8):
            dy = SBOX[x] ^ SBOX[x ^ dx]
            table[dx][dy] += 1

    return table


def print_ddt(table):
    print("\nDDT")
    print("dx/dy", *[f"{i:3}" for i in range(8)])

    for dx, row in enumerate(table):
        print(f"{dx:5}", *[f"{v:3}" for v in row])


# ============================================================
# 6. PRINT DIFFERENTIAL TRANSITIONS
# ============================================================

def print_best_transitions(table):
    maximum = max(
        table[dx][dy]
        for dx in range(1, 8)
        for dy in range(8)
    )

    print("\nMaximum transition count:", maximum)

    for dx in range(1, 8):
        for dy in range(8):
            if table[dx][dy] == maximum:
                print(
                    f"DX={dx:03b} -> DY={dy:03b} "
                    f"P={maximum}/8"
                )


# ============================================================
# 7. GENERATE PLAINTEXT PAIRS
# ============================================================

def generate_pairs(key, delta_x, amount=100):
    pairs = []

    for plaintext in range(amount):
        plaintext_2 = plaintext ^ delta_x

        ciphertext_1 = encrypt(plaintext, key)
        ciphertext_2 = encrypt(plaintext_2, key)

        pairs.append((
            plaintext,
            plaintext_2,
            ciphertext_1,
            ciphertext_2
        ))

    return pairs


# ============================================================
# 8. MAIN
# ============================================================

def main():
    plaintext = 0x123

    print("========== SPN ==========")

    print(f"Key:       {K:012b}")
    print(f"Plaintext: {plaintext:012b}")

    ciphertext = encrypt(plaintext, K)
    recovered = decrypt(ciphertext, K)

    print(f"Ciphertext:{ciphertext:012b}")
    print(f"Decrypted: {recovered:012b}")

    print("\n========== DDT ==========")

    table = build_ddt()
    print_ddt(table)
    print_best_transitions(table)

    print("\n========== DIFFERENTIAL PAIRS ==========")

    print(f"Selected DX: {DELTA_X:012b}")

    pairs = generate_pairs(K, DELTA_X)

    for p1, p2, c1, c2 in pairs[:5]:
        print(f"\nP1 = {p1:012b}")
        print(f"P2 = {p2:012b}")
        print(f"C1 = {c1:012b}")
        print(f"C2 = {c2:012b}")
        print(f"DC = {c1 ^ c2:012b}")

    print(f"\nGenerated pairs: {len(pairs)}")


if __name__ == "__main__":
    main()

