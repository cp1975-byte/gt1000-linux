# Atalhos. Os pacotes (deb/rpm/pacman/AppImage) precisam de "npm install" primeiro.
.PHONY: html test e2e deps run deb rpm pacman appimage packages arch clean

html:            ; node scripts/build-html.mjs
test: html       ; node tests/check-map.mjs
e2e: html        ; python3 tests/e2e_test.py
deps:            ; npm install --no-audit --no-fund
run: deps        ; npm start
deb: deps        ; npm run dist:deb
rpm: deps        ; npm run dist:rpm
pacman: deps     ; npm run dist:pacman
appimage: deps   ; npm run dist:appimage
packages: deps   ; npm run dist
arch:            ; cd packaging/arch && makepkg -si
clean:           ; rm -rf dist release packaging/arch/*.pkg.tar.* packaging/arch/src packaging/arch/pkg
