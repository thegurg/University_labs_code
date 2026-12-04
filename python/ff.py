
import random

MASK = 0xFFF

SBOX = [2, 0, 6, 5, 1, 7, 3, 4]
INV_SBOX = [SBOX.index(i) for i in range(8)]

BLOCK_SIZE = 12

# Выбранная дифференциальная характеристика
DELTA_X = 0x009
DELTA_U = 0x260

# Три 12-битных раундовых ключа
def generate_keys():
    return tuple(random.randrange(4096) for _ in range(3))


def substitute(value, box):
    result = 0

    for shift in (9, 6, 3, 0):
        chunk = (value >> shift) & 7
        result |= box[chunk] << shift

    return result


def rol5(value):
    return ((value << 5) | (value >> 7)) & MASK


def ror5(value):
    return ((value >> 5) | (value << 7)) & MASK


def encrypt(plaintext, keys):
    k0, k1, k2 = keys

    state = plaintext ^ k0
    state = substitute(state, SBOX)
    state = rol5(state)

    state ^= k1
    state = substitute(state, SBOX)
    state = rol5(state)

    state ^= k2

    return state


def partial_decrypt(ciphertext, k2):
    state = ciphertext ^ k2
    state = ror5(state)
    state = substitute(state, INV_SBOX)

    return state


def decrypt_without_k0(ciphertext, k1, k2):
    state = partial_decrypt(ciphertext, k2)

    state ^= k1
    state = ror5(state)
    state = substitute(state, INV_SBOX)

    return state


def build_ddt():
    table = [[0] * 8 for _ in range(8)]

    for dx in range(8):
        for x in range(8):
            dy = SBOX[x] ^ SBOX[x ^ dx]
            table[dx][dy] += 1

    return table


def print_ddt():
    table = build_ddt()

    print("\n=== DDT ===")
    print("ΔX | " + " ".join(str(i) for i in range(8)))

    for dx, row in enumerate(table):
        print(f"{dx:2}  | " + " ".join(f"{v:2}" for v in row))


def generate_pairs(keys):
    pairs = []

    # Создаём все 2048 уникальных пар
    for plaintext1 in range(4096):
        plaintext2 = plaintext1 ^ DELTA_X

        if plaintext1 < plaintext2:
            ciphertext1 = encrypt(plaintext1, keys)
            ciphertext2 = encrypt(plaintext2, keys)

            pairs.append((
                plaintext1,
                plaintext2,
                ciphertext1,
                ciphertext2
            ))

    return pairs


def recover_last_key(pairs):
    print("\n=== Восстановление последнего ключа ===")

    scores = [0] * 4096

    for guess in range(4096):
        for _, _, c1, c2 in pairs:
            u1 = partial_decrypt(c1, guess)
            u2 = partial_decrypt(c2, guess)

            if (u1 ^ u2) == DELTA_U:
                scores[guess] += 1

    best_score = max(scores)

    candidates = [
        key for key in range(4096)
        if scores[key] == best_score
    ]

    print(f"Максимальное количество совпадений: {best_score}")
    print(f"Количество кандидатов: {len(candidates)}")

    return candidates


def recover_remaining_keys(pairs, candidates):
    print("\n=== Восстановление остальных ключей ===")

    p1, _, c1, _ = pairs[0]

    for k2 in candidates:
        for k1 in range(4096):

            # Восстанавливаем k0 из одной известной пары
            k0 = decrypt_without_k0(c1, k1, k2) ^ p1

            guessed_keys = (k0, k1, k2)

            # Проверяем ключ на всех известных парах
            valid = True

            for x1, x2, y1, y2 in pairs:
                if encrypt(x1, guessed_keys) != y1:
                    valid = False
                    break

                if encrypt(x2, guessed_keys) != y2:
                    valid = False
                    break

            if valid:
                return guessed_keys

    return None


def main():
    print("=== Дифференциальный криптоанализ SPN ===")

    secret_keys = generate_keys()

    print_ddt()

    print("\n=== Параметры атаки ===")
    print(f"ΔX: {DELTA_X:012b}")
    print(f"ΔU: {DELTA_U:012b}")
    print("Размер блока: 12 бит")
    print("Количество S-box: 4")
    print("Количество раундов: 2")

    pairs = generate_pairs(secret_keys)

    print(f"\nСгенерировано пар: {len(pairs)}")

    candidates = recover_last_key(pairs)

    recovered = recover_remaining_keys(pairs, candidates)

    print("\n=== Результат атаки ===")

    if recovered is None:
        print("Ключ не найден.")
        return

    print(f"K0: {recovered[0]:012b} ({recovered[0]:03X})")
    print(f"K1: {recovered[1]:012b} ({recovered[1]:03X})")
    print(f"K2: {recovered[2]:012b} ({recovered[2]:03X})")

    print("\n=== Проверка ===")
    print("Найденный ключ совпадает с исходным:",
          recovered == secret_keys)


if __name__ == "__main__":
    main()

