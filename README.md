# 每日财经与新闻简报（Daily Finance Brief）

纯静态每日财经与新闻简报网站，支持零构建直接部署到 **Cloudflare Pages**，并内置 **Python + Google Gemini API + GitHub Actions** 每日自动抓取与更新流水线。

## 目录结构

```text
daily-finance/
├── index.html                          # 静态主页（含 CCTV 直播直达 + 4 大板块展示）
├── styles.css                          # 金融风响应式样式（支持浅色/深色模式与手机端）
├── app.js                              # 动态读取 data.json 并渲染页面
├── data.json                           # 每日财经简报数据（初始含今日示例数据）
├── _headers                            # Cloudflare Pages 缓存控制（确保 data.json 实时刷新）
├── update_news.py                      # RSS 抓取 + Gemini AI 总结并覆盖写入 data.json
├── requirements.txt                    # Python 依赖（google-genai, pydantic）
└── .github/workflows/daily-update.yml  # GitHub Actions 定时与手动更新配置
```

## 快速预览（本地）

- **推荐方式（HTTP 服务，完整测试读取 `data.json`）：**
  ```bash
  python -m http.server 8000
  ```
  浏览器打开 `http://localhost:8000`。
- **直接双击 `index.html`：** 页面在 `file://` 协议下受浏览器 CORS 限制无法直接 `fetch('./data.json')` 时，会自动展示内置今日示例数据以呈现完整排版，并提供“选择本地 `data.json`”按钮。

## 手动运行自动更新脚本

1. 安装依赖（可选；若未安装也会自动回退到标准库 REST 请求）：
   ```bash
   pip install -r requirements.txt
   ```
2. 仅测试 RSS 抓取（不调用 Gemini，不覆盖 `data.json`）：
   ```bash
   python update_news.py --dry-run
   ```
3. 设置 `GEMINI_API_KEY` 后正式更新 `data.json`：
   - Windows PowerShell：
     ```powershell
     $env:GEMINI_API_KEY="你的_GEMINI_API_KEY"
     python update_news.py
     ```
   - Linux / macOS：
     ```bash
     export GEMINI_API_KEY="你的_GEMINI_API_KEY"
     python update_news.py
     ```

## GitHub Actions 自动更新配置

工作流文件位于 `.github/workflows/daily-update.yml`：
- **自动定时**：每天北京时间 **08:00**（UTC `0 0 * * *`）、**13:00**（UTC `0 5 * * *`）与 **20:30**（UTC `30 12 * * *`）自动运行并提交更新后的 `data.json`。
- **手动触发**：可在 GitHub 仓库的 `Actions` -> `Daily Finance Briefing Update` 页面点击 **Run workflow** 随时手动更新。

### 仓库设置步骤
1. 将本项目推送到 GitHub 仓库。
2. 在 GitHub 仓库页面进入 **Settings -> Secrets and variables -> Actions**：
   - 点击 **New repository secret**，添加 `GEMINI_API_KEY`（填入你的 Google AI Studio API Key）。
   - （可选）在 **Variables** 中添加 `GEMINI_MODEL`（默认使用 `gemini-3.5-flash-lite`）。
3. 确认 **Settings -> Actions -> General -> Workflow permissions** 为 **Read and write permissions**（工作流内已配置 `permissions: contents: write`）。

## 部署到 Cloudflare Pages

1. 登录 Cloudflare Dashboard，进入 **Workers & Pages -> Create -> Pages -> Connect to Git**。
2. 选择你的 GitHub 仓库：
   - **Framework preset**：`None`
   - **Build command**：留空
   - **Build output directory**：`/`（或留空默认根目录）
3. 保存并部署即可。此后每次 GitHub Actions 自动更新并推送 `data.json` 到仓库，Cloudflare Pages 会自动触发几十秒内的全网静态同步；配合根目录 `_headers` 文件，访客刷新网页即可立即看到最新简报。
