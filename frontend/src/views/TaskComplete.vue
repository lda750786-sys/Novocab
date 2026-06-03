<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>任务完成提示</title>
  <style>
    body {
      font-family: 'Segoe UI', system-ui, sans-serif;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      margin: 0;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .card {
      background: white;
      padding: 40px 60px;
      border-radius: 20px;
      box-shadow: 0 20px 60px rgba(0,0,0,0.3);
      text-align: center;
    }
    h1 {
      color: #333;
      margin-bottom: 20px;
    }
    button {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: white;
      border: none;
      padding: 15px 40px;
      font-size: 18px;
      border-radius: 30px;
      cursor: pointer;
      transition: transform 0.2s, box-shadow 0.2s;
    }
    button:hover {
      transform: translateY(-2px);
      box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
    }
    button:active {
      transform: scale(0.98);
    }
    .status {
      margin-top: 20px;
      color: #666;
      font-size: 14px;
    }
  </style>
</head>
<body>
  <div class="card">
    <h1>💧 水滴提示音</h1>
    <button onclick="playWaterDrop()">测试水滴声</button>
    <div class="status">点击按钮播放水滴声</div>
  </div>

  <!-- 水滴音效 (base64 encoded minimal wav) -->
  <script>
    // 生成水滴音效的音频数据
    function createWaterDropSound() {
      const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const duration = 0.5; // 0.5秒
      const sampleRate = audioCtx.sampleRate;
      const length = sampleRate * duration;
      const buffer = audioCtx.createBuffer(1, length, sampleRate);
      const data = buffer.getChannelData(0);

      // 水滴音效参数
      const freq = 800; // 基础频率
      const decay = 8;  // 衰减率

      for (let i = 0; i < length; i++) {
        const t = i / sampleRate;
        // 指数衰减的正弦波
        const envelope = Math.exp(-decay * t);
        const wave = Math.sin(2 * Math.PI * freq * t) * envelope;
        // 添加一点泛音
        const harmonic = Math.sin(2 * Math.PI * freq * 2.3 * t) * envelope * 0.3;
        data[i] = (wave + harmonic) * 0.5;
      }

      return buffer;
    }

    let audioBuffer = null;

    function playWaterDrop() {
      const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

      // 如果还没有缓存的音频，先创建
      if (!audioBuffer) {
        audioBuffer = createWaterDropSound();
      }

      const source = audioCtx.createBufferSource();
      source.buffer = audioBuffer;
      source.connect(audioCtx.destination);
      source.start();

      document.querySelector('.status').textContent = '水滴声已播放 ✓';
      setTimeout(() => {
        document.querySelector('.status').textContent = '点击按钮播放水滴声';
      }, 2000);
    }
  </script>
</body>
</html>