// App de escritorio: arrastra archivos -> MP3 en output/ (reusa convertToMp3 de script.js).
const { app, BrowserWindow, ipcMain, dialog, shell, clipboard, nativeTheme } = require('electron');
const path = require('path');
const fs = require('fs');
const { spawnSync } = require('child_process');
const { convertToMp3 } = require('../script.js');

const ROOT = path.join(__dirname, '..');
const OUTPUT = path.join(ROOT, 'output');

// Corre ordenar_output.py y devuelve donde quedo el mp3 (parsea "nombre  ->  anio/mes/tipo/").
const ordenar = (mp3) => {
    const name = path.basename(mp3);
    const r = spawnSync(process.platform === 'win32' ? 'python' : 'python3',
        [path.join(ROOT, 'ordenar_output.py')], { encoding: 'utf8' });
    const line = (r.stdout || '').split(/\r?\n/).find(l => l.trim().startsWith(name + '  ->  '));
    if (!line) return mp3; // ponytail: python ausente o no se movio -> queda en output/
    const moved = path.join(OUTPUT, line.split('  ->  ')[1].trim(), name);
    return fs.existsSync(moved) ? moved : mp3;
};

const createWindow = () => {
    const dark = nativeTheme.shouldUseDarkColors;
    const win = new BrowserWindow({
        width: 560, height: 680, minWidth: 440, minHeight: 520,
        title: 'Any to MP3',
        backgroundColor: dark ? '#1c1c1e' : '#f5f5f7',
        titleBarStyle: 'hidden',
        titleBarOverlay: { color: dark ? '#1c1c1e' : '#f5f5f7', symbolColor: dark ? '#f5f5f7' : '#1d1d1f', height: 40 },
        autoHideMenuBar: true,
        webPreferences: { preload: path.join(__dirname, 'preload.js') },
    });
    win.loadFile(path.join(__dirname, 'index.html'));
};

ipcMain.handle('convert', async (e, id, file) => {
    let last = -1;
    const out = await convertToMp3(file, OUTPUT, (p) => {
        const pct = Math.floor(p);
        if (pct !== last) { last = pct; e.sender.send('progress', id, pct); }
    });
    return ordenar(out);
});
ipcMain.handle('pick', async () => (await dialog.showOpenDialog({
    properties: ['openFile', 'multiSelections'],
    filters: [{ name: 'Audio y video', extensions: ['mp4', 'mkv', 'mov', 'avi', 'webm', 'm4a', 'ogg', 'wav', 'flac', 'aac', 'opus', 'wma', 'mp3'] },
              { name: 'Todos', extensions: ['*'] }],
})).filePaths);
ipcMain.on('reveal', (e, p) => shell.showItemInFolder(p));
ipcMain.on('copy', (e, p) => clipboard.writeText(p));
ipcMain.on('openOutput', () => { fs.mkdirSync(OUTPUT, { recursive: true }); shell.openPath(OUTPUT); });

app.whenReady().then(createWindow);
app.on('window-all-closed', () => app.quit());
