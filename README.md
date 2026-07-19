# EmbedPilot

面向汽车电子基础软件（AUTOSAR/MCAL/BSW、诊断、通信栈）的安全调试 Agent 框架。

它以 OpenAI Responses API 为推理层，将知识检索（RAG）与外部工程工具（MCP）分离。当前版本是可运行的最小骨架，默认只允许读取资料和离线分析；**不连接车辆、台架或 ECU，也不提供刷写、清码、例程控制等执行能力**。

## 架构

```text
CLI / API request
       |
Debug agent (Responses API + tool loop)
  |        |                 |
RAG adapter  Offline analysis  MCP gateway (future)
  |        |                 |
Specs/docs   DLT/CAN/logs      CI, Git, requirements, test bench
```

## 快速开始

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
Copy-Item .env.example .env
# Edit .env and set OPENAI_API_KEY
embedpilot "分析启动后 2 秒出现的 UDS 0x7F 0x22 0x31，给出排查计划"
```

将 OEM/供应商规范、ARXML 摘要、需求、DTC 表和已验证的故障案例放入 `knowledge/`。目前的 `DirectoryKnowledgeBase` 做关键词检索，适合作为接入向量数据库前的开发占位实现。

## 日志 MCP 工具

`embedpilot-log-mcp` 是一个本地 stdio MCP Server，提供以下只读工具：

- `list_logs()`：枚举允许目录中的日志。
- `read_log(relative_path, tail_lines=500)`：读取日志尾部，最大 1 MB、最多 5,000 行。

它只能读取 `EMBEDPILOT_LOG_DIR`（默认 `logs/`）内扩展名为 `.log`、`.txt`、`.dlt` 或 `.asc` 的文本文件。绝对路径和 `..` 越界路径会被拒绝。将 [mcp_servers.example.json](mcp_servers.example.json) 复制为客户端使用的 MCP 配置并按本机 Python 路径调整；客户端启动该 Server 后即可发现这两个工具。二进制 `.blf` 应先经 CANoe 或其他可信转换器导出为文本格式。

## 安全边界

- 工具只读取本地文件或返回离线分析；MCP 工具默认不可执行。
- 任何对 ECU、台架或代码仓库有写入影响的操作，应由 MCP 服务端再次实施审批、身份鉴别、审计和环境隔离。
- 诊断建议不替代功能安全、网络安全或 OEM 的验证流程。不要将生产车辆或安全相关 ECU 接到未经验证的 Agent。

## 后续接入

1. 把 `DirectoryKnowledgeBase` 替换为带元数据过滤与版本溯源的向量库；每段检索结果保留文档版本、页码/章节和适用 ECU。
2. 在 `McpGateway` 实现 MCP 客户端，先接只读工具：Git/CI、需求管理、静态分析、CANoe/DLT 日志导出。当前日志 Server 是第一个独立 MCP 服务。
3. 为所有写操作建立审批策略：人机确认、目标环境白名单、双人复核、操作审计与回滚。
4. 用真实工单建立评测集，衡量故障定位命中率、引用正确率、危险建议拦截率和人工升级率。

OpenAI 的 Responses API 是面向工具调用工作流的统一接口；当前模型页列出 GPT-5.6 Terra 作为能力和成本的平衡选项。详见 [Responses API 文档](https://developers.openai.com/api/docs/guides/responses) 和 [模型选择](https://developers.openai.com/api/docs/models)。
