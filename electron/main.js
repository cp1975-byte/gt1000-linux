// GT-1000 Editor — janela desktop (Electron) à volta de dist/gt1000-editor.html
'use strict';
const { app, BrowserWindow, session, shell, Menu } = require('electron');
const path = require('node:path');

app.setName('GT-1000 Editor');

// O editor só precisa de MIDI (com SysEx). Nada mais é concedido.
const MIDI_PERMS = new Set(['midi', 'midiSysex']);

function createWindow() {
  const win = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1000,
    minHeight: 640,
    backgroundColor: '#14161a',
    title: 'GT-1000 Editor',
    icon: path.join(__dirname, 'icon.png'),
    autoHideMenuBar: true,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
    },
  });

  win.loadFile(path.join(__dirname, '..', 'dist', 'gt1000-editor.html'));

  // links externos abrem no navegador do sistema
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:\/\//.test(url)) shell.openExternal(url);
    return { action: 'deny' };
  });
  win.webContents.on('will-navigate', (e, url) => {
    if (!url.startsWith('file://')) { e.preventDefault(); if (/^https?:\/\//.test(url)) shell.openExternal(url); }
  });
}

app.whenReady().then(() => {
  const ses = session.defaultSession;
  ses.setPermissionRequestHandler((_wc, perm, cb) => cb(MIDI_PERMS.has(perm)));
  ses.setPermissionCheckHandler((_wc, perm) => MIDI_PERMS.has(perm));
  Menu.setApplicationMenu(null);
  createWindow();
});

app.on('window-all-closed', () => app.quit());
