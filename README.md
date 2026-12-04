# HydroGLM MCP 介绍与安装

## 介绍说明

HydroGLM MCP Bridge 是基于模型上下文协议（Model Context Protocol，MCP）构建的水利水电领域专业模型接入工具，旨在实现通用 AI 智能体与水利水电行业大模型的能力协同，增强智能体对专业知识、工程机理、行业规范及复杂业务问题的理解与分析能力。该工具将瀚海 HydroGLM 和 HydroGLM-plus 的专业问答能力封装为 `ask_hydroglm` 工具，供具备本地 MCP 接入能力的 AI 智能体在任务执行过程中按需调用。本地桥接服务向瀚海 API 提交专业问题，并将瀚海模型生成的分析结果返回给智能体，接入过程无需对通用大模型进行额外训练或微调。在**水文预报与洪水演算**方面，可辅助开展模型选型、参数分析及计算方法适用性评价。在**水库与梯级调度**方面，可辅助开展调度规则解析、数学模型构建及约束条件分析。在**行业规范与工程安全分析**方面，可辅助开展规范条文解读、技术指标核查及工程安全评价。在**科研与工程应用**方面，可为专业数据处理、数值模拟、算法开发及技术报告编制提供知识支撑。以水库调度建模为例，智能体可调用 HydroGLM 获取相关专业知识与建模建议，结合工程资料、调度规程及本地计算工具，开展模型构建、程序实现、计算结果验证与合理性分析，从而将行业知识嵌入智能体的任务规划、推理决策与工具执行过程，拓展通用 AI 智能体在水利水电科研及工程实践中的应用深度与广度。

## 一句话安装

如需在 Codex、Claude Code、Claude Desktop、WorkBuddy、QwenPaw（原 CoPaw）、DeepSeek Harness 等支持本地 `stdio` MCP 的客户端中接入 HydroGLM，请把下面这句话发送给你要安装的客户端。

```text
Please install HydroGLM MCP from https://github.com/LIMING-gloria/HydroGLM-MCP-Bridge into the AI client I'm using for this conversation on my computer.
```

客户端从 GitHub Release 附件下载安装清单 `manifest.json`，按清单校验源码，再按当前客户端的方式注册 `hydroglm_bridge`。以后用同一句话即可升级。[客户端安装指引](agent-setup/prompt.md) · [最新 Release 安装清单](https://github.com/LIMING-gloria/HydroGLM-MCP-Bridge/releases/latest/download/manifest.json)

桥接服务需要 Python 3.10+，首次使用需在本机终端配置瀚海 API Key。接入后，可直接问需要水文或水利专业判断的问题。

如果客户端需要你亲自完成设置，可按使用说明手动配置。[GitHub Releases](https://github.com/LIMING-gloria/HydroGLM-MCP-Bridge/releases/latest) · [使用说明](docs/使用说明.md)
