// Pembungkus desktop (Windows). UI sama dengan Android: www/index.html.
const { app, BrowserWindow, Menu, shell } = require('electron');
const path = require('path');

function create() {
  const win = new BrowserWindow({
    width: 1366, height: 820, minWidth: 380, minHeight: 600,
    backgroundColor: '#0A0F18', title: 'DIGESTRA', show: false,
    icon: path.join(__dirname, 'icon.png'),
    autoHideMenuBar: true,
    webPreferences: { contextIsolation: true, sandbox: true },
  });
  Menu.setApplicationMenu(null);
  win.loadFile(path.join(__dirname, '..', 'www', 'index.html'));
  win.once('ready-to-show', () => win.show());
  // F11 layar penuh, Ctrl+R muat ulang, F12 devtools
  win.webContents.on('before-input-event', (e, i) => {
    if (i.type !== 'keyDown') return;
    if (i.key === 'F11') { win.setFullScreen(!win.isFullScreen()); e.preventDefault(); }
    else if (i.key === 'F12') { win.webContents.toggleDevTools(); e.preventDefault(); }
    else if (i.control && i.key.toLowerCase() === 'r') { win.webContents.reload(); e.preventDefault(); }
  });
  win.webContents.setWindowOpenHandler(({ url }) => { shell.openExternal(url); return { action: 'deny' }; });
}

app.whenReady().then(create);
app.on('window-all-closed', () => app.quit());
