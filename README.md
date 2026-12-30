# Toothris Homepage

Replay the recorded demo with [Toothris](https://github.com/toothris/toothris)
1.0.1 to build the gameplay video and [site](https://www.toothris.org).

## Local build

Use Docker with BuildKit for Linux on x86-64. Run these commands from
the repository root. Allow 15 GB of temporary space for the video.

Place your copy of "Artificial Sweetener" next to the Dockerfile as
`artificial_sweetener.xm` (MD5 `915f6f8bf309a512e53faa98503c1978`).
To recover it from a locally restored 2015 image, run

```sh
id=$(docker create --pull=never toothris/toothris-www:5 /bin/true)
docker cp "$id:/toothris-www/run/artificial_sweetener.xm" .
docker rm "$id"
```

Build the image and write the preview to `./preview/`.

```sh
docker build --platform linux/amd64 -t toothris-www:local .
docker run --network none --name toothris-preview \
    toothris-www:local bash -ec '
    install -d -o user -g user /var/tmp/toothris-www
    mkdir -p /etc/toothris-www
    echo URL=www.toothris.org > /etc/toothris-www/config.sh
    sudo -iu user /toothris-www/run/makevideo.sh
    sudo -iu user /toothris-www/run/makewww.sh
'
docker cp toothris-preview:/var/tmp/toothris-www/. ./preview/
docker rm toothris-preview
```

The Arch build runs offline after downloading the pinned inputs. Keep
the nesting in `toothris-www/setup/npm.lock`
when editing dependencies.

## Publishing

The original `run.sh` uses `toothris/toothris-www:5` and
force-pushes the generated site. Keep deployment keys out of the build
context.

Store the publishing configuration in `/etc/toothris-www/config.sh`.

```
URL='<<<www.toothris.org>>>'
GIT_REPO='<<<git@github.com:toothris/toothris.github.io.git>>>'
GIT_USER='<<<James T. Kirk>>>'
GIT_EMAIL='<<<kirk@enterprise.uss>>>'
ID_RSA_PUB='<<<public ssh rsa key to access to the git repo>>>'
ID_RSA='<<<private ssh rsa key to access to the git repo>>>'
```

## License

The contents of this repo is licensed under MIT License.

## Contact

Oleg Plakhotniuk: contact@toothris.org
