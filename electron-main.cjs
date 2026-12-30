const { app, BrowserWindow } = require('electron');
const path = require('path');
const { spawn } = require('child_process');
const http = require('http');

let mainWindow;
let backendProcess;

function checkServerReady(callback, retries = 30) {
  if (retries <= 0) {
    callback(false);
    return;
  }
  const req = http.get('http://127.0.0.1:8008/', (res) => {
    callback(true);
  });
  req.on('error', () => {
    setTimeout(() => checkServerReady(callback, retries - 1), 300);
  });
  req.end();
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1366,
    height: 850,
    minWidth: 1024,
    minHeight: 700,
    title: 'Bebat Studio - Xưởng Video & Đa Kênh Tự Động',
    icon: path.join(__dirname, 'app_icon_bebat.png'),
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
    },
    backgroundColor: '#090d16',
    autoHideMenuBar: true,
  });

  checkServerReady((ready) => {
    if (ready && mainWindow) {
      mainWindow.loadURL('http://127.0.0.1:8008/');
    } else if (mainWindow) {
      mainWindow.loadURL('http://127.0.0.1:8008/');
    }
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
    if (backendProcess) {
      try {
        backendProcess.kill();
      } catch (e) {}
    }
    app.quit();
  });
}

function startBackend() {
  const isWin = process.platform === 'win32';
  let pyExe = 'python3';

  if (isWin) {
    const localPy = path.join(__dirname, 'python_runtime', 'python.exe');
    const fs = require('fs');
    if (fs.existsSync(localPy)) {
      pyExe = localPy;
    } else {
      pyExe = 'python';
    }
  }

  const script = path.join(__dirname, 'desktop_app.py');
  try {
    backendProcess = spawn(pyExe, [script], {
      cwd: __dirname,
      stdio: 'ignore',
      detached: false,
    });
  } catch (err) {
    console.error('Lỗi khởi động Backend Python:', err);
  }
}

app.whenReady().then(() => {
  startBackend();
  createWindow();
});

app.on('window-all-closed', () => {
  if (backendProcess) {
    try {
      backendProcess.kill();
    } catch (e) {}
  }
  app.quit();
});
