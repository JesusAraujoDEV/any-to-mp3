const { contextBridge, ipcRenderer, webUtils } = require('electron');

contextBridge.exposeInMainWorld('api', {
    pathFor: (file) => webUtils.getPathForFile(file),
    convert: (id, file) => ipcRenderer.invoke('convert', id, file),
    pick: () => ipcRenderer.invoke('pick'),
    onProgress: (cb) => ipcRenderer.on('progress', (e, id, pct) => cb(id, pct)),
    reveal: (p) => ipcRenderer.send('reveal', p),
    copy: (p) => ipcRenderer.send('copy', p),
    openOutput: () => ipcRenderer.send('openOutput'),
});
