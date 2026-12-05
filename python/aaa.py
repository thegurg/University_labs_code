
MASK = 0xFFF

SBOX = [2, 0, 6, 5, 1, 7, 3, 4]
INV_SBOX = [SBOX.index(i) for i in range(8)]

# Один мастер-ключ на 12 бит
SECRET_KEY = 0xA53

# Выбранная входная разность
DELTA_X = 0x009

# Ожидаемая разность перед вторым S-box
DELTA_U = 0x260


def binary(value):
    return format(value, "012b")


def chunks(value):
    b = binary(value)
    return " ".join(b[i:i + 3] for i in range(0, 12, 3))


def show(label, value):
    print(f"{label:<35} {chunks(value)}  (0x{value:03X})")


def xor(a, b):
    return a ^ b


def substitute(value, box):
    result = 0

    for shift in (9, 6, 3, 0):
        part = (value >> shift) & 7
        result |= box[part] << shift

    return result


def show_substitution(value):
    result = 0

    print("  Работа четырёх S-box:")

    for shift in (9, 6, 3, 0):
        part = (value >> shift) & 7
        substituted = SBOX[part]

        print(
            f"  {part:03b} -> {substituted:03b}"
        )

        result |= substituted << shift

    return result


def rol5(value):
    return ((value << 5) | (value >> 7)) & MASK


def ror5(value):
    return ((value >> 5) | (value << 7)) & MASK


def encrypt(plaintext, key, verbose=False):
    state = plaintext

    if verbose:
        print("\n========== ШИФРОВАНИЕ ==========")
        show("Открытый текст:", plaintext)
        show("Мастер-ключ K:", key)

    for round_number in range(1, 3):
        if verbose:
            print(f"\n--- Раунд {round_number} ---")

        before = state
        state = xor(state, key)

        if verbose:
            show("Состояние до XOR:", before)
            show("Ключ K:", key)
            show("После XOR:", state)

            print("\nПодстановка S-box:")

        state = show_substitution(state) if verbose else substitute(
            state, SBOX
        )

        if verbose:
            show("После S-box:", state)

        state = rol5(state)

        if verbose:
            show("После циклического ROL5:", state)

    before = state
    state = xor(state, key)

    if verbose:
        print("\n--- Финальный XOR ---")
        show("Состояние до XOR:", before)
        show("Тот же мастер-ключ K:", key)
        show("Итоговый шифртекст:", state)
        print("===============================\n")

    return state


def partial_decrypt_last_round(ciphertext, key):
    state = ciphertext ^ key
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

    print("\n========== DDT ==========")
    print("ΔX | " + " ".join(f"{i:2}" for i in range(8)))

    for dx, row in enumerate(table):
        print(f"{dx:02} | " + " ".join(f"{v:2}" for v in row))

    print("\nВыбранные переходы:")
    print("001 -> 010 : 2/8")
    print("001 -> 011 : 2/8")
    print("Вероятность двух выбранных переходов: 1/16")


def generate_pairs(key):
    pairs = []

    for x in range(4096):
        x2 = x ^ DELTA_X

        if x < x2:
            y1 = encrypt(x, key)
            y2 = encrypt(x2, key)

            pairs.append((x, x2, y1, y2))

    return pairs


def show_characteristic_example(pairs, key):
    print("\n========== ПРИМЕР ПАРЫ ==========")

    for x1, x2, y1, y2 in pairs:
        u1 = partial_decrypt_last_round(y1, key)
        u2 = partial_decrypt_last_round(y2, key)

        if (u1 ^ u2) == DELTA_U:
            show("Открытый текст X1:", x1)
            show("Открытый текст X2:", x2)
            show("Входная разность ΔX:", x1 ^ x2)

            show("Шифртекст Y1:", y1)
            show("Шифртекст Y2:", y2)

            show("После частичного обратного раунда U1:", u1)
            show("После частичного обратного раунда U2:", u2)
            show("Полученная разность:", u1 ^ u2)

            print("Пара соответствует выбранной характеристике.")
            return

    print("Подходящая пара не найдена.")


def differential_attack(pairs):
    print("\n========== ДИФФЕРЕНЦИАЛЬНАЯ АТАКА ==========")

    print("Перебираем кандидатов мастер-ключа: 0x000–0xFFF")
    print("Для каждого кандидата частично обращаем последний раунд.")
    print("Проверяем ожидаемую разность ΔU =", binary(DELTA_U))

    scores = [0] * 4096

    for guess in range(4096):
        for _, _, c1, c2 in pairs:
            u1 = partial_decrypt_last_round(c1, guess)
            u2 = partial_decrypt_last_round(c2, guess)

            if (u1 ^ u2) == DELTA_U:
                scores[guess] += 1

    ranked = sorted(
        range(4096),
        key=lambda key: scores[key],
        reverse=True
    )

    print("\nПервые кандидаты по количеству совпадений:")

    for candidate in ranked[:10]:
        print(
            f"K = {candidate:012b} "
            f"(0x{candidate:03X}) "
            f"| совпадений: {scores[candidate]}"
        )

    print("\nПроверяем кандидатов на известных парах...")

    for candidate in ranked:
        valid = True

        for x1, x2, y1, y2 in pairs:
            if encrypt(x1, candidate) != y1:
                valid = False
                break

            if encrypt(x2, candidate) != y2:
                valid = False
                break

        if valid:
            return candidate, scores[candidate], ranked.index(candidate) + 1

    return None, 0, 0


def main():
    print("========================================")
    print(" ДИФФЕРЕНЦИАЛЬНЫЙ КРИПТОАНАЛИЗ SPN")
    print("========================================")

    print("\nПАРАМЕТРЫ:")
    print("Размер блока: 12 бит")
    print("Количество раундов: 2")
    print("Размер S-box: 3 бита")
    print("Количество S-box: 4")
    print("Перестановка: ROL5")
    print("Количество мастер-ключей: 1")

    show("Мастер-ключ K (контрольный):", SECRET_KEY)
    show("Входная разность ΔX:", DELTA_X)
    show("Ожидаемая разность ΔU:", DELTA_U)

    plaintext = 0b101110010101

    encrypt(plaintext, SECRET_KEY, verbose=True)

    print_ddt()

    print("\nСоздание пар открытых текстов...")
    pairs = generate_pairs(SECRET_KEY)

    print("Количество пар:", len(pairs))

    show_characteristic_example(pairs, SECRET_KEY)

    recovered, score, rank = differential_attack(pairs)

    print("\n========== РЕЗУЛЬТАТ ==========")

    if recovered is None:
        print("Ключ не удалось восстановить.")
        return

    show("Восстановленный мастер-ключ:", recovered)

    print("Позиция кандидата в рейтинге:", rank)
    print("Количество совпадений:", score)

    print("\nКонтрольная проверка:")
    print(
        "Совпадает с контрольным ключом:",
        recovered == SECRET_KEY
    )

    print("Проверка всех пар: успешно")


if __name__ == "__main__":
    main()

