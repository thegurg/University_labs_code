
import random


# ============================================================
# 1. НАСТРОЙКИ ШИФРА
# ============================================================

MASK = 0xFFF

SBOX = [2, 0, 6, 5, 1, 7, 3, 4]

K1 = 0xB3A
K2 = 0x5C7
K3 = 0x9E4


# ============================================================
# 2. ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ============================================================

def rotate_left(value, shift=5):
    return ((value << shift) | (value >> (12 - shift))) & MASK


def rotate_right(value, shift=5):
    return ((value >> shift) | (value << (12 - shift))) & MASK


def split_blocks(value):
    return [
        (value >> 9) & 7,
        (value >> 6) & 7,
        (value >> 3) & 7,
        value & 7
    ]


def join_blocks(blocks):
    result = 0

    for block in blocks:
        result = (result << 3) | block

    return result


# ============================================================
# 3. S-BOX И ОБРАТНЫЙ S-BOX
# ============================================================

def substitute(value):
    blocks = split_blocks(value)

    result = [SBOX[block] for block in blocks]

    return join_blocks(result)


def inverse_substitute(value):
    inverse_sbox = [0] * 8

    for i in range(8):
        inverse_sbox[SBOX[i]] = i

    blocks = split_blocks(value)

    result = [inverse_sbox[block] for block in blocks]

    return join_blocks(result)


# ============================================================
# 4. ШИФРОВАНИЕ
# ============================================================

def encrypt(plaintext):
    state = plaintext ^ K1

    # Первый раунд
    state = substitute(state)
    state = rotate_left(state)
    state ^= K2

    # Второй раунд
    state = substitute(state)
    state = rotate_left(state)

    # Финальный ключ
    state ^= K3

    return state & MASK


# ============================================================
# 5. РАСШИФРОВАНИЕ
# ============================================================

def decrypt(ciphertext):
    state = ciphertext ^ K3

    state = rotate_right(state)
    state = inverse_substitute(state)

    state ^= K2

    state = rotate_right(state)
    state = inverse_substitute(state)

    state ^= K1

    return state & MASK


# ============================================================
# 6. ПОСТРОЕНИЕ DDT
# ============================================================

def build_ddt():
    table = [[0 for _ in range(8)] for _ in range(8)]

    for dx in range(8):
        for x in range(8):
            dy = SBOX[x] ^ SBOX[x ^ dx]
            table[dx][dy] += 1

    return table


def print_ddt(table):
    print("\nDIFFERENTIAL DISTRIBUTION TABLE")
    print("     ", end="")

    for dy in range(8):
        print(f"{dy:3}", end="")

    print()

    for dx in range(8):
        print(f"{dx:3}  ", end="")

        for dy in range(8):
            print(f"{table[dx][dy]:3}", end="")

        print()


# ============================================================
# 7. ПОИСК ДИФФЕРЕНЦИАЛЬНОЙ ХАРАКТЕРИСТИКИ
# ============================================================

def find_best_transition(table):
    best = None
    best_count = 0

    for dx in range(1, 8):
        for dy in range(1, 8):
            count = table[dx][dy]

            if count > best_count:
                best_count = count
                best = (dx, dy)

    return best[0], best[1], best_count


# ============================================================
# 8. ГЕНЕРАЦИЯ ПАР ОТКРЫТЫХ ТЕКСТОВ
# ============================================================

def generate_pairs(delta_x, amount):
    pairs = []

    for _ in range(amount):
        plaintext1 = random.randint(0, MASK)
        plaintext2 = plaintext1 ^ delta_x

        ciphertext1 = encrypt(plaintext1)
        ciphertext2 = encrypt(plaintext2)

        pairs.append((
            plaintext1,
            plaintext2,
            ciphertext1,
            ciphertext2
        ))

    return pairs


# ============================================================
# 9. ВОССТАНОВЛЕНИЕ ФИНАЛЬНОГО КЛЮЧА K3
# ============================================================

def recover_k3(pairs, expected_difference):
    votes = [0] * 4096

    for _, _, ciphertext1, ciphertext2 in pairs:

        for guessed_key in range(4096):

            state1 = rotate_right(ciphertext1 ^ guessed_key)
            state2 = rotate_right(ciphertext2 ^ guessed_key)

            state1 = inverse_substitute(state1)
            state2 = inverse_substitute(state2)

            difference = state1 ^ state2

            if difference == expected_difference:
                votes[guessed_key] += 1

    best_key = max(range(4096), key=lambda key: votes[key])

    return best_key, votes[best_key], votes


# ============================================================
# 10. MAIN
# ============================================================

def main():

    print("========== SPN ENCRYPTION ==========")

    plaintext = 0x123
    ciphertext = encrypt(plaintext)

    print(f"Plaintext:  0x{plaintext:03X}")
    print(f"Ciphertext: 0x{ciphertext:03X}")
    print(f"Decrypted:  0x{decrypt(ciphertext):03X}")

    # DDT
    table = build_ddt()
    print_ddt(table)

    # Ищем лучшую характеристику одного S-box
    dx, dy, count = find_best_transition(table)

    print("\n========== DIFFERENTIAL ANALYSIS ==========")

    print(f"Input difference:  {dx:03b}")
    print(f"Output difference: {dy:03b}")
    print(f"Transition count:  {count}/8")

    # Повторяем выбранный переход для четырёх блоков
    delta_x = join_blocks([dx] * 4)
    delta_y = join_blocks([dy] * 4)

    # После первого S-box выполняется ROL 5
    expected_difference = rotate_left(delta_y)

    probability = (count / 8) ** 4

    print(f"\nPlaintext difference: 0x{delta_x:03X}")
    print(f"Expected difference after first permutation: "
          f"0x{expected_difference:03X}")
    print(f"Characteristic probability: {probability:.6f}")

    # Создаём пары
    pairs = generate_pairs(delta_x, 500)

    print(f"\nGenerated pairs: {len(pairs)}")

    # Ищем K3
    guessed_key, votes, all_votes = recover_k3(
        pairs,
        expected_difference
    )

    print("\n========== KEY RECOVERY ==========")

    print(f"Recovered K3: 0x{guessed_key:03X}")
    print(f"Votes: {votes}")

    print(f"Actual K3:    0x{K3:03X}")

    if guessed_key == K3:
        print("\nSUCCESS: Key recovered!")
    else:
        print("\nCandidate does not match the actual key.")
        print("Try increasing the number of pairs.")


if __name__ == "__main__":
    main()

