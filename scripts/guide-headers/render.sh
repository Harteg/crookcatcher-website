#!/bin/bash
# Renders guide headers (see make.py). Usage: render.sh [<slug> or <slug>.<lang> ...]; without any, all of them.
# Needs Google Chrome and ImageMagick (brew install imagemagick).
set -e
here=$(cd "$(dirname "$0")" && pwd)
export OUT="${OUT:-$here/../../static/images/blog}"
export TMP_HTML=$(mktemp -d)
python3 "$here/make.py" "$TMP_HTML"
one() {
	t=$(mktemp -d)
	"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
		--allow-file-access-from-files --virtual-time-budget=6000 --user-data-dir="$t/profile" \
		--hide-scrollbars --force-device-scale-factor=1 --window-size=1600,1000 \
		--screenshot="$t/o.png" "file://$TMP_HTML/$1.html" >/dev/null 2>&1 &
	p=$!
	# Chrome doesn't always exit by itself: wait for the file, then stop our own process.
	for i in $(seq 40); do [ -s "$t/o.png" ] && break; sleep .5; done
	sleep .5; kill $p 2>/dev/null; wait $p 2>/dev/null
	# Rendered taller than needed, because headless Chrome cuts off the bottom at the exact height.
	case "$1" in *.*) out="${1%.*}-header-${1##*.}" ;; *) out="$1-header" ;; esac
	magick "$t/o.png" -crop 1600x840+0+0 +repage "$OUT/$out.png" || echo "FAILED $1"
	# A magenta bar means that some text doesn't fit (see make.py).
	case "$(magick "$OUT/$out.png" -format '%[pixel:p{800,4}]' info:)" in *255,0,255*|*magenta*|*fuchsia*) echo "TEXT TOO LONG $1" ;; *) echo "$1" ;; esac
}
export -f one
if [ $# -eq 0 ]; then set -- $(cd "$TMP_HTML" && ls *.html | sed 's/\.html$//'); fi
printf '%s\n' "$@" | xargs -P 5 -I{} bash -c 'one {}'
