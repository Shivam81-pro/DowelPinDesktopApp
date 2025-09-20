const { app, BrowserWindow, Menu, Tray, nativeImage } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let mainWindow;
let tray;
let flaskProcess;

const FLASK_PORT = process.env.FLASK_PORT || '5010';

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 800,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js')
    }
  });
  mainWindow.loadURL(`http://127.0.0.1:${FLASK_PORT}/`);

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

function startFlask() {
<<<<<<< HEAD
  let python = process.platform === 'win32' ? 'python' : 'python3';
=======
  let python = process.platform === 'win32' ? 'py' : 'python3';
>>>>>>> 2be996ffdcd076a5c57d4031bbe9e769573d30fa
  const env = Object.assign({}, process.env, { ELECTRON: '1', FLASK_PORT });
  flaskProcess = spawn(python, ['app.py'], { cwd: path.join(__dirname, '..'), env, stdio: 'inherit' });
  flaskProcess.on('exit', (code) => {
    console.log('Flask exited with code', code);
  });
}

function createTray() {
<<<<<<< HEAD
  try {
    const iconPath = path.join(__dirname, 'icons', 'png', 'icon.png');
    const image = nativeImage.createFromPath(iconPath);
    if (image.isEmpty()) {
      // Create a simple default icon if file doesn't exist
      image = nativeImage.createFromDataURL('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==');
    }
    tray = new Tray(image);
    const contextMenu = Menu.buildFromTemplate([
      { label: 'Show', click: () => { if (mainWindow) mainWindow.show(); } },
      { label: 'Reload App', click: () => { if (mainWindow) mainWindow.reload(); } },
      { label: 'Quit', click: () => { app.quit(); } }
    ]);
    tray.setToolTip('Dowel Pin Management');
    tray.setContextMenu(contextMenu);
  } catch (error) {
    console.log('Tray icon not available, skipping tray creation');
  }
=======
  const iconPath = path.join(__dirname, 'icons', 'png', 'icon.png');
  const image = nativeImage.createFromPath(iconPath);
  tray = new Tray(image);
  const contextMenu = Menu.buildFromTemplate([
    { label: 'Show', click: () => { if (mainWindow) mainWindow.show(); } },
    { label: 'Reload App', click: () => { if (mainWindow) mainWindow.reload(); } },
    { label: 'Quit', click: () => { app.quit(); } }
  ]);
  tray.setToolTip('Dowel Pin Management');
  tray.setContextMenu(contextMenu);
>>>>>>> 2be996ffdcd076a5c57d4031bbe9e769573d30fa
}

app.whenReady().then(() => {
  startFlask();
  setTimeout(() => {
    createWindow();
    createTray();
  }, 1200);
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('before-quit', () => {
  try {
    if (flaskProcess) flaskProcess.kill();
  } catch (e) {
    console.error('Error stopping Flask', e);
  }
});

app.on('activate', () => {
  if (mainWindow === null) {
    createWindow();
  }
});
