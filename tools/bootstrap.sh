#!/usr/bin/env bash
# Build the pinned Linux x64 toolchain in a new directory.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
revision=$(<"$root/nimony.rev")
[[ $revision =~ ^[0-9a-f]{40}$ && $(uname -sm) == 'Linux x86_64' ]] || {
  echo 'Expected a full Nimony revision and Linux x86_64.' >&2; exit 1;
}
dest=${1:-$root/.tools}
mkdir -p "$dest"
cd "$dest"
if [[ -e nimony || -e nim-2.4.4 ]]; then
  echo 'Use a fresh directory; existing compiler trees are never replaced.' >&2; exit 1
fi
archive=nim-2.4.4-linux_x64.tar.xz
curl --fail --location --silent --show-error --retry 3 "https://nim-lang.org/download/$archive" -o "$archive"
printf '%s  %s\n' 8b6b8f7c633d2dd90051dbf22ab3b7cbac24a59d33dcf9a6426dceac2ac4ecd2 "$archive" | sha256sum --check
tar -xf "$archive"
export PATH="$PWD/nim-2.4.4/bin:$PATH"
git init -q nimony
cd nimony
git fetch -q --depth=1 https://github.com/nim-lang/nimony.git "$revision"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$revision"
nim c -d:release -o:bin/hastur src/hastur/hastur.nim
bin/hastur build all
bin/nimony --version
test -x bin/validator
printf 'NIMONY=%s/bin/nimony\n' "$PWD"
