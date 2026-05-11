const { app, BrowserWindow, shell } = require('electron')
const path = require('path')
const { spawn } = require('child_process')

let mainWindow = null
let devServer = null

const isDev = process.env.NODE_ENV === 'development' || !app.isPackaged

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 390,
    height: 844,
    minWidth: 320,
    minHeight: 600,
    frame: true,
    backgroundColor: '#f8faf7',
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      webSecurity: true
    },
    autoHideMenuBar: true
  })

  if (isDev) {
    const port = process.env.VITE_DEV_PORT || 3001
    mainWindow.loadURL(`http://localhost:${port}`)
    mainWindow.webContents.setWindowOpenHandler(({ url }) => {
      shell.openExternal(url)
      return { action: 'deny' }
    })
  } else {
    mainWindow.loadFile(path.join(__dirname, 'dist', 'index.html'))
  }

  mainWindow.on('closed', () => {
    mainWindow = null
  })
}

function startDevServer() {
  return new Promise((resolve) => {
    const port = process.env.VITE_DEV_PORT || 3001
    devServer = spawn('npm', ['run', 'dev'], {
      cwd: process.cwd(),
      shell: true,
      env: { ...process.env, VITE_DEV_PORT: port }
    })

    let ready = false
    devServer.stdout.on('data', (data) => {
      const output = data.toString()
      if (output.includes('ready') && output.includes('localhost')) {
        ready = true
        resolve(port)
      }
    })

    setTimeout(() => {
      if (!ready) resolve(port)
    }, 15000)
  })
}

app.whenReady().then(async () => {
  if (isDev) {
    await startDevServer()
  }
  createWindow()

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow()
    }
  })
})

app.on('window-all-closed', () => {
  if (devServer) {
    devServer.kill()
  }
  if (process.platform !== 'darwin') {
    app.quit()
  }
})
