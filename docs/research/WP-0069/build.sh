#!/bin/bash
# Run offline. The test constructs data structs only. No CUPTI calls or device queries.
set -euo pipefail
umask 077
here="$(dirname "$(realpath "$0")")"
root="$HOME/eLedgerCare-Speed"
pkg="$root/WP-0066/venv/lib/python3.12/site-packages"
cu="$pkg/nvidia/cu13"
out="$root/WP-0069/chair"
test ! -e "$out/activity.so"
flags=(-std=c++17 -O2 -Wall -Wextra -Werror -fno-strict-aliasing -pthread
       -I"$cu/include" -I"$pkg/triton/backends/nvidia/include" "$here/activity.cpp"
       -Wl,-z,now -Wl,-rpath,"$cu/lib" -L"$cu/lib" -l:libcupti.so.13)
export TMPDIR="$out"
/usr/bin/g++ -DREADER_TEST "${flags[@]}" -o "$out/struct-check"
CUDA_VISIBLE_DEVICES='' "$out/struct-check"
/usr/bin/g++ -shared -fPIC "${flags[@]}" -o "$out/activity.so"
chmod 500 "$out/activity.so"
sha256sum "$out/activity.so" "$cu/lib/libcupti.so.13"
