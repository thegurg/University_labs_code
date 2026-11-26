#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Дифференциальный криптоанализ двухраундовой 12-битной SP-сети.

В этой версии используется ОДИН 12-битный ключ K во всех раундах:
    K1 = K2 = K3 = K

Структура раунда:
    X -> X xor K -> 4 параллельных 3-битных S-блока -> rotl5

Шифрование:
    C = rotl5( S( rotl5( S(P xor K) ) xor K ) ) xor K

S-блок:
    S = [2, 0, 6, 5, 1, 7, 3, 4]
"""

from __future__ import annotations


# ---------------------------------------------------------------------------
# Параметры
# ---------------------------------------------------------------------------

SBOX = [2, 0, 6, 5, 1, 7, 3, 4]

INV_SBOX = [0] * 8
for _i, _v in enumerate(SBOX):
    INV_SBOX[_v] = _i

BLOCK_BITS = 12
MASK = (1 << BLOCK_BITS) - 1
ROT = 5

# Демонстрационный ключ. В реальной атаке он неизвестен.
K = 0x123


# ---------------------------------------------------------------------------
# Базовые операции
# ---------------------------------------------------------------------------

def split3(x: int) -> list[int]:
    """Разбить 12-битное слово на четыре 3-битных группы."""
    return [(x >> (9 - 3 * i)) & 0x7 for i in range(4)]


def join3(parts: list[int]) -> int:
    """Собрать 12-битное слово из четырех 3-битных групп."""
    x = 0
    for v in parts:
        x = (x << 3) | (v & 0x7)
    return x


def sbox_layer(x: int) -> int:
    """Применить S-блок к каждой из четырех 3-битных групп."""
    return join3([SBOX[v] for v in split3(x)])


def inv_sbox_layer(x: int) -> int:
    """Применить обратный S-блок к каждой из четырех 3-битных групп."""
    return join3([INV_SBOX[v] for v in split3(x)])


def rotl12(x: int, n: int = ROT) -> int:
    """Циклический сдвиг влево 12-битного слова."""
    n %= BLOCK_BITS
    return ((x << n) | (x >> (BLOCK_BITS - n))) & MASK


def rotr12(x: int, n: int = ROT) -> int:
    """Циклический сдвиг вправо 12-битного слова."""
    n %= BLOCK_BITS
    return ((x >> n) | (x << (BLOCK_BITS - n))) & MASK


def fmt12(x: int) -> str:
    """12 бит с пробелами по 3 бита: 001 001 001 001."""
    bits = f"{x & MASK:012b}"
    return f"{bits[0:3]} {bits[3:6]} {bits[6:9]} {bits[9:12]}"


def fmt3(x: int) -> str:
    """3 бита: 110."""
    return f"{x & 0x7:03b}"


def encrypt(p: int, k: int = K) -> int:
    """Два раунда SP-сети плюс финальный XOR с тем же ключом K."""
    x = p ^ k
    x = sbox_layer(x)
    x = rotl12(x)

    x ^= k
    x = sbox_layer(x)
    x = rotl12(x)

    return x ^ k


def encryption_steps(p: int, k: int = K) -> list[tuple[str, int]]:
    """Все промежуточные состояния при шифровании одного текста."""
    x = p
    steps: list[tuple[str, int]] = [("P", x)]

    x ^= k
    steps.append(("xor K", x))

    x = sbox_layer(x)
    steps.append(("S", x))

    x = rotl12(x)
    steps.append(("rotl5", x))

    x ^= k
    steps.append(("xor K", x))

    x = sbox_layer(x)
    steps.append(("S", x))

    x = rotl12(x)
    steps.append(("rotl5", x))

    x ^= k
    steps.append(("xor K = C", x))

    return steps


# ---------------------------------------------------------------------------
# DDT
# ---------------------------------------------------------------------------

def build_ddt() -> list[list[int]]:
    """
    DDT[a][b] = #{x in {0..7}: S(x) xor S(x xor a) == b}.

    Для каждого a перебираются все 8 значений x, поэтому
    вероятность перехода a -> b равна DDT[a][b] / 8.
    """
    table = [[0] * 8 for _ in range(8)]
    for a in range(8):
        for x in range(8):
            b = SBOX[x] ^ SBOX[x ^ a]
            table[a][b] += 1
    return table


DDT = build_ddt()


def print_ddt() -> None:
    print("DDT: строки — входная разность ΔA, столбцы — выходная ΔB")
    print("Значение в клетке — количество x из 8 (вероятность = count / 8)")
    print()
    print("ΔA\\ΔB   " + "   ".join(fmt3(b) for b in range(8)))
    for a in range(8):
        row = "   ".join(f"{DDT[a][b]:>3d}" for b in range(8))
        print(f" {fmt3(a)}    {row}")
    print()


def best_outputs(a: int) -> list[int]:
    """Все выходные разности с максимальным count для данной входной."""
    row = DDT[a]
    maximum = max(row)
    return [b for b, count in enumerate(row) if count == maximum]


def print_ddt_example() -> None:
    """Разбор примера ΔA = 110 и того, как получается ΔX."""
    a = 0b110
    print("Пример чтения DDT: ΔA = 110")
    print("ΔB:    " + "   ".join(fmt3(b) for b in range(8)))
    print("count: " + "   ".join(f"{DDT[a][b]:>3d}" for b in range(8)))
    print("P:     " + "   ".join(f"{DDT[a][b] / 8:>3.2f}" for b in range(8)))
    print()

    best = best_outputs(a)
    print(f"Максимальный count в строке ΔA=110: {DDT[a][best[0]]}")
    print("Лучшие ΔB: " + ", ".join(fmt3(b) for b in best))
    print(f"ΔB = 110: count = {DDT[a][0b110]} — такой переход невозможен")
    print()

    print("Если активен только первый S-блок и ΔA = 110, то:")
    print(f"  ΔX = 110 000 000 000 = {fmt12(a << 9)}")
    for b in best:
        delta_b = b << 9
        delta_after_rot = rotl12(delta_b)
        print(
            f"  ΔB = {fmt3(b)} -> "
            f"ΔB_полное = {fmt12(delta_b)} -> "
            f"rotl5 = {fmt12(delta_after_rot)}"
        )
    print()


def print_manual_sbox_example() -> None:
    """Ручной пример отбора 3-битного ключа по одному S-блоку."""
    p = 0b100
    pp = 0b010
    delta_a = p ^ pp
    delta_b = SBOX[p] ^ SBOX[pp]

    print("Ручной пример для одного S-блока (по схеме из методички):")
    print(f"  p   = {fmt3(p)}")
    print(f"  p'  = {fmt3(pp)}")
    print(f"  ΔA  = {fmt3(delta_a)}")
    print(f"  S(p)  = {fmt3(SBOX[p])}")
    print(f"  S(p') = {fmt3(SBOX[pp])}")
    print(f"  ΔB  = {fmt3(delta_b)}")
    print()

    print("Перебор 3-битного ключа k:")
    print("   k    p^k   p'^k   S(p^k)  S(p'^k)  S^S'  подходит?")
    for k in range(8):
        a = p ^ k
        b = pp ^ k
        sa = SBOX[a]
        sb = SBOX[b]
        diff = sa ^ sb
        ok = diff == delta_b
        print(
            f"  {fmt3(k)}  {fmt3(a)}   {fmt3(b)}    "
            f"{fmt3(sa)}     {fmt3(sb)}     {fmt3(diff)}   "
            f"{'да' if ok else 'нет'}"
        )

    candidates = [
        k for k in range(8)
        if (SBOX[p ^ k] ^ SBOX[pp ^ k]) == delta_b
    ]
    print()
    print("Кандидаты k: " + ", ".join(fmt3(k) for k in candidates))
    print("Одной пары мало: осталось два кандидата.")
    print("Вторая пара с другой разностью сузит множество до одного.")
    print()


# ---------------------------------------------------------------------------
# Выбранные пары и характеристики
# ---------------------------------------------------------------------------

# Во всех парах одна и та же входная разность:
#   DeltaP = 0x249 = 001 001 001 001 = [1, 1, 1, 1]
DELTA_P = 0x249

# Пары: (P, P', ожидаемая DeltaV на входе второго S-слоя).
#
# DeltaV = rotl5(DeltaB), где DeltaB — разность после первого S-слоя.
PAIRS = [
    # Характеристика 1: во всех S-блоках переход 1 -> 2.
    # DeltaB = 010 010 010 010 = 0x492
    # DeltaV = rotl5(0x492) = 0x249
    (0x123, 0x36A, 0x249),

    # Характеристика 2: во всех S-блоках переход 1 -> 3.
    # DeltaB = 011 011 011 011 = 0x6db
    # DeltaV = rotl5(0x6db) = 0xb6d
    (0x5B0, 0x7F9, 0xB6D),

    # Характеристика 3: во всех S-блоках переход 1 -> 6.
    # DeltaB = 110 110 110 110 = 0xdb6
    # DeltaV = rotl5(0xdb6) = 0x6db
    (0x807, 0xA4E, 0x6DB),
]


def first_round_output_difference(p: int, pp: int, k: int = K) -> int:
    """Разность после первого S-слоя (до rotl5)."""
    return sbox_layer(p ^ k) ^ sbox_layer(pp ^ k)


def second_round_input_difference(p: int, pp: int, k: int = K) -> int:
    """Разность на входе второго S-слоя (после первого rotl5)."""
    return rotl12(first_round_output_difference(p, pp, k))


# ---------------------------------------------------------------------------
# Печать трассировки
# ---------------------------------------------------------------------------

def print_pair_trace(p: int, pp: int, k: int = K) -> None:
    """Показать шифрование P и P' по шагам."""
    left = encryption_steps(p, k)
    right = encryption_steps(pp, k)

    print("{:<12} {:<16} {:<16} {:<16}".format("шаг", "P", "P'", "разность"))
    print("-" * 64)
    for (label, x), (_, y) in zip(left, right):
        print(f"{label:<12} {fmt12(x):<16} {fmt12(y):<16} {fmt12(x ^ y):<16}")
    print()


def print_attack_check(p: int, pp: int, expected_dv: int, k3: int) -> None:
    """Показать, как проверяется один кандидат K3."""
    c = encrypt(p)
    cp = encrypt(pp)

    u = rotr12(c ^ k3)
    up = rotr12(cp ^ k3)

    v = inv_sbox_layer(u)
    vp = inv_sbox_layer(up)

    print(f"Проверка кандидата K3 = 0x{k3:03x} = {fmt12(k3)}")
    print(f"  C          = {fmt12(c)}")
    print(f"  C'         = {fmt12(cp)}")
    print(f"  C xor K3   = {fmt12(c ^ k3)}")
    print(f"  rotr5(...) = {fmt12(u)}")
    print(f"  invS(...)  = {fmt12(v)}")
    print(f"  V xor V'   = {fmt12(v ^ vp)}")
    print(f"  DeltaV     = {fmt12(expected_dv)}")
    print(f"  совпало:   {(v ^ vp) == expected_dv}")
    print()


# ---------------------------------------------------------------------------
# Атака
# ---------------------------------------------------------------------------

def attack(pairs: list[tuple[int, int, int]], k: int = K) -> list[int]:
    """
    Перебор K3.

    Для каждого кандидата:
        U = rotr5(C xor K3)     — выход второго S-слоя
        V = invS(U)             — вход второго S-слоя
    и проверяем:
        V xor V' == DeltaV
    """
    candidates = list(range(1 << BLOCK_BITS))

    for index, (p, pp, expected_dv) in enumerate(pairs, start=1):
        c = encrypt(p, k)
        cp = encrypt(pp, k)

        print(f"Пара {index}:")
        print(f"  P  = 0x{p:03x} = {fmt12(p)}")
        print(f"  P' = 0x{pp:03x} = {fmt12(pp)}")
        print(f"  DeltaP = 0x{p ^ pp:03x} = {fmt12(p ^ pp)}")
        print(f"  C  = 0x{c:03x} = {fmt12(c)}")
        print(f"  C' = 0x{cp:03x} = {fmt12(cp)}")
        print(f"  DeltaC = 0x{c ^ cp:03x} = {fmt12(c ^ cp)}")
        print(f"  ожидаемая DeltaV = 0x{expected_dv:03x} = {fmt12(expected_dv)}")

        next_candidates = []
        for k3 in candidates:
            u = rotr12(c ^ k3)
            up = rotr12(cp ^ k3)
            v = inv_sbox_layer(u)
            vp = inv_sbox_layer(up)

            if (v ^ vp) == expected_dv:
                next_candidates.append(k3)

        candidates = next_candidates
        print(f"  осталось кандидатов K3: {len(candidates)}")
        for k3 in candidates:
            print(f"    0x{k3:03x} = {fmt12(k3)}")
        print()

    return candidates


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main() -> None:
    print("=" * 72)
    print("Двухраундовая 12-битная SP-сеть")
    print("Один ключ во всех раундах: K1 = K2 = K3 = K")
    print(f"K = 0x{K:03x} = {fmt12(K)}")
    print("=" * 72)
    print()

    print_ddt()
    print_ddt_example()
    print_manual_sbox_example()

    print("Трассировка шифрования первой пары:")
    print_pair_trace(PAIRS[0][0], PAIRS[0][1])
    print("Проверка характеристик выбранных пар:")
    for p, pp, expected_dv in PAIRS:
        delta_b = first_round_output_difference(p, pp)
        delta_v = second_round_input_difference(p, pp)
        print(f"  P=0x{p:03x}, P'=0x{pp:03x}")
        print(f"    DeltaB = 0x{delta_b:03x} = {fmt12(delta_b)}")
        print(f"    DeltaV = 0x{delta_v:03x} = {fmt12(delta_v)}")
        assert delta_v == expected_dv
    print()

    survivors = attack(PAIRS)

    print("=" * 72)
    print("Итог:")
    print(f"  фактический K3 = 0x{K:03x} = {fmt12(K)}")
    print(f"  найдено кандидатов: {len(survivors)}")
    for k3 in survivors:
        print(f"    0x{k3:03x} = {fmt12(k3)}")
    print("=" * 72)
    print()

    print_attack_check(PAIRS[0][0], PAIRS[0][1], PAIRS[0][2], K)

    assert survivors == [K]


if __name__ == "__main__":
    main()
