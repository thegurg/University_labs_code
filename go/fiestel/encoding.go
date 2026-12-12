package main

import (
	"fmt"
)

func fiestelFunc(sbox []int, r0 []byte, k1 []byte, l0 []byte) []byte {

	var u1 = []byte{}

	//k1 := key[:6]
	//k2 := key[6:12]

	for i := 0; i < len(k1); i++ {
		uBytes := k1[i] ^ r0[i]

		u1 = append(u1, uBytes)

	}
	fmt.Println(u1)

	uFirstSbox := u1[:3]
	uLastSbox := u1[3:6]
	fmt.Println(uFirstSbox)
	fmt.Println(uLastSbox)

	n1 := 0
	n2 := 0

	for j := 0; j < len(uFirstSbox); j++ {

		n1 = n1*2 + int(uFirstSbox[j])
		n2 = n2*2 + int(uLastSbox[j])

	}
	s1 := sbox[n1]
	s2 := sbox[n2]

	fmt.Println(s1)
	fmt.Println(s2)

	results1 := make([]byte, 3)
	results2 := make([]byte, 3)

	for x := 2; x >= 0; x-- {

		s1ToByte := s1 % 2
		s1 = s1 / 2

		s2ToByte := s2 % 2
		s2 = s2 / 2

		results1[x] = byte(s1ToByte)
		results2[x] = byte(s2ToByte)

	}
	fmt.Println(results1)
	fmt.Println(results2)

	sboxed := []byte{}

	sboxed = append(sboxed, results1...)
	sboxed = append(sboxed, results2...)

	fmt.Println(sboxed)

	sboxedSlice1 := sboxed[:2]
	sboxedSlice2 := sboxed[2:6]

	rotl2 := []byte{}

	//sboxed = append(sboxed, sboxedSlice1...)
	//sboxed = append(sboxed, sboxedSlice2...)

	rotl2 = append(rotl2, sboxedSlice2...)
	rotl2 = append(rotl2, sboxedSlice1...)

	//fmt.Println("after ROTL2 ",rotl2)

	l1 := r0

	r1 := []byte{}

	for y := 0; y < len(l0); y++ {
		z := l0[y] ^ rotl2[y]

		r1 = append(r1, z)

	}

	fmt.Println("l1 is = ", l1, ",  r1 is = ", r1)

	return rotl2

}

func main() {
	plaintext1 := []byte{0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 0, 1}
	sbox1 := []int{2, 0, 6, 5, 1, 7, 3, 4}
	key1 := []byte{1, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1, 1}

	k1 := key1[:6]

	r0 := plaintext1[6:12]
	l0 := plaintext1[:6]

	result := fiestelFunc(sbox1, r0, k1, l0)
	//fiestelFunc(sbox1 , plaintext1 , key1)
	fmt.Println("this is fresult", result)

	//fmt.Println(l0)

	//l(n) = r{n-1}
}
