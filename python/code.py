
MASK = 0xFFF

SBOX = [2, 0, 6, 5, 1, 7, 3, 4]


def xor12(a, b):
    return (a ^ b) & MASK


def substitute(state):
    result = 0

    for shift in (9, 6, 3, 0):
        chunk = (state >> shift) & 0b111
        result |= SBOX[chunk] << shift

    return result


def inverse_substitute(state):
    inverse = [0] * 8

    for i, value in enumerate(SBOX):
        inverse[value] = i

    result = 0

    for shift in (9, 6, 3, 0):
        chunk = (state >> shift) & 0b111
        result |= inverse[chunk] << shift

    return result


def permute(state):
    return ((state << 5) | (state >> 7)) & MASK


def inverse_permute(state):
    return ((state >> 5) | (state << 7)) & MASK


def encrypt(x, k1, k2, k3):
    state = xor12(x, k1)
    state = substitute(state)
    state = permute(state)

    state = xor12(state, k2)
    state = substitute(state)
    state = permute(state)

    state = xor12(state, k3)

    return state


def decrypt(y, k1, k2, k3):
    state = xor12(y, k3)
    state = inverse_permute(state)
    state = inverse_substitute(state)

    state = xor12(state, k2)
    state = inverse_permute(state)
    state = inverse_substitute(state)

    state = xor12(state, k1)

    return state


def calculate_difference(a, b):
    return a ^ b


def ddt():
    table = [[0] * 8 for _ in range(8)]

    for dx in range(8):
        for x in range(8):
            dy = SBOX[x] ^ SBOX[x ^ dx]
            table[dx][dy] += 1

    return table


def print_ddt():
    table = ddt()

    print("      ΔY")
    print("ΔX  ", *range(8))

    for dx, row in enumerate(table):
        print(f"{dx:02}   ", *row)


def encrypt_pair(x1, x2, k1, k2, k3):
    y1 = encrypt(x1, k1, k2, k3)
    y2 = encrypt(x2, k1, k2, k3)

    dx = calculate_difference(x1, x2)
    dy = calculate_difference(y1, y2)

    return dx, dy


def recover_k3(plaintext, ciphertext, k1, k2):
    state = xor12(plaintext, k1)
    state = substitute(state)
    state = permute(state)

    state = xor12(state, k2)
    state = substitute(state)
    state = permute(state)

    return xor12(ciphertext, state)


if __name__ == "__main__":
    print_ddt()

    k1 = 0x123
    k2 = 0x456
    k3 = 0x789

    x1 = 0x200
    x2 = 0x2FF

    y1 = encrypt(x1, k1, k2, k3)
    y2 = encrypt(x2, k1, k2, k3)

    print("\nEncryption:")
    print(f"X1 = {x1:012b}")
    print(f"X2 = {x2:012b}")
    print(f"Y1 = {y1:012b}")
    print(f"Y2 = {y2:012b}")

    dx, dy = encrypt_pair(x1, x2, k1, k2, k3)

    print("\nDifferences:")
    print(f"ΔX = {dx:012b}")
    print(f"ΔY = {dy:012b}")

    print("\nDecryption:")
    print(f"Recovered X1 = {decrypt(y1, k1, k2, k3):012b}")

    print("\nK3 recovery:")
    candidate = recover_k3(x1, y1, k1, k2)
    print(f"Real K3      = {k3:012b}")
    print(f"Recovered K3 = {candidate:012b}")

