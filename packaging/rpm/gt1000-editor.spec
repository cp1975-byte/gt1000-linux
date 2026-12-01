# Our own RPM spec (no fpm): packages the Electron app already built by
# "electron-builder --linux dir". Usado por packaging/rpm/build-rpm.sh.
%global debug_package %{nil}
%global __strip /bin/true
%global _build_id_links none
%global __requires_exclude_from ^/opt/gt1000-editor/.*$
%global __provides_exclude_from ^/opt/gt1000-editor/.*$

Name:           gt1000-editor
Version:        %{app_version}
Release:        1%{?dist}
Summary:        Free patch editor for the BOSS GT-1000 / GT-1000CORE (MIDI SysEx)
License:        MIT
URL:            https://github.com/cp1975-byte/gt1000-linux
AutoReqProv:    no
# nomes Fedora/RHEL "ou" openSUSE
Requires:       (gtk3 or libgtk-3-0)
Requires:       (nss or mozilla-nss)
Requires:       (alsa-lib or libasound2)
Requires:       (mesa-libgbm or libgbm1)
Recommends:     xdg-utils

%description
Free patch editor for the BOSS GT-1000 and GT-1000CORE multi-effects.
Reads, edits and writes patches over MIDI SysEx, based on the official
"MIDI Implementation" address map. Independent project, not affiliated
with BOSS/Roland.

%install
mkdir -p %{buildroot}/opt/gt1000-editor
cp -a %{unpacked}/. %{buildroot}/opt/gt1000-editor/
mkdir -p %{buildroot}%{_bindir}
ln -s /opt/gt1000-editor/gt1000-editor %{buildroot}%{_bindir}/gt1000-editor
install -Dm644 %{srcroot}/packaging/linux/gt1000-editor.desktop %{buildroot}%{_datadir}/applications/gt1000-editor.desktop
install -Dm644 %{srcroot}/build/icon.png %{buildroot}%{_datadir}/icons/hicolor/512x512/apps/gt1000-editor.png
install -Dm644 %{srcroot}/build/icon.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/gt1000-editor.svg
install -Dm644 %{srcroot}/LICENSE %{buildroot}%{_datadir}/licenses/gt1000-editor/LICENSE

%files
/opt/gt1000-editor
%{_bindir}/gt1000-editor
%{_datadir}/applications/gt1000-editor.desktop
%{_datadir}/icons/hicolor/512x512/apps/gt1000-editor.png
%{_datadir}/icons/hicolor/scalable/apps/gt1000-editor.svg
%license %{_datadir}/licenses/gt1000-editor/LICENSE

%post
# sandbox do Chromium/Electron precisa do bit setuid
chmod 4755 /opt/gt1000-editor/chrome-sandbox 2>/dev/null || :
