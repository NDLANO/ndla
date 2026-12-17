#!/usr/bin/env sh
# Maven Central rate-limits GitHub's runners, so this fetches the Mill launcher's binary from Google's mirror of it
# before ./mill would go to Central. If the mirror fails, ./mill downloads it from Central as usual.
set -eu
cd "$(dirname "$0")"

# The launcher's dry run prints the URL it downloads from and the path it saves to.
{ read -r url; read -r dest; } <<EOF
$(MILL_TEST_DRY_RUN_LAUNCHER_SCRIPT=1 ./mill)
EOF
case "$url" in
  https://repo1.maven.org/maven2/*)
    if [ ! -s "$dest" ]; then
      mkdir -p "$(dirname "$dest")"
      if curl -fsSL -o "$dest.part" "https://maven-central.storage-download.googleapis.com/maven2/${url#https://repo1.maven.org/maven2/}"; then
        chmod +x "$dest.part"
        mv "$dest.part" "$dest"
      else
        rm -f "$dest.part"
      fi
    fi
    ;;
esac

for attempt in 1 2 3 4 5; do
  ./mill -i --version && exit 0
  sleep $((attempt * 5))
done
exit 1
