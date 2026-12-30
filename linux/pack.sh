#!/bin/bash
# Makes the package for Linux Mint, Ubuntu and Debian:  linux/pack.sh <perigree> <where to>
set -e
perigree=$(realpath "$1"); to=$(realpath -m "$2"); cd "$(dirname "$0")/.."
version=$(tr -d '[:space:]' < version.txt)
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
root="$work/stellar-chart"; opt="$root/opt/stellar-chart"
# The update button compares this with the newest release.
cp version.txt pack/version.txt
mkdir -p "$opt" "$root/DEBIAN" "$root/usr/share/applications" "$root/usr/share/icons/hicolor/512x512/apps" "$root/usr/share/doc/stellar-chart" "$root/usr/bin" "$to"
"$perigree" build --for linux app/desktop.peri --with pack --name "Stellar Chart" -o "$opt/chart"
cp linux/stellar-chart "$opt/"
cp linux/stellar-chart.desktop "$root/usr/share/applications/"
cp icon.png "$root/usr/share/icons/hicolor/512x512/apps/stellar-chart.png"
{ cat LICENSE; echo; cat DATA.md; for one in licenses/*.txt; do echo; echo "---- $one ----"; cat "$one"; done; } > "$root/usr/share/doc/stellar-chart/copyright"
ln -s /opt/stellar-chart/stellar-chart "$root/usr/bin/stellar-chart"
cat > "$root/DEBIAN/control" <<CONTROL
Package: stellar-chart
Version: $version
Section: education
Priority: optional
Architecture: amd64
Recommends: curl, pkexec | policykit-1
Installed-Size: $(du -sk "$root" | cut -f1)
Maintainer: courier-iot <courier-iot@users.noreply.github.com>
Description: Real stars and worlds to fly through
 A map of 109,401 real stars in three dimensions, with our solar system and
 the known planets of other stars at their true size.
CONTROL
find "$root" -type d -exec chmod 755 {} +
find "$root" -type f -exec chmod 644 {} +
chmod 755 "$opt/chart" "$opt/stellar-chart"
dpkg-deb --build --root-owner-group "$root" "$to/stellar-chart-v$version.deb"
