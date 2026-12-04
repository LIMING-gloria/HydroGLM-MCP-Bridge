# GitHub 发布指南

## 发布正式版

1. 更新 `server.py` 的 `SERVER_VERSION`、[更新记录](../CHANGELOG.md)和[发布说明](../RELEASE_NOTES.md)。
2. 运行 `python3 -m unittest discover -s tests -v`，将通过测试的提交推送到 GitHub。
3. 给该提交打与服务版本一致的标签并推送标签。以 `v1.1.0` 为例：

   ```bash
   git tag v1.1.0
   git push origin v1.1.0
   ```

GitHub Actions 从标签对应的提交运行测试并创建 Release。安装清单 `manifest.json` 记录版本、完整提交 SHA 和四个安装文件的字节数及 SHA-256。打包器会检查工作区内容与该提交一致。同一个标签对应同一份源码。

也可以在 GitHub 上从 `main` 最新提交创建 `release/v1.1.0` 分支。工作流会运行相同的检查，通过后再创建标签和 Release。两种方式任选其一。

## 本地预检

在标签对应的提交运行以下命令，产物写入 `dist/`：

```bash
python3 build_release.py --tag v1.1.0
```

预检会生成源码 ZIP、源码 ZIP 的 SHA-256、完整文件清单和用于一句话安装的 `manifest.json`。只需预览源码包时，运行 `python3 build_release.py`。打包只包含白名单内的项目文件，并检查个人路径、疑似长密钥和文档链接。

## 检查公开安装入口

Release 发布后，[最新安装清单](https://github.com/LIMING-gloria/HydroGLM-MCP-Bridge/releases/latest/download/manifest.json)应返回新版本。[README 里的安装指令](../README.md#一句话安装)会读取这份清单，下载并校验指定提交的四个文件。使用干净的客户端配置运行这条指令，确认服务握手版本和工具列表与发布预期一致。
