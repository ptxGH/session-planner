'use strict';

const { app, BrowserWindow, dialog, Menu } = require('electron');
const { spawn } = require('node:child_process');
const path = require('node:path');
const readline = require('node:readline');

let mainWindow;
let engine;
let stopping = false;
let startupTimer;

function fail() {
  if (stopping) return;
  stopping = true;
  dialog.showErrorBox('Session Planner', app.getLocale().startsWith('ru')
    ? 'Не удалось открыть план. Распакуйте весь архив в папку с правом записи и повторите запуск.'
    : 'Could not open your plan. Extract the entire archive to a writable folder and try again.');
  app.quit();
}

function showPlan(url) {
  mainWindow = new BrowserWindow({
    title: 'Session Planner',
    width: 1220, height: 820, minWidth: 520, minHeight: 480,
    icon: path.join(__dirname, 'icon.png'),
    backgroundColor: '#f4f6fb',
    webPreferences: { sandbox: true, contextIsolation: true, nodeIntegration: false }
  });
  const contents = mainWindow.webContents;
  contents.setWindowOpenHandler(() => ({ action: 'deny' }));
  contents.on('will-navigate', (event, destination) => {
    if (destination !== url) event.preventDefault();
  });
  contents.session.setPermissionRequestHandler((_contents, _permission, respond) => respond(false));
  mainWindow.loadURL(url).catch(fail);
}

function start() {
  Menu.setApplicationMenu(null);
  const name = process.platform === 'win32' ? 'PlannerEngine.exe' : 'PlannerEngine';
  const directory = path.dirname(process.execPath);
  engine = spawn(path.join(directory, name), [], {
    cwd: directory,
    windowsHide: true,
    stdio: ['ignore', 'pipe', 'ignore'],
    env: { ...process.env, PLANNER_NO_BROWSER: '1' }
  });
  engine.once('error', fail);
  engine.once('exit', fail);
  startupTimer = setTimeout(fail, 30000);
  const lines = readline.createInterface({ input: engine.stdout });
  lines.once('line', line => {
    clearTimeout(startupTimer);
    const match = line.match(/http:\/\/127\.0\.0\.1:\d+\/[A-Za-z0-9_-]+\//);
    if (!match) return fail();
    showPlan(match[0]);
  });
}

if (!app.requestSingleInstanceLock()) {
  app.quit();
} else {
  app.on('second-instance', () => {
    if (!mainWindow || mainWindow.isDestroyed()) return;
    if (mainWindow.isMinimized()) mainWindow.restore();
    mainWindow.focus();
  });
  app.on('window-all-closed', () => app.quit());
  app.on('before-quit', () => {
    stopping = true;
    clearTimeout(startupTimer);
    if (engine && engine.exitCode === null) engine.kill();
  });
  app.whenReady().then(start).catch(fail);
}
