package main

import "fmt"

func main()  {
	//var sbox = []int{2,0,6,5,1,7,3,4}
	//fmt.Println(sbox)
	plaintext := [12]int{0,1,0,1,1,0,1,0,1,0,0,1}

    pervie := plaintext[0:6]

	posledniye := plaintext[6:12]

	fmt.Println(pervie)

	fmt.Println(posledniye)

}
