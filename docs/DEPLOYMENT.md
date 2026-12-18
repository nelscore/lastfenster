# LASTFENSTER 4.1 | Delivery guide

The runtime is a non-root static Go server with assets embedded at compile time. It has no database credentials or API keys. Data engineering runs separately before packaging. The image contains the historical snapshot only.

## Start with the published image

Download [Lastfenster-linux-amd64.tar.gz](https://lastfenster-nelsan.refreshingdate256.chatgpt.site/Lastfenster-linux-amd64.tar.gz). On a Docker Engine host with Linux AMD64 support, run these commands in the download directory.

```sh
docker image load -i Lastfenster-linux-amd64.tar.gz
docker run --rm -d --name lastfenster --read-only --cap-drop=ALL -p 127.0.0.1:8080:8080 lastfenster:4.1
curl --fail http://127.0.0.1:8080/healthz
docker stop lastfenster
```

Open http://127.0.0.1:8080/ before stopping it. A healthy server returns ok. The server exposes the generated public assets only.

## Build from source

From the project root, use Python 3.12 to package the snapshots before building. For refreshed analytics, complete the README rebuild first.

```sh
python deploy/package.py
docker compose config -q
docker compose up --build --detach
python deploy/smoke.py
docker compose down
```

For a daemon-free Linux AMD64 build with Go 1.24.6 and Python, run these commands instead.

```sh
sh deploy/image.sh
python deploy/check_image.py
```

The latter test runs the executable extracted from the locally built image. Only use it with a trusted local build. It does not exercise container isolation. The archive carries the same user, port and entrypoint as the Dockerfile. The build paths can produce different digests.

## GitHub Actions

The validation workflow runs on pushes, pull requests and manual dispatch. It rebuilds analytics, tests the UI, loads PostgreSQL twice, runs dbt and checks Microsoft schemas and TOM. Next it builds the Compose service and checks the HTTP responses before uploading the static release and compressed Docker image as a workflow artifact. A failed step prevents artifact publication. The daily workflow refreshes the two market CSV copies only. No automatic registry or public site publishing is configured.

For local TOM verification, install pythonnet and a .NET 8 runtime. Set DOTNET_ROOT to its installation folder and run sh deploy/tom.sh. The script checks the SHA-256 of the NuGet package before loading the metadata. Windows Desktop checks are in DESKTOP.md and acceptance.dax.
