FROM golang:1.24.6-alpine AS build
WORKDIR /build
COPY deploy/server.go ./
COPY deploy/public/ ./public/
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /lastfenster server.go
FROM scratch
COPY --from=build /lastfenster /lastfenster
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/lastfenster"]
