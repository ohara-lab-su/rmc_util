# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
# PuReMD runtime environment on zaiene-hpcs2024. Source with Bash.
export PUREMD_ROOT="$HOME/pubRemod/v7276c1545"
export PUREMD_LIBDIR="$PUREMD_ROOT/lib/.libs"
export MKLROOT="/opt/intel/oneapi/mkl/2023.2.0"

if [ ! -d "$PUREMD_ROOT" ] || [ ! -d "$MKLROOT/lib/intel64" ]; then
    printf '%s\n' "PuReMD source or the pinned MKL installation is missing." >&2
    return 1
fi
case "${LD_LIBRARY_PATH-}" in
    "$MKLROOT/lib/intel64"|"$MKLROOT/lib/intel64":*) ;;
    *) export LD_LIBRARY_PATH="$MKLROOT/lib/intel64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" ;;
esac
