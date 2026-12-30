#!/bin/bash

set -e

cd /toothris-www/run
echo "915f6f8bf309a512e53faa98503c1978  artificial_sweetener.xm" | md5sum -c

# stackless-python2
cd /toothris-www/setup/aur/stackless-python2
git apply /toothris-www/setup/stackless-python2/the.patch
digest=59060d16abbf0c53eeed8cfe09fb4a84e4f39a59fbfbdef0b51bab35ce8c5199
sed -i -e 's/^source=.*/source=(stackless-279.tar.gz)/' \
       -e "s/^md5sums=.*/sha256sums=($digest)/" \
       -e 's|/stackless-.*-export"|/stackless-"*/|' PKGBUILD
makepkg -sc --noconfirm
yes | sudo pacman -U stackless-python2-2.7.9-1-x86_64.pkg.tar.xz
rm stackless-python2-2.7.9-1-x86_64.pkg.tar.xz

# python2-rabbyt
cd /toothris-www/setup/aur/python2-rabbyt
makepkg -sc --noconfirm
sudo pacman -U --noconfirm python2-rabbyt-0.8.3-2-x86_64.pkg.tar.xz
rm python2-rabbyt-0.8.3-2-x86_64.pkg.tar.xz

# toothris
git config --global url.file:///toothris-www/toothris.git.insteadOf \
    https://github.com/toothris/toothris
cd /toothris-www/toothris.git/pkg/archlinux
makepkg -sc --noconfirm
sudo pacman -U --noconfirm toothris-1.0.1-1-any.pkg.tar.xz
rm toothris-1.0.1-1-any.pkg.tar.xz

# libxmp
cd /toothris-www/setup/aur/libxmp
git apply /toothris-www/setup/libxmp/the.patch
makepkg -sc --noconfirm
sudo pacman -U --noconfirm libxmp-4.3.9-1-x86_64.pkg.tar.xz
rm libxmp-4.3.9-1-x86_64.pkg.tar.xz

# xmp
cd /toothris-www/setup/aur/xmp
git apply /toothris-www/setup/xmp/the.patch
makepkg -sc --noconfirm
sudo pacman -U --noconfirm xmp-4.0.10-1-x86_64.pkg.tar.xz
rm xmp-4.0.10-1-x86_64.pkg.tar.xz

# ffmpeg-libfdk_aac
cd /toothris-www/setup/aur/ffmpeg-libfdk_aac
git apply /toothris-www/setup/ffmpeg-libfdk_aac/the.patch
makepkg -sc --noconfirm
sudo pacman -U --noconfirm ffmpeg-libfdk_aac-1:2.7.2-4-x86_64.pkg.tar.xz
rm ffmpeg-libfdk_aac-1:2.7.2-4-x86_64.pkg.tar.xz
