# 部署到 Vercel（方案1）

## 快速部署步骤

### 1. 安装 Vercel CLI
```bash
npm install -g vercel
```

### 2. 登录
```bash
vercel login
```

### 3. 部署前端
```bash
cd C:\Users\Lenovo\Desktop\CC-test
vercel
```

按提示操作，Vercel 会生成一个预览网址。确认无误后：
```bash
vercel --prod
```

部署成功后会得到永久网址，如：`https://your-app.vercel.app`

---

## 前端配置

前端会从 `frontend/` 目录构建，输出到 `frontend/dist/`

用户可以在应用内设置后端 API 地址（存储在 localStorage）

---

## 后端部署（需单独进行）

### Railway（推荐）
1. 访问 https://railway.app
2. 创建新项目，选择 "Deploy from GitHub"
3. 选择 `backend/` 目录
4. 设置环境变量：
   - `DATABASE_URL=sqlite:///./novel_vocab.db`
   - `SECRET_KEY=your-secret-key`
   - `CORS_ORIGINS=*`
5. 部署后得到后端 URL，如：`https://your-backend.up.railway.app`

### Render
1. 访问 https://render.com
2. 创建 Web Service
3. 连接 GitHub 仓库
4. 设置：
   - Root Directory: `backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

---

## 测试

部署完成后访问 `https://your-app.vercel.app`

如果后端也部署了，用户需要在设置页面配置后端地址，如：
`https://your-backend.up.railway.app/api`