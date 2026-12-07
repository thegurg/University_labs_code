package main

import "fmt"

// S-box (вариант 31): 3 бита на входе -> 3 бита на выходе
var sbox = []int{2, 0, 6, 5, 1, 7, 3, 4}

// xorBits выполняет XOR для двух битовых срезов одинаковой длины.
func xorBits(a, b []byte) []byte {
	res := make([]byte, len(a))
	for i := range a {
		res[i] = a[i] ^ b[i]
	}
	return res
}

// bitsToInt переводит срез битов (MSB первым) в обычное число.
// Пример: [1,0,1] -> 5
func bitsToInt(bits []byte) int {
	n := 0
	for _, bit := range bits {
		n = n*2 + int(bit)
	}
	return n
}

// intToBits переводит число в срез из size бит (MSB первым).
// Пример: 5, 3 -> [1,0,1]
func intToBits(v int, size int) []byte {
	res := make([]byte, size)
	for i := size - 1; i >= 0; i-- {
		res[i] = byte(v % 2)
		v = v / 2
	}
	return res
}

// rotl выполняет циклический сдвиг влево на k бит.
// Пример: [1,0,0,1,1,0], k=2 -> [0,1,1,0,1,0]
func rotl(bits []byte, k int) []byte {
	n := len(bits)
	if n == 0 {
		return []byte{}
	}
	k = ((k % n) + n) % n
	res := make([]byte, n)
	for i := 0; i < n; i++ {
		res[i] = bits[(i+k)%n]
	}
	return res
}

// feistelF реализует раундовую функцию F(R, K):
//  1. u = R XOR K
//  2. split u на две половины по 3 бита
//  3. пропустить каждую половину через S-box
//  4. склеить результат (6 бит)
//  5. ROTL2
func feistelF(r, k []byte) []byte {
	// 1) XOR с раундовым ключом
	u := xorBits(r, k)

	// 2) Два 3-битных блока
	left := u[:3]
	right := u[3:6]

	// 3) S-box подстановка
	s1 := sbox[bitsToInt(left)]
	s2 := sbox[bitsToInt(right)]

	// 4) Склейка обратно в 6 бит
	v := make([]byte, 0, 6)
	v = append(v, intToBits(s1, 3)...)
	v = append(v, intToBits(s2, 3)...)

	// 5) Доп. операция: циклический сдвиг влево на 2 бита
	return rotl(v, 2)
}

// encrypt выполняет 2 раунда сети Фейстеля для 12-битного блока.
// plaintext: 12 бит (L0 || R0)
// key: 12 бит (K1 || K2), по 6 бит на раунд
func encrypt(plaintext, key []byte) []byte {
	l := make([]byte, 6)
	r := make([]byte, 6)
	copy(l, plaintext[:6])
	copy(r, plaintext[6:12])

	keys := [][]byte{
		key[:6],   // K1
		key[6:12], // K2
	}

	for round := 0; round < 2; round++ {
		fOut := feistelF(r, keys[round])
		newL := make([]byte, 6)
		copy(newL, r)            // L_i = R_{i-1}
		newR := xorBits(l, fOut) // R_i = L_{i-1} XOR F(R_{i-1}, K_i)

		fmt.Printf("Раунд %d\n", round+1)
		fmt.Printf("  L%d = %v\n", round, l)
		fmt.Printf("  R%d = %v\n", round, r)
		fmt.Printf("  K%d = %v\n", round+1, keys[round])
		fmt.Printf("  F(R%d,K%d) = %v\n", round, round+1, fOut)
		fmt.Printf("  L%d = %v\n", round+1, newL)
		fmt.Printf("  R%d = %v\n", round+1, newR)
		fmt.Println()

		l, r = newL, newR
	}

	// После 2 раундов результат: (L2 || R2)
	ciphertext := make([]byte, 0, 12)
	ciphertext = append(ciphertext, l...)
	ciphertext = append(ciphertext, r...)
	return ciphertext
}

func main() {
	plaintext := []byte{0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 0, 1}
	key := []byte{1, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1, 1}

	fmt.Println("Plaintext:", plaintext)
	fmt.Println("Key:      ", key)
	fmt.Println("S-box:    ", sbox)
	fmt.Println()

	ciphertext := encrypt(plaintext, key)

	fmt.Println("Ciphertext:", ciphertext)
}
