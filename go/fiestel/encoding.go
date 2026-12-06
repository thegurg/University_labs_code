package main

import (
	"fmt"
)

func main()  {
	//var sbox = []int{2,0,6,5,1,7,3,4}
	//fmt.Println(sbox)
	plaintext := [12]byte{0,1,0,1,1,0,1,0,1,0,0,1}
	key := [12]byte{1,0,1,0,1,0,1,1,0,0,1,1}

    //l0 := plaintext[0:6]
	r0 := plaintext[6:12]

	var u1 = []byte{}

	k1 := key[:6]
	//k2 := key[6:12]

	for i := 0; i < len(k1); i++ {
		uBytes := k1[i] ^ r0[i]

		u1 = append(u1, uBytes )
		
	}
	fmt.Println(u1)
	
	uFirstSbox := u1[:3]
	uLastSbox := u1[3:6]
	fmt.Println(uFirstSbox)
	fmt.Println(uLastSbox)

	for j := 0; j < len(uFirstSbox); j++ {
		
			//bullshit := uFirstSbox[j * 2 + j]
			//dogshit := uLastSbox[j * 2 + j]

			bullshit := uFirstSbox[j] + uFirstSbox[j]
			dogshit := uLastSbox[j] + uLastSbox[j]


			fmt.Println(bullshit)
			fmt.Println(dogshit)

	}

}
