// A tiny server: / gives a random value, /sum adds up its data, /add adds one item and gives the count.
package main

import (
	"fmt"
	"math/rand"
	"net/http"
	"sync"
)

func main() {
	data, lock := map[int]int{}, sync.Mutex{}
	for i := 1; i <= 2000; i++ {
		data[i] = i * 7
	}
	http.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		fmt.Fprintf(w, "%016x%016x\n", rand.Uint64(), rand.Uint64())
	})
	http.HandleFunc("/sum", func(w http.ResponseWriter, r *http.Request) {
		lock.Lock()
		defer lock.Unlock()
		s := 0
		for k, v := range data {
			s += k ^ v
		}
		fmt.Fprintf(w, "%d:%d\n", len(data), s)
	})
	http.HandleFunc("/add", func(w http.ResponseWriter, r *http.Request) {
		lock.Lock()
		defer lock.Unlock()
		data[len(data)+1] = 1
		fmt.Fprintln(w, len(data))
	})
	http.ListenAndServe(":3000", nil)
}
