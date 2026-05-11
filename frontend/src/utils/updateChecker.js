// 版本更新检查工具
const APP_VERSION = '0.1.0'
const UPDATE_SERVER = 'http://192.168.100.102:8000'

// 检查更新
export async function checkForUpdate() {
  try {
    const versionUrl = `${UPDATE_SERVER}/version.json?v=${Date.now()}`

    const response = await fetch(versionUrl, {
      method: 'GET',
      headers: { 'Cache-Control': 'no-cache' }
    })

    if (!response.ok) return

    const versionInfo = await response.json()
    const latestVersion = versionInfo.version

    if (isNewVersionAvailable(APP_VERSION, latestVersion)) {
      return {
        hasUpdate: true,
        currentVersion: APP_VERSION,
        latestVersion: latestVersion,
        downloadUrl: versionInfo.downloadUrl || `${UPDATE_SERVER}/app-debug.apk`,
        releaseNotes: versionInfo.releaseNotes || ''
      }
    }
  } catch (error) {
    console.log('检查更新失败:', error)
  }

  return { hasUpdate: false }
}

// 比较版本号
function isNewVersionAvailable(current, latest) {
  const currentParts = current.split('.').map(Number)
  const latestParts = latest.split('.').map(Number)

  for (let i = 0; i < Math.max(currentParts.length, latestParts.length); i++) {
    const c = currentParts[i] || 0
    const l = latestParts[i] || 0
    if (l > c) return true
    if (l < c) return false
  }
  return false
}

export { APP_VERSION }
