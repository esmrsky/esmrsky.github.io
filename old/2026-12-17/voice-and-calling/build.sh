#!/bin/sh
# Builds voice-and-calling/index.html from src/ (parts in file-name order).
cd "$(dirname "$0")" || exit 1
CSSV=$(shasum vc.css | cut -c1-8); JSV=$(shasum vc.js | cut -c1-8)
cat src/*.html | sed -e "s/{{CSSV}}/$CSSV/" -e "s/{{JSV}}/$JSV/" > index.html
python3 smartquotes.py index.html
echo "index.html: $(wc -w < index.html | tr -d ' ') words"
