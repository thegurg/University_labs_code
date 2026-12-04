
MASK = 0xFFF

# Один S-box для обоих раундов
SBOX = [2, 0, 6, 5, 1, 7, 3, 4]

# Ключи (12 бит каждый)
K1 = 0xB3A
K2 = 0x5C7
K3 = 0x9E4


def rotate_left(value, shift=5):
    return ((value << shift) | (value >> (12 - shift))) & MASK


def rotate_right(value, shift=5):
    return ((value >> shift) | (value << (12 - shift))) & MASK


def substitute(value):
    result = 0

    for shift in (9, 6, 3, 0):
        block = (value >> shift) & 7
        result |= SBOX[block] << shift

    return result


def inverse_substitute(value):
    inverse = [0] * 8

    for i, output in enumerate(SBOX):
        inverse[output] = i

    result = 0

    for shift in (9, 6, 3, 0):
        block = (value >> shift) & 7
        result |= inverse[block] << shift

    return result


def encrypt(plaintext):
    state = plaintext ^ K1

    state = substitute(state)
    state = rotate_left(state)
    state ^= K2

    state = substitute(state)
    state = rotate_left(state)
    state ^= K3

    return state & MASK


def decrypt(ciphertext):
    state = ciphertext ^ K3

    state = rotate_right(state)
    state = inverse_substitute(state)
    state ^= K2

    state = rotate_right(state)
    state = inverse_substitute(state)
    state ^= K1

    return state & MASK


def build_ddt():
    table = [[0] * 8 for _ in range(8)]

    for dx in range(8):
        for x in range(8):
            dy = SBOX[x] ^ SBOX[x ^ dx]
            table[dx][dy] += 1

    return table


def print_ddt(table):
    print("\nDDT:")
    print("dx/dy", *range(8))

    for dx, row in enumerate(table):
        print(f"{dx:5}", *row)


def main():
    plaintext = 0x123

    ciphertext = encrypt(plaintext)
    decrypted = decrypt(ciphertext)

    print("=== SPN ENCRYPTION ===")
    print(f"Plaintext:  0x{plaintext:03X}")
    print(f"Ciphertext: 0x{ciphertext:03X}")
    print(f"Decrypted:  0x{decrypted:03X}")

    print("\n=== DIFFERENTIAL ANALYSIS ===")
    table = build_ddt()
    print_ddt(table)

    print("\n=== KEY PARAMETERS ===")
    print(f"K1: 0x{K1:03X}")
    print(f"K2: 0x{K2:03X}")
    print(f"K3: 0x{K3:03X}")


if __name__ == "__main__":
    main()

