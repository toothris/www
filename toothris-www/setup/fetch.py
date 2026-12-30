import base64
import hashlib
import json
import shutil
import subprocess
import tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SITE = Path('/site')
MIRROR = Path('/mirror')
ARCH = 'https://archive.archlinux.org/repos'


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def fetch(url, path, digest, *options):
    cache = Path('/cache') / digest
    algorithm = 'sha256' if len(digest) == 64 else 'sha1'
    if not cache.exists():
        run('curl', '-fsSL', '--retry', '4', '--proto', '=https',
            *options, '-o', cache, url)
    with cache.open('rb') as stream:
        actual = hashlib.file_digest(stream, algorithm).hexdigest()
    if actual != digest:
        cache.unlink()
        raise ValueError(f'{url}: expected {digest}, got {actual}')
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(cache, path)


def base(repository, digest):
    # The 2014-07-25 schema 1 manifest repeats its only layer.
    auth = 'https://auth.docker.io/token?service=registry.docker.io'
    scope = f'repository:{repository}:pull'
    token = json.loads(run('curl', '-fsS', f'{auth}&scope={scope}'))['token']
    url = f'https://registry-1.docker.io/v2/{repository}/blobs/sha256:'
    fetch(url + digest, Path('base.tar.gz'), digest,
          '-H', f'Authorization: Bearer {token}')
    Path('/arch').mkdir()
    run('tar', '-xzf', 'base.tar.gz', '--exclude=dev/*', '-C', '/arch')
    fetch('https://archive.debian.org/debian/pool/main/f/faketime/'
          'libfaketime_0.9.7-3_amd64.deb', Path('clock.deb'),
          '8bd396800da4e5ae05ef6ba9f4bacb4094c69d7299ba046422991bf0807c744e')
    run('dpkg-deb', '-x', 'clock.deb', 'clock')
    MIRROR.mkdir()
    shutil.copyfile('clock/usr/lib/x86_64-linux-gnu/faketime/'
                    'libfaketime.so.1', MIRROR / 'clock.so')


def packages():
    for line in Path('arch.lock').read_text().splitlines():
        if ' ' not in line:
            date = line
            index = {}
            continue
        name, value = line.split()
        if name.endswith('.db'):
            directory = f'{date}/{name[:-3]}/os/x86_64'
            path = MIRROR / directory / name
            fetch(f'{ARCH}/{directory}/{name}', path, value)
            with tarfile.open(path) as db:
                for item in db:
                    if not item.name.endswith('/desc'):
                        continue
                    fields = db.extractfile(item).read().decode().splitlines()

                    def field(key):
                        return fields[fields.index('%' + key + '%') + 1]

                    key = field('NAME'), field('VERSION')
                    index[key] = (directory, field('FILENAME'),
                                  field('SHA256SUM'))
        else:
            directory, filename, digest = index[name, value]
            relative = f'{directory}/{filename}'
            yield f'{ARCH}/{relative}', MIRROR / relative, digest


def checkout(repo, tag, commit, path):
    run('git', 'clone', '-q', '--depth=1', '-b', tag,
        f'https://github.com/{repo}.git', path)
    if run('git', '-C', path, 'rev-parse', 'HEAD') != commit:
        raise ValueError(f'{repo} tag {tag} moved')


def npm():
    roots = {'bootstrap': SITE / 'bootstrap.git', 'jquery': SITE / 'jquery',
             'global': SITE}
    modules = {}
    for line in Path('npm.lock').read_text().splitlines():
        depth = len(line) - len(line.lstrip())
        if not depth:
            parents = [roots[line]]
            continue
        version, checksum = line.split()
        name, number = version.split('@')
        parents = parents[:depth]
        target = parents[-1] / 'node_modules' / name
        parents.append(target)
        digest = base64.b64decode(checksum).hex()
        url = f'https://registry.npmjs.org/{name}/-/{name}-{number}.tgz'
        modules.setdefault((url, digest), []).append(target)

    def install(entry):
        (url, digest), paths = entry
        tarball = Path('npm') / digest
        fetch(url, tarball, digest)
        for path in paths:
            path.mkdir(parents=True, exist_ok=True)
            run('tar', 'xzf', tarball, '--warning=no-unknown-keyword',
                '--strip-components=1', '-C', path)

    with ThreadPoolExecutor() as pool:
        list(pool.map(install, modules.items()))


def download(item):
    fetch(*item)


def aur(name, commit, url, filename, digest):
    path = SITE / 'setup/aur' / name
    run('git', 'clone', '-q', f'https://aur.archlinux.org/{name}.git', path)
    run('git', '-C', path, 'checkout', '-q', commit)
    fetch(url, path / filename, digest)


base('toothris/archlinux',
     'c5edc879695ba392b729e571aa23dba4014e8e29192afa59b276bcd643e2873d')
with ThreadPoolExecutor() as pool:
    list(pool.map(download, packages()))
checkout('twbs/bootstrap', 'v3.3.4',
         'a10eb60bc0b07b747fa0c4ebd8821eb7307bd07f', SITE / 'bootstrap.git')
npm()
checkout('toothris/toothris', '1.0.1',
         '0db5902ee60637746eec85f348575e8ee2ac5f68', SITE / 'toothris.git')
fetch('https://raw.githubusercontent.com/toothris/toothris.github.io/'
      '00550e9485534ba1cae8e74d9e7e63bb8c0e67b0/cc-by-nc-sa.png',
      SITE / 'www/cc-by-nc-sa.png',
      '079cd8198ba31d37cac5e63c0b87f90d03216132ab02d58ebec4463c23b1cec7')

aur('stackless-python2', '3018124963a554d2355cd4ac1098c8ed78d414c1',
    'https://codeload.github.com/stackless-dev/stackless/tar.gz/'
    'd1783f6b137b07d06a4ed31493cdbb66d1c768f6', 'stackless-279.tar.gz',
    '59060d16abbf0c53eeed8cfe09fb4a84e4f39a59fbfbdef0b51bab35ce8c5199')
aur('python2-rabbyt', '68cebb07437c8b7caa7f02b9bcda36bd4598c960',
    'https://files.pythonhosted.org/packages/source/R/Rabbyt/'
    'Rabbyt-0.8.3.zip', 'Rabbyt-0.8.3.zip',
    '23ee10879f65be1bd2e916380df5531917d042dedf5cc0b573976ab4090a61f6')
aur('libxmp', 'd52c6b8d05486c9017fb767910e2bc6f32e656ae',
    'https://downloads.sourceforge.net/project/xmp/libxmp/4.3.9/'
    'libxmp-4.3.9.tar.gz', 'libxmp-4.3.9.tar.gz',
    '8acdcc7c4b97558b36279ec26fd03d3c34b4fed20e06a84fa0ce667816c78a95')
aur('xmp', '3ebe671182c91e9a3f45965af126f1b94d65d3c6',
    'https://downloads.sourceforge.net/project/xmp/xmp/4.0.10/'
    'xmp-4.0.10.tar.gz', 'xmp-4.0.10.tar.gz',
    'b6d45fef0dbdb4ad4948b9f82335cbfaf60eaec3a63cc9a0050a1e5cf7a65e3e')
aur('ffmpeg-libfdk_aac', '58cfdccebabf74ef87aa2e99aa7ef5d0a133b960',
    'https://ffmpeg.org/releases/ffmpeg-2.7.2.tar.bz2',
    'ffmpeg-2.7.2.tar.bz2',
    '7ceb7550ad628c526fa6c9ff23fdfb687a62f54d90c4a730998d8c2b417b9ef2')
