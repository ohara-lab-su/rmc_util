#!/usr/bin/env bash
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
# Build the pinned upstream serial PuReMD shared library.
set -euo pipefail
revision=7276c1545a029ae438f0a6bbc2f4a2147822695c
root=$(cd -- "$(dirname -- "$0")" && pwd -P)
: "${PUREMD_ROOT:?Source ~/pubRemod/env_puremd.sh first}"
: "${MKLROOT:?Source ~/pubRemod/env_puremd.sh first}"
test "$(readlink "$PUREMD_ROOT")" = "PuReMD-$revision"
archive="$root/PuReMD-$revision.zip"
printf '%s  %s\n' 604fe7471ec9416a0170bcc1f2dee05666e1ab82477cc64fce04f65305738c9d "$archive" | sha256sum -c -

export CPATH="$MKLROOT/include"
export LIBRARY_PATH="$MKLROOT/lib/intel64"
cd "$PUREMD_ROOT"
if [ ! -x config.status ]; then
    sha256sum --quiet -c "$root/PuReMD-$revision.sources.sha256"
    autoreconf -ivf
    CC=gcc CXX=g++ ./configure --enable-serial=yes --enable-openmp=no \
        --enable-shared --disable-static
fi
expected="'--enable-serial=yes' '--enable-openmp=no' '--enable-shared' '--disable-static' 'CC=gcc' 'CXX=g++'"
if [ "$(./config.status --config)" != "$expected" ]; then
    printf '%s\n' 'Existing PuReMD configuration differs from the pinned serial build.' >&2
    exit 1
fi
make -j2 lib/libpuremd.la
readelf -d lib/.libs/libpuremd.so | grep -E 'SONAME|NEEDED'
report=$(ldd -r lib/.libs/libpuremd.so 2>&1)
printf '%s\n' "$report"
if grep -Ei 'not found|undefined symbol' <<< "$report"; then exit 1; fi
sha256sum lib/.libs/libpuremd.so
