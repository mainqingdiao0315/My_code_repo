# 本机 Web 前端

此目录是 Apple Silicon Mac 本机运行的 Web 界面。它调用同一仓库内的 HTTP API，
不会连接云端推理服务。

推荐从仓库根目录启动：

```bash
./run_macos.sh --web
```

启动器会先验证 arm64、`.venv-macos` 和 Apple Metal（MPS），再启动 API 与静态
前端。浏览器上传的音频和生成结果保存在本机临时任务目录，并按服务配置清理。
