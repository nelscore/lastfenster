// Daemon-free Docker save format using the same binary and settings as Dockerfile.
package main

import (
	"archive/tar"
	"bytes"
	"github.com/google/go-containerregistry/pkg/name"
	v1 "github.com/google/go-containerregistry/pkg/v1"
	"github.com/google/go-containerregistry/pkg/v1/empty"
	"github.com/google/go-containerregistry/pkg/v1/mutate"
	"github.com/google/go-containerregistry/pkg/v1/tarball"
	"log"
	"os"
)

func check(e error) {
	if e != nil {
		log.Fatal(e)
	}
}
func main() {
	data, e := os.ReadFile(os.Args[1])
	check(e)
	var buf bytes.Buffer
	w := tar.NewWriter(&buf)
	check(w.WriteHeader(&tar.Header{Name: "lastfenster", Mode: 0755, Size: int64(len(data))}))
	_, e = w.Write(data)
	check(e)
	check(w.Close())
	l, e := tarball.LayerFromReader(&buf)
	check(e)
	img, e := mutate.AppendLayers(empty.Image, l)
	check(e)
	cfg, e := img.ConfigFile()
	check(e)
	cfg.OS = "linux"
	cfg.Architecture = "amd64"
	cfg.Config = v1.Config{Entrypoint: []string{"/lastfenster"}, User: "65532:65532", ExposedPorts: map[string]struct{}{"8080/tcp": {}}}
	img, e = mutate.ConfigFile(img, cfg)
	check(e)
	tag, e := name.NewTag("lastfenster:4.1")
	check(e)
	check(tarball.WriteToFile(os.Args[2], tag, img))
}
