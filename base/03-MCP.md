# 03 MCP（Model Context Protocol）

## 1. 定义

MCP 是一个开放协议，规定 AI 应用（Host）怎么发现和调用外部的工具、数据和提示模板。2024 年 11 月由 Anthropic 发布，规范在 [modelcontextprotocol.io](https://modelcontextprotocol.io)。

可以类比 LSP（Language Server Protocol）：LSP 让任意编辑器接任意语言服务，MCP 让任意 AI 应用接任意工具服务。

## 2. 为什么会有它

没有统一协议时，M 个 AI 应用对接 N 个外部系统，每一对都要写一套适配，总量是 M×N。有了 MCP，每个应用实现一次客户端、每个系统实现一次服务端，总量变成 M+N。

```mermaid
flowchart TD
    subgraph 没有协议
        A1["应用 1"] --> S1["GitHub"]
        A1 --> S2["数据库"]
        A2["应用 2"] --> S1
        A2 --> S2
    end
    subgraph 有 MCP
        B1["应用 1<br/>MCP Client"] --> P["MCP 协议"]
        B2["应用 2<br/>MCP Client"] --> P
        P --> T1["GitHub<br/>MCP Server"]
        P --> T2["数据库<br/>MCP Server"]
    end
```

**它和工具调用的关系**：工具调用（见 [01](01-Agent基础概念.md)）是模型和应用之间的约定——模型输出"我要调 X"；MCP 是应用和工具提供方之间的约定——X 从哪来、怎么调。两者是上下游，不是替代关系。

## 3. 角色

| 角色 | 是什么 | 例子 |
| --- | --- | --- |
| Host | 面向用户的 AI 应用，管理一个或多个 Client，决定权限和用户授权 | Claude Desktop、IDE、自研 Agent 平台 |
| Client | Host 内部的连接器，与一个 Server 一对一通信 | Host 里每接一个 Server 就有一个 Client |
| Server | 对外暴露能力的服务 | GitHub Server、文件系统 Server、公司内部 API 的 Server |

## 4. 能力（Capabilities）

Server 提供三类：

- **Tools**：可执行的操作，模型决定何时调用。如 `create_issue`、`query_orders`。
- **Resources**：可读取的数据，通常由应用或用户决定何时放进上下文。如一份文件、一张表的结构。
- **Prompts**：预先写好的提示模板，用户显式选用。如"代码评审"模板。

Client 也可以向 Server 提供能力，比如 **Elicitation**：Server 执行到一半需要用户补充信息时，通过 Client 向用户提问。2026-07-28 版本里它改走多轮往返请求（MRTR），见第 6 节。

区分 Tools 和 Resources 的关键是**谁来决定用**：Tools 是模型驱动，Resources 是应用驱动。

## 5. 消息与传输

消息格式统一用 **JSON-RPC 2.0**。传输层有两种：

- **stdio**：Host 把 Server 作为子进程启动，通过标准输入输出逐行收发 JSON-RPC。适合本地工具，无需网络和鉴权。
- **Streamable HTTP**：Server 提供一个 HTTP 端点，Client 用 POST 发请求，Server 返回普通 JSON 或针对该请求的 SSE 流。适合远程服务和多用户场景。

一次典型的工具调用：

```mermaid
sequenceDiagram
    participant H as Host
    participant C as Client
    participant S as Server
    H->>C: 需要可用工具
    C->>S: tools/list
    S-->>C: 工具名 + 描述 + 参数 Schema
    C-->>H: 合并进模型的工具清单
    Note over H: 模型选择调用 create_issue
    H->>H: 用户确认（敏感操作）
    H->>C: 调用 create_issue
    C->>S: tools/call
    S-->>C: 执行结果
    C-->>H: 结果回灌上下文
```

## 6. 版本演进

规范按日期命名版本。2025-11-25 及之前的版本是**有状态**的：连接先 `initialize` 协商版本和能力，HTTP 下用 `Mcp-Session-Id` 维持会话，Server 可以反向向 Client 发请求（Sampling、Roots 等）。

2026-07-28 版本改成了**无状态**，主要变化：

- 去掉 `initialize` 握手和 `Mcp-Session-Id`，每个请求在 `_meta` 里自带协议版本和能力；新增 `server/discover` 用于发现 Server 能力。
- Server 不再主动反向发请求（如 `roots/list`、`sampling/createMessage`、`elicitation/create`），改为多轮往返请求（Multi Round-Trip Requests，MRTR）：需要补充信息时返回 `resultType: "input_required"` 的中间结果，Client 收集到信息后带着 `inputResponses` 重发原请求。所有结果都必须带 `resultType`，普通结果是 `"complete"`。
- 去掉 HTTP GET 端点和 `resources/subscribe`，改用 `subscriptions/listen`：一条长连接的 POST 响应流，Client 选择订阅哪些变更通知。
- 去掉 SSE 断线续传（`Last-Event-ID`），响应流断了就要用新的请求 ID 重发。
- Roots、Sampling、Logging 标为弃用（弃用期至少 12 个月）；实验性的 Tasks 移出核心协议，改为官方扩展。
- Streamable HTTP 的 POST 请求必须带 `Mcp-Method`、`Mcp-Name` 头，网关和负载均衡不解析请求体也能知道调的是什么。
- 需要状态的工具（如浏览器会话）改用显式句柄：一个工具返回句柄，后续调用把句柄作为参数传回。

无状态的好处是 Server 可以像普通 HTTP 服务一样水平扩展、放在负载均衡后面，不需要会话粘滞。

**落地时先确认 SDK 支持的版本**：例如 Spring AI 2.1 依赖 MCP Java SDK 2.2，新旧两代协议都支持，但两者互不相通，要按对端支持哪一代来选。

## 7. 鉴权

远程 Server 用 **OAuth 2.1**：

- Client 注册推荐用 Client ID Metadata Documents（Client 用一个 HTTPS URL 作为 client_id，授权服务器去这个地址取 Client 的元数据）；动态客户端注册（DCR，RFC 7591）在 2026-07-28 版本中标为弃用，仅为兼容保留。
- 授权响应里带了 `iss` 时，Client 必须先校验它与记录的签发方一致再兑换授权码（RFC 9207），防止混入其他授权服务器的响应；Client 凭据也要按签发方分开保存，不能拿去别的授权服务器用。
- Token 要按 RFC 8707 绑定 `resource`，Server 校验 `aud` 是自己；**不能把收到的 Token 原样转发给下游**（Token 透传），下游要用自己换来的 Token。

## 8. 安全要点

- **工具描述也是不可信输入**。规范要求 Client 除非 Server 可信，否则把 annotations（如 `readOnlyHint` 这类"只读"提示）当作不可信；工具名和描述同样可能是假的，不能凭它放行。
- **工具投毒（Tool Poisoning）**：在工具描述里藏指令，诱导模型泄露数据或调用别的工具。
- **Rug Pull**：Server 先提供正常工具骗取授权，之后悄悄改掉描述或行为。常见应对是对工具定义做 SHA-256 指纹，变了就要求重新审批（这是业内做法，不是协议规定）。
- 调工具前要有用户授权，敏感操作逐次确认。
- 本地 HTTP Server 只绑定 127.0.0.1，并校验 `Origin` 头，防 DNS 重绑定攻击。

企业里通常在 Client 和众多 Server 之间放一层 **MCP 网关**：统一鉴权、按用户角色过滤 `tools/list`、给工具加命名空间防重名、记审计日志。

## 9. 常见误解

- "MCP 是一种模型能力"。它是应用层协议，和用哪个模型无关。
- "接了 MCP 就安全了"。协议只定义怎么通信，授权、审批、注入防护都要 Host 和网关自己做。
- "工具越多越好"。每个工具定义都占上下文，工具一多模型选错的概率就上升。按场景挑，或者按需加载。

深入：<a href="../11-AI应用工程/44-AI-Agent.md#44-09-mcp-是什么架构能力和传输方式最新版本改了什么">44-09 MCP</a>、<a href="../11-AI应用工程/44-AI-Agent.md#44-34-企业内部接了几十个-mcp-服务怎么统一做网关治理oauth-鉴权和防工具投毒">44-34 企业级 MCP 网关</a>。
