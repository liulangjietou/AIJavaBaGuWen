# 基础概念 base

这个目录只做一件事：把 Agent 开发里反复出现的那些词讲清楚——MCP、Skill、ReAct、Plan、权限模式（含 bypassPermissions）、工具调用、Agent 循环、上下文、子 Agent、Hook、记忆。

和仓库其他目录的分工：

- 这里讲**是什么、为什么存在、怎么运转、容易误解在哪**，不讲面试怎么答，也不展开代码。
- 深入的原理、面试问答、Java 落地代码在 [11-AI应用工程/44-AI-Agent.md](../11-AI应用工程/44-AI-Agent.md)。
- 落地做法和踩坑清单在 [最佳实践/02-AI项目与Agent开发最佳实践.md](../最佳实践/02-AI项目与Agent开发最佳实践.md) 和 [实战进阶/02-AI-Agent工程实战进阶.md](../实战进阶/02-AI-Agent工程实战进阶.md)。
- 编码 Agent（Claude Code 这类工具）的研发实践在 [实战进阶/03-AI编码Agent研发实践.md](../实战进阶/03-AI编码Agent研发实践.md)。

每篇的写法都是：定义 → 为什么会有它 → 怎么运转 → 常见误解 → 往哪读下去。

## 文档清单

| 文档 | 覆盖的概念 |
| --- | --- |
| [01 Agent 基础概念](01-Agent基础概念.md) | 模型无状态、Token 与上下文窗口、工具调用（Function Calling）、Agent 循环、上下文工程、Workflow 与 Agent 的界线 |
| [02 ReAct 与规划](02-ReAct与规划.md) | CoT、ReAct、Plan-and-Execute、计划模式（plan mode）、重规划、Evaluator-Optimizer |
| [03 MCP](03-MCP.md) | 协议动机、Host/Client/Server、Tools/Resources/Prompts、JSON-RPC、stdio 与 Streamable HTTP、版本演进、鉴权与安全 |
| [04 Skill、子 Agent、Hook、记忆](04-Skill-Subagent-Hook-Memory.md) | Agent Skills 结构与渐进披露、子 Agent 与上下文隔离、Hook 的确定性拦截、短期与长期记忆 |
| [05 权限模式与安全](05-权限模式与安全.md) | 权限模式（default / acceptEdits / plan / auto / dontAsk / bypassPermissions）、allow-ask-deny 规则、沙箱、人在环上、混淆代理、提示注入 |
| [06 术语表](06-术语表.md) | 一句话速查，按英文字母和中文混排 |

## 读的顺序

```mermaid
flowchart TD
    A["01 基础概念<br/>无状态 / 工具调用 / 循环"] --> B["02 ReAct 与规划<br/>怎么决定下一步"]
    A --> C["03 MCP<br/>工具从哪来"]
    B --> D["04 Skill 与子 Agent<br/>怎么装知识和分工"]
    C --> D
    D --> E["05 权限与安全<br/>允许它做到哪一步"]
    E --> F["06 术语表<br/>随时回查"]
```

先读 01，它是其余几篇的地基；MCP 和规划没有先后关系，谁急用先读谁。
