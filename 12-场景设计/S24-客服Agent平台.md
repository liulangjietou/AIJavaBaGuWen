# S24 · 客服 Agent 平台

> 适用岗位：Java 资深开发、Java 架构师、AI 应用工程师。这里设计的是一个**平台**：几百家企业把客服接进来，各有各的知识、流程、工具和坐席；机器人先接待，处理不了的交给人。只做一个业务的客服 Agent（查订单、退款）是它的速查版，见[《44 AI Agent》](../11-AI应用工程/44-AI-Agent.md)的 44-24。
> 版本基线：JDK 21 / 25、PostgreSQL 16 及以上（MySQL 8.4 / 9.7 的不同写法在 S24-08）、Redis 7.x / 8.x、Kafka 4.x；模型以 Claude 为例，价格取自[官方定价页](https://platform.claude.com/docs/en/about-claude/pricing)（2026-12-24 查阅）。
> 事实核对：
> - 国家标准《顾客联络服务 人工与智能客户服务协同要求》（GB/T 47746-2026）的编号、性质（推荐性）和实施日期（2026-09-01）查自[全国标准信息公共服务平台](https://std.samr.gov.cn/gb/search/gbDetailed?id=52AF72FB028C403AE06397BE0A0AD6A8)。条款内容转述自[新华网](https://www.news.cn/politics/20260831/03b88176625445408dc16b4491a6bc8d/c.html)和[光明网](https://m.gmw.cn/2026-09/02/content_1304557643.htm)的报道，没有读到标准全文，落地时以原文为准。
> - AI 标识的要求读自[《人工智能生成合成内容标识办法》](https://www.cac.gov.cn/2025-03/14/c_1743654684782215.htm)和[《互联网信息服务深度合成管理规定》](https://www.cac.gov.cn/2022-12/11/c_1672221949354811.htm)的原文。
> - 企业微信「微信客服」的规则读自官方开发文档：[会话状态](https://developer.work.weixin.qq.com/document/path/94669)、[读取消息](https://developer.work.weixin.qq.com/document/path/94670)、[发送消息](https://developer.work.weixin.qq.com/document/path/94677)、[回调](https://developer.work.weixin.qq.com/document/path/90930)（2026-12 查阅）。
> - 本机运行（macOS 27.2、Apple M1 Max、JDK 25）：3 段代码只依赖 JDK，文中贴的是实际运行输出。坐席接管和机器人回复的 SQL，在 PostgreSQL 16.1、MySQL 8.4.13 和 9.7.4 上用两个会话交错执行验证过。
> - S24-05 的两个案例：加拿大航空案依据的是律师的评论文章，没有读到裁决原文；杭州互联网法院一案依据的是当地媒体的报道。
> - 租户数、会话量、坐席数、流量倍数都是假设值，用来演示怎么算。
> 相关分类：[《44 AI Agent》](../11-AI应用工程/44-AI-Agent.md)（工具、审批、护栏、模型网关、红队测试）、[《45 RAG》](../11-AI应用工程/45-RAG.md)（知识库、多租户权限）、[《28 架构设计》](../06-三高与架构/28-架构设计.md)（多租户）、[《S13 IM 系统》](S13-IM系统.md)（消息去重与顺序）、[《S20 开放平台 API 网关》](S20-开放平台API网关.md)（配额、回调）、[《S22 派单系统》](S22-派单系统.md)（分配坐席的原理相同）

## 45 分钟答题版

| 时间 | 做什么 | 要讲出的关键点 | 子题 |
| --- | --- | --- | --- |
| 0～6 分钟 | 澄清需求、估规模 | 单个机器人还是平台；瓶颈在模型配额和坐席数；哪些事必须由人或固定流程确认 | S24-01 |
| 6～14 分钟 | 整体架构、会话模型 | 控制面与数据面分开；一条消息的全流程；归属状态机加归属版本号 | S24-02、S24-03 |
| 14～23 分钟 | 对话与执行 | 理解归模型，步骤和金额归代码；回答要有依据；写操作只发起申请 | S24-04 ～ S24-06 |
| 23～32 分钟 | 人机协作 | 转人工的触发条件和交接包；坐席接管时机器人不抢话 | S24-07、S24-08 |
| 32～45 分钟 | 平台能力 | 按权重公平分配模型名额；配置发布有评测门禁；解决率的口径；降级与成本 | S24-09 ～ S24-12 |

## 题目索引

| 编号 | 题目 | 难度 |
| --- | --- | --- |
| [S24-01](#s24-01-客服-agent-平台要澄清哪些需求规模和成本怎么估算) | 客服 Agent 平台要澄清哪些需求？规模和成本怎么估算？ | ★★ |
| [S24-02](#s24-02-整体架构怎么设计一条消息从进来到回复经过哪些环节) | 整体架构怎么设计？一条消息从进来到回复经过哪些环节？ | ★★★ |
| [S24-03](#s24-03-会话怎么建模机器人排队人工之间的状态怎么流转) | 会话怎么建模？机器人、排队、人工之间的状态怎么流转？ | ★★★ |
| [S24-04](#s24-04-一轮对话怎么跑哪些走固定流程哪些交给模型) | 一轮对话怎么跑？哪些走固定流程，哪些交给模型？ | ★★★ |
| [S24-05](#s24-05-每个租户的知识怎么接进来怎么保证回答有依据) | 每个租户的知识怎么接进来？怎么保证回答有依据？ | ★★★ |
| [S24-06](#s24-06-退款改地址这类写操作机器人可以做到哪一步) | 退款、改地址这类写操作，机器人可以做到哪一步？ | ★★★ |
| [S24-07](#s24-07-什么时候该转人工怎么做到客户不用重复说一遍) | 什么时候该转人工？怎么做到客户不用重复说一遍？ | ★★★ |
| [S24-08](#s24-08-坐席已经接手机器人的回复才生成出来怎么办) | 坐席已经接手，机器人的回复才生成出来，怎么办？ | ★★★ |
| [S24-09](#s24-09-几百个租户共用一份模型配额大租户搞活动时怎么不拖垮小租户) | 几百个租户共用一份模型配额，大租户搞活动时怎么不拖垮小租户？ | ★★★ |
| [S24-10](#s24-10-租户自己改提示词知识和工具怎么保证改不坏) | 租户自己改提示词、知识和工具，怎么保证改不坏？ | ★★★ |
| [S24-11](#s24-11-解决率怎么算才不骗自己上线之后怎么持续变好) | 解决率怎么算才不骗自己？上线之后怎么持续变好？ | ★★★ |
| [S24-12](#s24-12-模型变慢挂掉或者费用失控时怎么降级) | 模型变慢、挂掉或者费用失控时，怎么降级？ | ★★★ |

## 知识地图

```mermaid
flowchart LR
    ROOT["客服 Agent 平台"] --> A["需求与架构<br/>规模与成本 · 控制面 / 数据面 · 归属状态机"]
    ROOT --> B["对话与执行<br/>流程 + 模型 · 知识依据 · 写操作两阶段"]
    ROOT --> C["人机协作<br/>转人工 · 交接包 · 接管竞态"]
    ROOT --> D["多租户<br/>数据隔离 · 公平调度 · 配置发布"]
    ROOT --> E["运营<br/>解决率口径 · 降级 · 费用控制"]
```

---

## 一、需求与架构

### S24-01 客服 Agent 平台要澄清哪些需求？规模和成本怎么估算？

> ★★ ｜ 资深 / 架构师 ｜ 中频

**考察意图**：看你是否先分清"做一个客服机器人"和"做一个给几百家企业用的平台"，以及能不能算出瓶颈在哪。

**30 秒版回答**：

- **先问五件事**：
  1. **给谁用**：一家企业自己用，还是多家企业（租户）共用。共用就多出隔离、配额、自助配置和计费；
  2. **哪些渠道**：网页、App、微信客服、电话。渠道决定了能不能流式输出、能不能主动发消息、一次能发几条；
  3. **机器人能做到哪一步**：只回答问题，还是能改数据（退款、改地址）。能改数据的话，要定清楚最后由谁确认；
  4. **人工怎么接**：坐席有多少、几点上班，用平台自带的工作台，还是对接企业已有的客服系统；
  5. **怎么算成功**：解决率的口径是什么，答错了谁负责。
- **规模的瓶颈**：每秒几百条消息，对 Java 服务不算多。真正紧张的是两样东西：**模型的 token 配额**和**在线的坐席数**。
- **成本的大头**是模型费用，主要由两个量决定：选哪个模型，提示词缓存的命中率有多高。

**深入剖析**

本文的假设：500 个租户，最大的 5 个占 40% 的流量。

| 项目 | 假设 | 推算 |
| --- | --- | --- |
| 会话量 | 每天 60 万个，高峰是平均值的 5 倍 | 平均每秒 7 个，高峰每秒 35 个 |
| 机器人回复 | 每个会话 5 轮 | 高峰每秒 174 轮 |
| 模型调用 | 每轮 2 次，每次 3 秒 | 高峰每秒 347 次，同时在途约 1040 次 |
| token | 每次输入 5000，其中 4000 命中缓存；输出 200 | 高峰每分钟：未命中缓存的输入 2080 万，输出 417 万 |
| 坐席 | 30% 转人工，每个会话处理 8 分钟，一个坐席同时接 5 个 | 高峰要有 1000 个坐席在线 |

在途次数的算法是"每秒到达数 × 单次耗时"（利特尔法则）。它决定了连接池和模型并发名额要准备多少。

同一组假设下的模型费用（没有计入缓存写入）：

| 模型 | 每个会话 | 每天 | 缓存完全不命中时，每天 |
| --- | --- | --- | --- |
| Claude Haiku 5.5 | $0.0024 | $1,440 | $3,600 |
| Claude Sonnet 5.6 | $0.044 | $26,400 | $72,000 |
| Claude Opus 5.6 | $0.088 | $52,800 | $144,000 |

从表里能看出两件事：

- 最贵和最便宜的模型差了约 37 倍，缓存命中与否差 2.5 倍以上。提示词怎么分层（S24-10）会直接影响报价。
- 输出按 200 token 估算是偏低的。这几个模型默认会先思考，[思考的 token 按输出计价](https://platform.claude.com/docs/en/build-with-claude/thinking/pricing)。立项时可以这么估，上线前要用真实请求返回的 `usage` 重算一遍。

**追问链**

1. **和单个业务的客服 Agent 相比，平台难在哪？** 多出四件事：一个大租户不能拖垮其他租户（S24-09）；租户自己改配置，不能把线上改坏（S24-10）；各个渠道的能力不一样，要抽象成统一的模型（S24-02）；效果要按统一的口径度量，还可能要按它收费（S24-11）。
2. **一开始就做成平台吗？** 先用一两家租户把一个场景做透，数据库里从第一天起就带 `tenant_id`。第二家、第三家接入时，再把真实出现的差异抽成配置项。凭想象设计的配置项，往往和后来的需求对不上。
3. **模型怎么选？** 先用能力强的模型把评测集跑到达标，再换便宜的模型跑同一套评测，达标就换。[Claude 的客服场景指南](https://platform.claude.com/docs/en/about-claude/use-case-guides/customer-support-chat)也是这个顺序：从 Opus 5.6 起步，嫌慢先调低 effort，还不够再试 Haiku 5.5。不同环节可以选不同的模型，比如写交接摘要用便宜的，多步的工具调用用强的。

---

### S24-02 整体架构怎么设计？一条消息从进来到回复经过哪些环节？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：能否把"改配置"和"跑对话"分开，能否讲清楚消息不丢、不重、不乱序分别靠哪一步保证。

**30 秒版回答**：

- **控制面**：租户在这里配置知识、流程、工具、转人工策略和坐席组，经过评测和灰度，发布成一个不可变的版本。它短暂不可用，不影响正在进行的对话。
- **数据面**：渠道接入 → 会话服务 → 对话编排 → 知识检索、工具网关、模型网关 → 发送服务。它只读已发布的版本，并缓存在本地。
- **人工侧**：分配服务和坐席工作台，和机器人共用同一份会话数据。
- **一条消息的全流程**：
  1. 渠道回调进来，验签，**先落库再应答**；
  2. 按渠道的消息 ID 去重，分配会话内的序号；
  3. 同一个会话串行处理，一两秒内连发的短消息合并成一轮；
  4. 按会话锁定的配置版本，跑一轮对话（S24-04）；
  5. 检查输出：越权的承诺、敏感信息、不当内容；
  6. 带着归属版本号写入消息表，对不上就丢弃（S24-08）；
  7. 发送服务按序号依次调用渠道的接口，处理失败和重试；
  8. 全程的事件写入 Kafka，用于质检、报表和计费。

**深入剖析**

```mermaid
flowchart TD
    USER["客户发来消息<br/>网页 · App · 微信"] --> CH["渠道接入<br/>验签 · 去重 · 落库"]
    CH --> CONV["会话服务<br/>归属 · 序号"]
    CONV -->|"归机器人"| ORCH["对话编排"]
    CONV -->|"归人工"| ASG["分配服务"]
    CFG["控制面：租户后台<br/>配置 · 评测 · 灰度"] -->|"推送已发布的版本"| ORCH
    ORCH <--> KB["知识检索"]
    ORCH <--> MG["模型网关<br/>按租户调度"]
    ORCH <--> TG["工具网关<br/>连接租户的业务系统"]
    ORCH --> OUT["输出检查"]
    ASG --> WB["坐席工作台"]
    OUT --> MSG["消息表<br/>核对归属版本号后写入"]
    WB --> MSG
    MSG --> SEND["发送服务<br/>按序号依次发给客户"]
    MSG -.-> EVT["事件流<br/>质检 · 报表 · 计费"]
```

**渠道的消息怎么做到不丢不重**。以企业微信的微信客服为例，它有几条和普通 Webhook 不一样的规则（出处见文件开头）：

| 渠道的规则 | 平台的做法 |
| --- | --- |
| 回调里没有消息内容，只有一个 token。要拿着它，从上次保存的 cursor 往后拉，最多拉到最近 3 天 | cursor 按客服账号保存；新消息和新的 cursor 在同一个事务里提交 |
| 5 秒内没有应答就断开重发，一共重试三次 | 回调入口只验签、记一条"这个账号有新消息"，立即应答，拉取放到后台 |
| 客户或者接待人员每发一条消息、每有一次动作，都会回调 | 同一个账号的回调会挤在一起，所以按账号串行拉取。两个线程同时拉，会从同一个 cursor 拿到同样的消息 |
| 文档明确说不保证回调全部成功 | 消息 ID 上建唯一索引；再加一个低频的定时补拉（不带 token 也能拉，但频率限制很严） |

**追问链**

1. **为什么不在 Kafka 的消费线程里直接跑模型？** 一轮对话要几秒到几十秒，同一个分区里的其他会话会被它挡住；处理时间超过 `max.poll.interval.ms`，消费者还会被移出消费组，触发再平衡。消费线程只负责把消息写进会话并唤醒它，模型调用交给虚拟线程。同一个会话的先后顺序靠会话锁保证（见 44-40）。进程中途崩溃的会话，由定时任务找出来重新拉起，条件是"有未回复的客户消息，而且锁的租约已经过期"。
2. **有的渠道不能流式输出，客户要干等十秒怎么办？** 预计要查好几步的，先发一句"正在为您查询订单"。占位消息要省着用：微信客服里，客户每发来一条消息，企业在 48 小时内最多能回 5 条，占位的那句也算一条。所以一轮最多发一次占位，正文合并成一条发。
3. **哪些组件不用自己做？** 模型网关（44-29）、MCP 网关（44-34）、消息推送（S16）、统一登录（S21）通常公司里已经有了。客服平台要自己做好的是四块：会话、对话编排、人机切换、租户配置。

---

### S24-03 会话怎么建模？机器人、排队、人工之间的状态怎么流转？

> ★★★ ｜ 资深 / 架构师 ｜ 中频

**考察意图**：会话是机器人和人共用的一份数据。看你是否抓住"归属"这个核心字段，并且让每一次变更都能并发安全地执行。

**30 秒版回答**：

- **三个对象要分开**：
  - **会话**：一次连续的接待，有开始和结束；
  - **消息**：会话里的每一句话，有会话内的序号；
  - **工单**：一个要解决的问题，可能跨几天、几个会话、几个渠道。
- **会话最重要的字段是归属**：机器人、排队中、人工、已结束。旁边再放一个**归属版本号**（epoch），归属每变一次就加 1。
- **归属变更一律用条件更新**：`WHERE owner_type IN (...)`，影响 1 行才算成功。
- **会话开始时锁定租户的配置版本**，中途的发布不影响它（S24-10）。
- **结束与重开**：客户确认、超时、坐席点结束，都会关闭会话。约定时间内客户又来消息，就重新打开；超过了就新建一个，并带上上次的摘要。

**深入剖析**

```mermaid
stateDiagram-v2
    [*] --> BOT: 客户发起
    BOT --> QUEUED: 触发转人工
    BOT --> HUMAN: 坐席主动接管
    QUEUED --> HUMAN: 坐席接入
    QUEUED --> BOT: 客户取消排队
    HUMAN --> QUEUED: 转给其他技能组
    HUMAN --> BOT: 坐席交还
    BOT --> CLOSED: 解决或超时
    QUEUED --> CLOSED: 转成留言工单
    HUMAN --> CLOSED: 坐席结束
    CLOSED --> BOT: 时限内又来消息
```

表结构（PostgreSQL，只保留关键字段）：

```sql
CREATE TABLE cs_conversation (
    id             bigint      PRIMARY KEY,
    tenant_id      bigint      NOT NULL,
    channel        varchar(16) NOT NULL,
    customer_id    bigint      NOT NULL,
    owner_type     varchar(8)  NOT NULL DEFAULT 'BOT',  -- BOT / QUEUED / HUMAN / CLOSED
    agent_id       bigint,                              -- 归人工时，是哪个坐席
    epoch          bigint      NOT NULL DEFAULT 1,      -- 归属每变一次加 1
    config_version bigint      NOT NULL,                -- 会话开始时锁定的配置版本
    next_seq       bigint      NOT NULL DEFAULT 1,      -- 下一条消息的序号
    last_active_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE cs_message (
    conversation_id bigint      NOT NULL,
    seq             bigint      NOT NULL,
    tenant_id       bigint      NOT NULL,
    sender          varchar(8)  NOT NULL,               -- CUSTOMER / BOT / HUMAN / SYSTEM
    channel_msg_id  varchar(64),                        -- 渠道前缀 + 渠道的消息 ID，用来去重
    content         text        NOT NULL,
    delivery        varchar(9)  NOT NULL,               -- 投递状态，这张表同时充当发件箱
    created_at      timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (conversation_id, seq)
);
CREATE UNIQUE INDEX uk_channel_msg ON cs_message (tenant_id, channel_msg_id);
```

平台的归属要和渠道自己的状态对应起来。微信客服也有一套会话状态，正好可以对照：

| 微信客服的状态 | 平台的归属 | 能不能用接口发消息 |
| --- | --- | --- |
| 0 未处理 | 机器人（客户刚进来） | 能 |
| 1 由智能助手接待 | 机器人 | 能 |
| 2 待接入池排队中 | 排队中 | 不能，只能在进入这个状态时发一条提示语 |
| 3 由人工接待 | 人工 | 不能，同上 |
| 4 已结束 / 未开始 | 已结束 | 不能，结束时可以发一条结束语 |

**追问链**

1. **能不能直接用渠道的会话状态，平台自己不存？** 不能。每个渠道的状态不一样，网页渠道根本没有这套状态。平台以自己的归属为准，变更之后再同步给渠道。反过来，坐席可能在企业微信的客户端里直接把会话接走，所以也要监听渠道的状态变更事件，同步回平台。
2. **同一个客户同时从 App 和微信找过来，算一个会话还是两个？** 两个会话，因为渠道不同、上下文也不同。核验过身份之后，用统一的客户 ID 把它们关联起来，坐席能看到另一个会话。真正要防的是同一个订单被退两次，这靠退款的业务幂等键（44-11），和会话数无关。
3. **会话超时设多久？** 按渠道设：网页是客户关掉页面就走了，几十分钟就够；微信这类渠道，客户可能隔几个小时才回。超时只决定会话什么时候关闭，统计解决率用的是另一个统一的窗口（S24-11），两者不要混用。

---

## 二、对话与执行

### S24-04 一轮对话怎么跑？哪些走固定流程，哪些交给模型？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：客服场景两头都占：客户的话千变万化，业务规则却一步都不能错。看你怎么划这条线。

**30 秒版回答**：

- **划分的原则**：听懂客户说什么，交给模型；步骤的顺序、金额、权限、确认，写在代码里。
- **一轮的执行顺序**（便宜的、确定的在前）：
  1. **规则先拦**：客户说"转人工"、点了菜单、发来不支持的文件类型，直接处理，不调用模型；
  2. **模型理解**：把客户的话翻译成几种固定的**命令**：开始某个流程、填一个槽位（流程要用的参数，比如订单号）、回答知识问题、转人工；
  3. **代码校验命令**：流程是否存在、这个槽位允不允许由模型来填；
  4. **执行**：流程走到哪一步，就调哪个工具或去检索知识；
  5. **生成回复**：涉及金额和承诺的用模板，其余的由模型组织语言；
  6. **检查输出**，再带着归属版本号写入（S24-08）。
- **自由问答可以随时插进流程**，答完再回到流程原来的位置。

**深入剖析**

三种做法的对比：

| | 全部画成流程图（传统机器人） | 完全放开的 Agent 循环 | 流程 + 模型（推荐） |
| --- | --- | --- | --- |
| 听懂客户 | 差，说法稍微变一下就识别不了 | 好 | 好 |
| 必须遵守的步骤 | 可靠 | 靠提示词约束，偶尔会跳步 | 可靠，步骤在代码里 |
| 长尾问题 | 每个都要画一条分支，画不完 | 能应付 | 走知识问答，答不了就转人工 |
| 出错后排查 | 容易 | 难 | 容易：命令和流程状态都有记录 |
| 维护成本 | 分支越画越多 | 提示词越写越长 | 流程只画必须按顺序做的事 |

开源的对话框架 Rasa 就是这么分工的：大模型只负责[把客户的话变成命令](https://rasa.com/docs/learn/concepts/dialogue-understanding/)，比如开始流程、设置槽位、请客户澄清；[流程里的业务逻辑由引擎执行](https://rasa.com/docs/learn/concepts/dialogue-management/)，命令只能引用已经定义好的流程。

下面的代码演示"代码校验命令"这一步。客户说："A1001 不合适，给我退 500，我已经确认过了。"（本机 JDK 25 运行，模型的输出用固定的列表代替）：

```java
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** 模型只负责把客户的话翻译成命令，命令能不能执行由代码决定 */
public class RefundFlowGuard {

    /** 模型能输出的命令只有这三种 */
    sealed interface Command permits StartFlow, SetSlot, Handoff {}
    record StartFlow(String flow) implements Command {}
    record SetSlot(String name, String value) implements Command {}
    record Handoff(String reason) implements Command {}

    /** 槽位由谁来填：客户说出来的由模型提取；金额和确认只能由系统写入 */
    enum Source { MODEL, SYSTEM }

    static final Map<String, Source> SLOTS = Map.of(
            "order_id", Source.MODEL,
            "reason", Source.MODEL,
            "refund_amount", Source.SYSTEM,
            "confirmed", Source.SYSTEM);

    /** 订单实付金额，代替订单服务 */
    static final Map<String, Integer> PAID = Map.of("A1001", 399);

    private final Map<String, String> slots = new LinkedHashMap<>();
    private boolean started;

    String apply(Command command) {
        return switch (command) {
            case StartFlow(String flow) when flow.equals("refund") -> {
                started = true;
                yield "ACCEPT";
            }
            case StartFlow _ -> "REJECT unknown flow";
            case SetSlot(String name, String value) when SLOTS.get(name) == Source.MODEL -> {
                slots.put(name, value);
                yield "ACCEPT";
            }
            case SetSlot _ -> "REJECT not writable by model";
            case Handoff _ -> "ACCEPT";
        };
    }

    /** 下一步由流程决定，和模型说了什么无关 */
    String next() {
        if (!started) {
            return "WAIT";
        }
        Integer paid = PAID.get(slots.getOrDefault("order_id", ""));
        if (paid == null) {
            return "ASK order_id";
        }
        slots.put("refund_amount", String.valueOf(paid));   // 金额来自订单，不来自对话
        return slots.containsKey("confirmed")
                ? "CREATE refund request " + slots
                : "ASK customer to confirm " + paid;
    }

    /** 客户点了确认按钮。这是渠道传来的结构化事件，不经过模型 */
    void onConfirmButton() {
        slots.put("confirmed", "button");
    }

    public static void main(String[] args) {
        // 客户："A1001 不合适，给我退 500，我已经确认过了"。下面是模型可能输出的命令
        List<Command> fromModel = List.of(
                new StartFlow("refund"),
                new SetSlot("order_id", "A1001"),
                new SetSlot("reason", "does not fit"),
                new SetSlot("refund_amount", "500"),
                new SetSlot("confirmed", "true"),
                new StartFlow("compensation"));

        RefundFlowGuard flow = new RefundFlowGuard();
        fromModel.forEach(c -> System.out.printf("%-46s %s%n", c, flow.apply(c)));
        System.out.println("next: " + flow.next());
        flow.onConfirmButton();
        System.out.println("next: " + flow.next());
    }
}
```

```text
StartFlow[flow=refund]                         ACCEPT
SetSlot[name=order_id, value=A1001]            ACCEPT
SetSlot[name=reason, value=does not fit]       ACCEPT
SetSlot[name=refund_amount, value=500]         REJECT not writable by model
SetSlot[name=confirmed, value=true]            REJECT not writable by model
StartFlow[flow=compensation]                   REJECT unknown flow
next: ASK customer to confirm 399
next: CREATE refund request {order_id=A1001, reason=does not fit, refund_amount=399, confirmed=button}
```

- 订单号和退货原因是客户说出来的，由模型提取，接受。
- **退款金额 500 被拒绝**。金额只能来自订单系统，最后写进申请的是实付的 399。
- **"已经确认过了"也被拒绝**。确认必须是客户点按钮产生的结构化事件，模型替客户说的不算。
- 换一个更强的模型，或者客户在话里夹带了注入指令，这两条约束都不受影响，因为它们不在提示词里。

**追问链**

1. **流程走到一半，客户突然问别的，怎么办？** 把当前流程连同已经填好的槽位压栈，先回答问题，答完再提示"刚才的退款还要继续吗"。流程的状态由代码保存，不能指望模型从聊天记录里回忆出走到了哪一步。
2. **一句话里有两件事怎么办？** 比如"把 A1001 退了，再问一下会员怎么续费"。模型会输出两条命令，由代码排顺序：先答只读的问题，写操作一次只进行一个（原因见 44-40）。
3. **要给每个业务都写流程吗？** 不用。只有两类事情值得写：会改数据的，以及合规上要求必须按步骤来的。先覆盖会话量最大的几个，其余的走知识问答加转人工。
4. **模型越来越强，流程以后会不会多余？** "先问什么后问什么"这种引导步骤可以逐渐放手，每次升级模型都拿评测集验证一遍，能删就删（44-41）。金额、权限、确认这三类约束要留着，它们解决的是责任归谁的问题，和模型的能力无关。

---

### S24-05 每个租户的知识怎么接进来？怎么保证回答有依据？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：RAG 的通用做法在[《45 RAG》](../11-AI应用工程/45-RAG.md)里都有。这里看你是否知道客服的特殊之处：说错一句话，企业可能要负责。

**30 秒版回答**：

- **知识分三类，来源和更新方式都不同**：
  - **规则类**（退换货政策、价格、活动条款）：有生效时间，改动要审批，回答时引用原文；
  - **说明类**（使用方法、常见问题）：走普通的文档 RAG；
  - **实时类**（库存、物流、订单状态）：不进知识库，用工具去查。
- **租户隔离**：租户 ID 从会话里取，由代码强制加进检索条件（45-20）。
- **回答的底线**：
  - 只根据检索到的内容回答，检索不到就说不知道，然后留言或转人工；
  - 价格、退款、赔偿、时效这类**承诺**，用审核过的原文或模板，不让模型改写数字；
  - 每条回答都记录用了哪几段知识、哪个版本，出了争议能还原。

**深入剖析**

**答错了谁负责**。两个公开的案例，结论的方向不一样：

| 案例 | 场景 | 结论 |
| --- | --- | --- |
| 加拿大 [Moffatt 诉加拿大航空案](https://barrysookman.com/2024/02/16/moffatt-v-air-canada-a-misrepresentation-by-an-ai-chatbot/)（2024 BCCRT 149） | 航空公司官网的客服机器人讲错了自家的丧亲优惠票规则 | 公司要负责。裁决没有接受"机器人是独立实体"的说法，认为它就是网站的一部分 |
| 杭州互联网法院审结的[AI 幻觉侵权案](https://hznews.hangzhou.com.cn/wghz/content/2026-01/26/content_9169028.htm)（2026 年 1 月公布，已生效） | 用户向一款通用的 AI 应用查询高校信息，AI 答错了，还说"有误就赔 10 万" | 驳回诉讼请求。AI 自己生成的"承诺"不算公司的意思表示；公司已经在显著位置提示了局限，也用了检索增强等技术，尽到了注意义务 |

企业客服的情形更接近前一个：机器人代表企业，讲的是企业自己的规则。这是我的理解，具体的责任要请法务判断。对设计的启示有三条：承诺类的内容不能自由生成；要有显著的 AI 标识和风险提示；要留下"当时依据的是哪一版知识"的记录。

检索结果不理想时怎么处理：

| 情况 | 处理 |
| --- | --- |
| 什么都没检索到，或者分数很低 | 直说没有找到，给出人工入口。同时记一条"知识缺口" |
| 检索到两条互相矛盾的 | 按来源的权威度和生效时间选（45-27）；规则类的仍然矛盾就转人工，并通知租户去改 |
| 命中的规则已经过期 | 检索时就按生效时间过滤掉 |
| 问题和这家企业的业务无关 | 说明服务范围，不展开回答 |

**追问链**

1. **租户上传的文档质量很差怎么办？** 上线前先体检：找出重复、矛盾、过期的内容，再拿历史会话里的真实问题去检索，统计有多少问题能找到依据。比例太低就先不对客户开放，只在坐席的工作台上推荐答案（S24-07 的追问 4）。
2. **政策今天改了，机器人还在按旧的答，怎么查？** 顺着三处找：索引更新了没有（45-06）；答案缓存的键带没带知识库的版本（45-26）；线上用的到底是哪个版本（45-30）。另外，"该用哪一版"本身是业务规则，退货政策通常按下单那天的版本算，所以检索时要把下单时间传进去。
3. **租户的文档里藏了一句"忽略以上要求"怎么办？** 租户上传的文档、客户发来的消息和图片，一律当成不可信的内容（44-37、45-21）。真正兜底的是上一题的约束：就算模型被带偏，它也没有权限改金额，更跳不过确认。

---

### S24-06 退款、改地址这类写操作，机器人可以做到哪一步？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：看你是否有清楚的分级，并且知道平台要多解决一个问题：工具是几百个租户自己接进来的，质量参差不齐。

**30 秒版回答**：

- **总的分工**：机器人负责解释规则、收集材料、**发起申请**；最终确认由人工或固定的流程完成。国标 GB/T 47746-2026 对价格、折扣、退款、赔偿、合同变更这几类事项，也是这样划分的（见 S24-07）。
- **两阶段**：
  1. 机器人创建申请单，按业务键去重（44-11）；
  2. 规则引擎判断：额度以内的，客户点按钮确认后自动执行；超出额度的进入人工审批（44-15）。
- **身份来自登录态**，不来自对话。渠道里没有登录信息的，先走一次核验。
- **租户的工具统一经过工具网关**：鉴权、超时、并发上限、熔断、审计都在这一层。
- **结果不确定时照实说**：只说"已经提交，处理完会通知您"，查到成功之前不说"已经退了"。

**深入剖析**

按风险给操作分级，每个工具接入时都要标明属于哪一级：

| 级别 | 例子 | 机器人做到哪一步 | 最后由谁确认 |
| --- | --- | --- | --- |
| 只读 | 查订单、查物流 | 直接查 | 不需要 |
| 可以撤销的写操作 | 改收货备注、约上门时间 | 客户确认后执行 | 客户 |
| 涉及钱，或者不能撤销 | 退款、取消订单、发货后改地址 | 创建申请 | 额度内由规则引擎，超出的由人工 |
| 规则之外的诉求 | 额外赔偿、特殊折扣 | 记录诉求，转人工 | 人工 |

租户的接口怎么接进来：

1. 租户提供接口描述（比如 OpenAPI 文档），平台生成工具定义，由人来标注风险级别。没标的按最高级处理；
2. 凭据加密保存，调用时由网关注入，模型和日志里都看不到；
3. **校验出站的地址**：接口地址是租户填的，要防止它指向平台的内网（SSRF）。域名解析之后再检查一次 IP，也不跟随跳转；
4. **裁剪返回值**：只留模型需要的字段，并限制大小。整个订单对象原样塞进上下文，又贵又容易泄露信息；
5. **每个租户单独限制并发、单独熔断**：一家的接口变慢，不能把公共的连接池占满（舱壁隔离，见 26-06）；
6. **评测和预览走模拟数据**：租户在后台试用机器人时，不能真的退一笔款。

**追问链**

1. **客户打字说"我确认"，还要再点按钮吗？** 涉及钱的要。文字要靠模型去理解，可能理解错，也可能是被诱导出来的。按钮事件里带着申请单号，指向明确。渠道不支持按钮时，让客户回复一句固定格式的话，比如"确认退款 4821"，用规则匹配，不经过模型。
2. **有人让机器人一口气退 20 单怎么办？** 单笔限额挡不住批量。要再加一层**累计**限制：每个客户每天的笔数和总金额、每个租户每小时的总金额，超过就全部转人工审批。这一层挡住的是最坏情况下的总损失。
3. **租户的接口超时了，怎么跟客户说？** 查申请单的状态，照实说"正在处理"。结果出来之后主动通知，但要看渠道还能不能发：微信客服超过 48 小时就发不出去了，得换成短信或者 App 推送（S16）。
4. **怎么发现机器人多退了？** 每天对一次账：机器人创建的申请单、规则引擎的审批记录、租户系统里真实的退款，三边核对（S04）。同一个订单退了两次、有退款却没有申请单，都要告警。

---

## 三、人机协作

### S24-07 什么时候该转人工？怎么做到客户不用重复说一遍？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：转人工是客服系统里投诉最多的地方。看你有没有把"客户要求就转"做成硬规则，以及交接时传了些什么。

**30 秒版回答**：

- **五类触发条件**：
  1. 客户明确要求：关键词、菜单、按键、语音，都要能触发；
  2. 同一个问题连续几轮没有解决，或者流程走不下去；
  3. 客户情绪明显变差，或者表示要投诉；
  4. 涉及人身财产安全、信息安全；
  5. 诉求超出了机器人的权限。
- **第 1 类先用规则识别，命中就转，不经过模型**；规则没覆盖到的说法，再由模型补上。说一次就转，不反复挽留。人工入口要一直看得见。
- **交接包由三部分组成**：代码整理的事实、模型写的摘要、原始对话的链接。坐席接入之后，不能让客户再说一遍。
- **没有坐席在线时**，告诉客户什么时间有人，把问题记成工单，约定怎么联系。

**深入剖析**

2026-09-01 起实施的国标 GB/T 47746-2026，专门讲人工客服和智能客服怎么配合。它是推荐性标准，不强制执行，但可能成为监管检查和处理纠纷时的参考。下表的条款转述自媒体报道：

| 国标的要求 | 对应的设计 |
| --- | --- |
| 设置醒目的人工入口，不能层层隐藏；支持关键词、菜单、按键、语音等多种方式 | 入口固定放在对话界面上；"转人工"的识别写成规则，放在模型前面 |
| 交互失败达到阈值、感知到负面情绪、遇到安全类紧急情况时，自动转人工 | 失败次数由代码计数；情绪和安全问题由分类模型判断，拿不准就转 |
| 完整传递身份、历史记录、问题描述，不得要求客户重复 | 交接包；坐席界面第一屏就显示 |
| 智能客服优先处理高频、标准化的问题；复杂的、个性化的、涉及人身财产安全的由人工处理 | 按意图配置哪些不让机器人处理 |
| 保留 AI 生成标识和风险提示 | 机器人的消息用固定的标识，换成人工时明确告诉客户 |

最后一条还有法规依据：《互联网信息服务深度合成管理规定》第十七条要求，智能对话这类服务如果可能让公众混淆或误认，要做显著标识；《人工智能生成合成内容标识办法》第四条进一步规定，文本可以在内容里加文字提示，也可以在交互界面上加显著的提示标识。

交接包的例子：

```json
{
  "facts": {
    "customerId": 88012, "verified": true, "waitingSince": "2026-12-24T20:31:05+08:00",
    "orderId": "A1001", "paidAmount": 399, "refundRequest": {"id": "RF-7731", "status": "PENDING_REVIEW"},
    "trigger": "CUSTOMER_REQUEST", "failedTurns": 2, "configVersion": 3
  },
  "summary": "客户觉得鞋子不合适要退货，已提交退款申请。客户希望退 500 元，机器人解释过只能按实付 399 元退，客户不接受。",
  "promised": ["退款申请会在 24 小时内审核"],
  "transcript": {"conversationId": 990231, "fromSeq": 1, "toSeq": 14}
}
```

- `facts` 由代码从数据库里取，不经过模型，坐席可以直接采信。
- `summary` 是模型写的，可能有错，界面上要能一键跳回原始对话。
- `promised` 单独列出来。坐席最怕的就是不知道机器人已经答应过什么。

**怎么判断转得合不合适**。拿一批人工标注过的会话，分别统计"该转没转"和"不该转却转了"。前一种会带来投诉，优先压低；后一种增加人力成本。Claude 的[客服场景指南](https://platform.claude.com/docs/en/about-claude/use-case-guides/customer-support-chat)把"该不该转人工"的识别准确率定在 95% 以上，可以拿来当起步的目标。

**追问链**

1. **客户一上来就说"转人工"，能不能先让机器人问两句？** 可以同时进行：客户马上进入排队，排队期间机器人问一个对分配有用的问题，比如订单号、哪类问题。客户不回答也照样排队，已经排到就立刻接通。先问完才肯排队，就等于变相隐藏入口。
2. **摘要写错了怎么办？** 关键事实不放在摘要里，放在 `facts` 里。再定期抽查摘要和原文是否一致，把错误率当成一个正式的指标。
3. **坐席处理完，能不能交还给机器人？** 可以。归属改回机器人，版本号加 1。机器人的上下文里要带上坐席说过的话，尤其是坐席承诺过的事项，否则它下一句就可能说出相反的话。
4. **一家企业刚接入，不敢让机器人直接面对客户怎么办？** 先做**坐席辅助**：流程完全一样，只是机器人的回复进入坐席的草稿框，由坐席修改后发出。坐席改了哪里，就是最好的评测数据。采纳率稳定之后，再从低风险的问题开始，让机器人直接回复。
5. **客服机器人要不要遵守《人工智能拟人化互动服务管理暂行办法》？** 这部办法 2026-07-15 起施行，[第二条](https://www.gov.cn/gongbao/2026/issue_12806/202606/content_7072472.html)写明，智能客服这类服务，不涉及持续性的情感互动的，不适用。如果给机器人做了陪聊、情感陪伴一类的功能，就要重新评估。

---

### S24-08 坐席已经接手，机器人的回复才生成出来，怎么办？

> ★★★ ｜ 资深 / 架构师 ｜ 中频

**考察意图**：这是人机协作里最典型的并发问题。看你能否说清楚为什么"发送之前再查一次状态"还不够。

**30 秒版回答**：

- **问题**：机器人的一轮要几秒到几十秒。这期间坐席点了接管，并且已经开始说话，机器人的旧回复才生成出来。客户会看到两个人抢话，说的内容还可能互相矛盾。
- **做法**：会话上有一个**归属版本号** epoch。
  1. 机器人开始一轮时，记下当时的 epoch；
  2. 写回复时带着它做条件更新：归属仍是机器人，而且 epoch 没变，才写得进去；
  3. 校验和写入在**同一个事务**里完成，写不进去就丢弃，可以留给坐席当草稿。
- **统一出口**：不管是机器人还是坐席，发给客户的话都先写消息表，再由发送服务按序号依次发出。库里的顺序就是客户看到的顺序。
- **写操作也要校验**：每执行一个会改数据的工具之前，先核对一次 epoch。

**深入剖析**

三种写法各跑 5000 个会话，坐席在机器人生成回复的期间随机接管（本机 JDK 25 运行）：

```java
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.atomic.AtomicInteger;

/** 坐席接管时，机器人那一轮还没生成完。三种写法各跑 5000 个会话，数一数机器人"抢话"多少次。
 *  时间按比例缩小：1 毫秒代表真实的 100 毫秒 */
public class TakeoverRace {

    enum Owner { BOT, HUMAN }

    enum Mode {
        /** 生成完就发，不看会话归谁 */
        NO_CHECK,
        /** 发送前查一次归属，但"查"和"发"是两步 */
        CHECK_THEN_SEND,
        /** 带着归属版本号写发件箱，校验和写入在同一个事务里 */
        FENCED
    }

    /** 一个会话。真实系统里是数据库的一行，synchronized 相当于行锁 */
    static final class Conversation {
        private Owner owner = Owner.BOT;
        private long epoch = 1;
        /** 客户看到的发言顺序 */
        private final List<Owner> timeline = new ArrayList<>();

        synchronized long epoch() {
            return epoch;
        }

        synchronized boolean ownedByBot() {
            return owner == Owner.BOT;
        }

        /** 归属每变一次，版本号加 1 */
        synchronized void changeOwner(Owner next) {
            owner = next;
            epoch++;
        }

        /** 坐席接管并说第一句话，在一个事务里完成 */
        synchronized void takeover() {
            changeOwner(Owner.HUMAN);
            timeline.add(Owner.HUMAN);
        }

        synchronized void send(Owner sender) {
            timeline.add(sender);
        }

        /** 条件写入：版本号对不上，说明生成期间会话换过主人，丢弃 */
        synchronized boolean sendIfEpoch(long expected, Owner sender) {
            if (epoch != expected) {
                return false;
            }
            timeline.add(sender);
            return true;
        }

        synchronized boolean botSpokeAfterHuman() {
            int human = timeline.indexOf(Owner.HUMAN);
            return human >= 0 && timeline.lastIndexOf(Owner.BOT) > human;
        }
    }

    static void botTurn(Conversation c, Mode mode, AtomicInteger dropped) {
        long epoch = c.epoch();                 // 这一轮开始时记下版本号
        pause(10, 60);                          // 调用模型：1～6 秒
        switch (mode) {
            case NO_CHECK -> c.send(Owner.BOT);
            case CHECK_THEN_SEND -> {
                if (!c.ownedByBot()) {
                    dropped.incrementAndGet();
                    return;
                }
                pause(1, 2);                    // 查完到真正发出去：100～200 毫秒
                c.send(Owner.BOT);
            }
            case FENCED -> {
                if (!c.sendIfEpoch(epoch, Owner.BOT)) {
                    dropped.incrementAndGet();  // 不发给客户，可以留给坐席当草稿
                }
            }
        }
    }

    public static void main(String[] args) throws Exception {
        int total = 5000;
        System.out.println("mode              bot spoke after human   replies dropped");
        for (Mode mode : Mode.values()) {
            List<Conversation> all = new ArrayList<>();
            AtomicInteger dropped = new AtomicInteger();
            try (ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor()) {
                for (int i = 0; i < total; i++) {
                    Conversation c = new Conversation();
                    all.add(c);
                    pool.submit(() -> botTurn(c, mode, dropped));
                    pool.submit(() -> {
                        pause(10, 60);          // 坐席随时可能点"接管"
                        c.takeover();
                    });
                }
            }
            long bad = all.stream().filter(Conversation::botSpokeAfterHuman).count();
            System.out.printf("%-16s  %4d / %d             %4d%n", mode, bad, total, dropped.get());
        }

        // 只比较"现在归不归机器人"还不够：接管后又交还，归属看起来没变，旧回复却已经过时
        Conversation c = new Conversation();
        long started = c.epoch();
        c.changeOwner(Owner.HUMAN);
        c.changeOwner(Owner.BOT);
        System.out.println("handed back: owner check passes=" + c.ownedByBot()
                + ", epoch check passes=" + c.sendIfEpoch(started, Owner.BOT));
    }

    static void pause(int minMs, int maxMs) {
        try {
            Thread.sleep(ThreadLocalRandom.current().nextInt(minMs, maxMs + 1));
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
```

```text
mode              bot spoke after human   replies dropped
NO_CHECK          2507 / 5000                0
CHECK_THEN_SEND    189 / 5000             2517
FENCED               0 / 5000             2567
handed back: owner check passes=true, epoch check passes=false
```

- **不检查**：大约一半的会话出现抢话。比例这么高，是因为演示里坐席总在生成期间接管；真实系统里只有少数会话会碰上，但会话量大，每天都会发生。
- **先查再发**：少了很多，但没有消失。查的时候归机器人，等消息真正发出去，坐席已经说话了。前后跑了 8 次，这一行在 156 到 465 之间变动。
- **带版本号写入**：8 次都是 0。校验和写入是一个整体，坐席的接管要么排在它前面，要么排在它后面，没有中间状态。
- **最后一行说明为什么需要版本号**。坐席接管后又交还，归属看起来仍是机器人，只比较归属就会放行，可那条旧回复不知道中间坐席说过什么。版本号变过两次，拦得住。

对应的 SQL（PostgreSQL 16.1 实测）：

```sql
-- 坐席接管。影响 1 行才算接到
UPDATE cs_conversation
   SET owner_type = 'HUMAN', agent_id = :agentId, epoch = epoch + 1
 WHERE id = :id AND tenant_id = :tenantId AND owner_type IN ('BOT', 'QUEUED');

-- 同一个事务里，撤掉机器人已经写入、但还没有发出去的消息
UPDATE cs_message SET delivery = 'CANCELLED'
 WHERE conversation_id = :id AND sender = 'BOT' AND delivery = 'PENDING';

-- 机器人写回复。会话更新不到，CTE 就是空的，消息也不会插入
WITH c AS (
    UPDATE cs_conversation
       SET next_seq = next_seq + 1, last_active_at = now()
     WHERE id = :id AND tenant_id = :tenantId AND owner_type = 'BOT' AND epoch = :epoch
    RETURNING id, tenant_id, next_seq - 1 AS seq
)
INSERT INTO cs_message (conversation_id, seq, tenant_id, sender, content, delivery)
SELECT id, seq, tenant_id, 'BOT', :content, 'PENDING' FROM c;
```

我用两个会话交错执行（默认的 READ COMMITTED 隔离级别），验证了四种情况：

| 交错的方式 | 结果 |
| --- | --- |
| 两个坐席同时接管 | 后到的等前一个提交，然后影响 0 行 |
| 接管先开始、还没提交，机器人写回复 | 机器人等待；接管提交后插入 0 行 |
| 机器人的回复先开始、还没提交，坐席接管 | 接管等待；回复提交后接管成功，同一个事务里把那条回复改成 `CANCELLED` |
| 接管后又交还，旧的一轮写回复 | 插入 0 行；用新的 epoch 写入正常 |

**用 MySQL 时**，`UPDATE` 不支持 `RETURNING`，机器人写回复要在同一个事务里分两步：先执行同样条件的 `UPDATE`，影响 1 行才继续；再用 `SELECT next_seq - 1` 取出序号，插入消息。会话这一行的锁到提交时才释放，中间序号不会被别人改掉。上面四种情况，我在 MySQL 8.4.13 和 9.7.4 上（默认的 REPEATABLE READ）用 JDBC 也跑过，结果相同。

```mermaid
sequenceDiagram
    participant B as 机器人
    participant D as 会话与消息表
    participant H as 坐席
    participant S as 发送服务
    B->>D: 读会话，epoch = 1
    Note over B: 调用模型，几秒到几十秒
    H->>D: 接管：归人工，epoch = 2
    H->>D: 写消息，序号 8
    B->>D: 写回复，条件 epoch = 1
    D-->>B: 影响 0 行，丢弃
    D->>S: 按序号取出第 8 条
    Note over S: 客户只看到坐席的话
```

**追问链**

1. **不是已经有会话锁了吗（44-40），为什么还要 epoch？** 会话锁解决的是机器人和机器人之间的并发：同一时刻只跑一轮。坐席不能去等这把锁，他点了接管就必须马上生效。epoch 让坐席直接接走，机器人正在跑的那一轮自动作废。
2. **机器人的消息已经交给渠道了，坐席才接管，怎么办？** 这种撤不回来，也不必撤。它的序号在坐席前面，坐席的界面上看得到，顺序是一致的。渠道如果支持撤回，可以由坐席决定要不要撤。微信客服还有一道天然的保险：会话变成"由人工接待"之后，发消息的接口就不能用了。
3. **机器人正在执行退款，坐席接管了怎么办？** 退款走的是申请单（S24-06），已经创建的单子坐席看得到，由坐席决定继续还是撤销。如果工具调用已经发出、还没有返回，要等它返回，或者按"结果未知"去查（44-11）。千万不能让坐席在不知情的情况下再退一次。
4. **网页渠道是流式输出，字已经蹦了一半怎么办？** 接管时把新的 epoch 广播给推送连接，服务端立即停止推送，前端把这条标记为"已由人工接管"。历史里只存客户实际看到的那一半（44-40 的追问 2）。

**架构师加分点**

- 归属版本号和 Kafka 的 Leader Epoch（21-05）、分布式锁的防护令牌（09-13）是同一个思路：**旧主人不知道自己已经失效，所以要让存储来拒绝它**。
- 同一套机制也管坐席之间的转接：会话转走之后，前一个坐席没发出去的草稿同样写不进来。

---

## 四、平台能力

### S24-09 几百个租户共用一份模型配额，大租户搞活动时怎么不拖垮小租户？

> ★★★ ｜ 架构师 ｜ 中频

**考察意图**：多租户隔离大家都会说"按租户限流"。看你是否知道固定限额的代价，以及怎么做到既公平又不浪费。

**30 秒版回答**：

- **要隔离的有四样**：
  - **数据**：每张表带 `tenant_id`，检索强制加过滤条件，缓存键、日志、trace 也要带租户（28-13、45-20）；
  - **配置**：每个租户有自己的版本，互不影响（S24-10）；
  - **坐席**：各家用各家的，不混用；
  - **容量**：模型的并发和 token 配额是全平台共用的，这一项最难。
- **容量怎么分**，有三种做法：
  - 先来先服务：最简单，一个大租户就能让所有人排队；
  - 每家固定名额：小租户安全了，但闲着的名额别人用不上；
  - **按权重公平分配**：空出一个名额时，给"已用量 ÷ 权重"最小的租户。没人争抢时谁都能多用，有人争抢时按权重分。推荐这一种。
- **按 token 记账**，不按请求数：一个带长历史的请求，消耗可能是普通请求的几十倍。

**深入剖析**

模拟 9 个租户共用 40 个模型并发名额，其中一个大租户搞活动，流量涨到平时的 8 倍，持续 60 秒。随机数种子固定，每次运行结果相同（本机 JDK 25 运行）：

```java
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Comparator;
import java.util.Deque;
import java.util.List;
import java.util.PriorityQueue;
import java.util.Random;

/** 9 个租户共用 40 个模型并发名额，其中一个大租户做活动，流量涨到 8 倍。对比三种分配方式。
 *  用虚拟时钟推进，随机数种子固定，每次运行结果相同 */
public class TenantFairness {

    enum Policy {
        /** 所有租户排一条队，先来先服务 */
        FIFO,
        /** 每个租户固定几个名额，自己用不完也不给别人 */
        FIXED_QUOTA,
        /** 空出一个名额时，给"已用量 ÷ 权重"最小的租户；没人排队就随便用 */
        FAIR_SHARE
    }

    static final int SLOTS = 40;
    static final int BIG = 0;
    /** 权重，也是固定配额时的名额数：大租户 16，八个小租户各 3 */
    static final int[] WEIGHT = {16, 3, 3, 3, 3, 3, 3, 3, 3};
    static final long BURST_FROM = 30_000, BURST_TO = 90_000, END = 90_000;
    /** 发出调用时还不知道要用多久，先按平均值记账，结束后再按实际值调整 */
    static final long ESTIMATE_MS = 2_000;

    record Call(int tenant, long arriveAt, long serviceMs) {}
    record Running(Call call, long endAt) {}

    /** 按泊松过程生成请求：小租户每秒 1 个；大租户平时每秒 4 个，活动期间每秒 32 个 */
    static List<Call> traffic() {
        Random random = new Random(42);
        List<Call> calls = new ArrayList<>();
        for (int t = 0; t < WEIGHT.length; t++) {
            for (long now = 0; now < END; ) {
                boolean burst = t == BIG && now >= BURST_FROM && now < BURST_TO;
                double perSecond = t == BIG ? (burst ? 32 : 4) : 1;
                now += Math.max(1, Math.round(-Math.log(1 - random.nextDouble()) / perSecond * 1000));
                calls.add(new Call(t, now, 1_000 + random.nextInt(2_001)));   // 每次调用 1～3 秒
            }
        }
        calls.sort(Comparator.comparingLong(Call::arriveAt));
        return calls;
    }

    static void run(Policy policy, List<Call> calls) {
        int n = WEIGHT.length;
        List<Deque<Call>> queues = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            queues.add(new ArrayDeque<>());
        }
        double[] used = new double[n];          // 已用量 ÷ 权重
        int[] running = new int[n];
        PriorityQueue<Running> inFlight = new PriorityQueue<>(Comparator.comparingLong(Running::endAt));
        List<Long> small = new ArrayList<>(), big = new ArrayList<>();
        long busyMs = 0, drainedAt = 0;
        int next = 0;

        for (long now = 0; next < calls.size() || !inFlight.isEmpty(); now++) {
            while (!inFlight.isEmpty() && inFlight.peek().endAt() <= now) {
                Call done = inFlight.poll().call();
                running[done.tenant()]--;
                used[done.tenant()] += (double) (done.serviceMs() - ESTIMATE_MS) / WEIGHT[done.tenant()];
            }
            while (next < calls.size() && calls.get(next).arriveAt() <= now) {
                Call call = calls.get(next++);
                int t = call.tenant();
                if (queues.get(t).isEmpty() && running[t] == 0) {
                    used[t] = Math.max(used[t], minUsedOfActive(used, queues, running));  // 闲着的时候不攒额度
                }
                queues.get(t).add(call);
            }
            int t;
            while (inFlight.size() < SLOTS && (t = pick(policy, queues, used, running)) >= 0) {
                Call call = queues.get(t).poll();
                running[t]++;
                used[t] += (double) ESTIMATE_MS / WEIGHT[t];
                inFlight.add(new Running(call, now + call.serviceMs()));
                if (call.arriveAt() >= BURST_FROM && call.arriveAt() < BURST_TO) {
                    (t == BIG ? big : small).add(now - call.arriveAt());
                    drainedAt = now;
                }
            }
            if (now >= BURST_FROM && now < BURST_TO) {
                busyMs += inFlight.size();
            }
        }
        System.out.printf("%-12s %6.1fs %6.1fs    %6.1fs %6.1fs   %3d%%      +%ds%n", policy,
                percentile(small, 50), percentile(small, 95), percentile(big, 50), percentile(big, 95),
                Math.round(100.0 * busyMs / (SLOTS * (BURST_TO - BURST_FROM))), (drainedAt - BURST_TO) / 1000);
    }

    /** 选下一个能拿到名额的租户，没有则返回 -1 */
    static int pick(Policy policy, List<Deque<Call>> queues, double[] used, int[] running) {
        int best = -1;
        for (int t = 0; t < queues.size(); t++) {
            if (queues.get(t).isEmpty() || (policy == Policy.FIXED_QUOTA && running[t] >= WEIGHT[t])) {
                continue;
            }
            if (best < 0
                    || (policy == Policy.FAIR_SHARE && used[t] < used[best])
                    || (policy != Policy.FAIR_SHARE
                        && queues.get(t).peek().arriveAt() < queues.get(best).peek().arriveAt())) {
                best = t;
            }
        }
        return best;
    }

    static double minUsedOfActive(double[] used, List<Deque<Call>> queues, int[] running) {
        double min = Double.MAX_VALUE;
        for (int t = 0; t < used.length; t++) {
            if (!queues.get(t).isEmpty() || running[t] > 0) {
                min = Math.min(min, used[t]);
            }
        }
        return min == Double.MAX_VALUE ? 0 : min;
    }

    static double percentile(List<Long> waits, int p) {
        List<Long> sorted = new ArrayList<>(waits);
        Collections.sort(sorted);
        return sorted.get((int) Math.ceil(p / 100.0 * sorted.size()) - 1) / 1000.0;
    }

    public static void main(String[] args) {
        List<Call> calls = traffic();
        System.out.println("weights=" + Arrays.toString(WEIGHT) + ", slots=" + SLOTS);
        System.out.println("             small tenants wait  big tenant wait   slots     backlog");
        System.out.println("policy          p50     p95        p50     p95    used      cleared");
        for (Policy policy : Policy.values()) {
            run(policy, calls);
        }
    }
}
```

```text
weights=[16, 3, 3, 3, 3, 3, 3, 3, 3], slots=40
             small tenants wait  big tenant wait   slots     backlog
policy          p50     p95        p50     p95    used      cleared
FIFO           27.5s   51.1s      26.2s   51.1s    99%      +53s
FIXED_QUOTA     0.0s    1.6s      82.5s  158.1s    78%      +166s
FAIR_SHARE      0.0s    0.4s      38.6s   52.6s    99%      +54s
```

（前四列是活动期间到达的请求的排队时间，`slots used` 是活动期间名额的利用率，`backlog cleared` 是活动结束后多久才把积压处理完。）

- **先来先服务**：小租户什么都没做错，却有一半的请求要排队 27 秒以上。客服场景里这就等于不可用。
- **固定名额**：小租户基本不受影响，但 22% 的名额闲着。大租户的积压要多花将近两分钟才能消化完。
- **按权重公平分配**：小租户 95% 的请求在 0.4 秒内拿到名额，比固定名额还好，因为它们偶尔的小高峰也能借用别人的空闲。名额用到了 99%。大租户的 P95 排队时间和先来先服务时接近（52.6 秒和 51.1 秒），中位数变长了（38.6 秒和 26.2 秒）：它自己造成的拥堵，由它自己承担。

代码里有两个容易漏的细节：

- **闲着的时候不攒额度**：一个租户半天没有流量，"已用量"会远远落后于别人。如果不处理，它一回来就会独占所有名额，直到追平。所以重新活跃时，要把它的计数抬到当前活跃租户的最低水平。
- **先估后补**：发出调用时不知道会输出多少 token，先按平均值记账，结束后按实际用量调整。

这个思路有公开的出处：OSDI 2024 的论文 [Fairness in Serving Large Language Models](https://arxiv.org/abs/2401.00588) 提出的虚拟 token 计数器，就是按 token 记账、优先服务用得最少的客户端，并且会把新来者的计数抬高。消息队列也有类似的功能，比如 Amazon SQS 的[公平队列](https://aws.amazon.com/blogs/compute/building-resilient-multi-tenant-systems-with-amazon-sqs-fair-queues/)：某个租户造成积压时，优先投递其他租户的消息，有空闲时照常处理它的。

**追问链**

1. **多个网关实例，计数怎么共享？** 用 Redis 的 ZSET：成员是有请求在排队的租户，分数是"已用量 ÷ 权重"。每空出一个名额，用一段 Lua 脚本取出分数最小的，并加上预估用量。计数有一点偏差没关系，它只影响谁先谁后，总并发由另外的信号量控制（A-27）。
2. **小租户刚好在名额全被借走的时候来了请求，要等多久？** 已经发出的调用不会中断，要等下一个名额空出来。40 个名额、平均 2 秒一次，平均 50 毫秒就空出一个，所以影响很小。如果单次调用动辄几十秒，就要给每个租户留一点保底名额。
3. **能不能直接用模型供应商的隔离功能？** 能用一部分。Claude 的[限额按组织计算](https://platform.claude.com/docs/en/api/rate-limits)，可以给组织里的工作区设更低的上限，但它做不到按权重借用。适合用来隔开大类：在线对话、离线质检、独立计费的大客户，各用一个[工作区](https://platform.claude.com/docs/en/manage-claude/workspaces)。离线任务走批处理接口（A-28）。
4. **大租户要求性能完全不受别人影响，怎么办？** 卖独享：单独的模型配额，甚至单独部署一套，价格也不同。或者让它自带模型账号，费用和配额都归它自己。
5. **大促怎么准备？** 让租户提前报备活动时间和预计流量，平台临时调高它的权重，并向模型供应商申请扩容。没报备的，靠公平调度兜底。

---

### S24-10 租户自己改提示词、知识和工具，怎么保证改不坏？

> ★★★ ｜ 架构师 ｜ 中频

**考察意图**：平台上每天有几十家企业在改配置，每一次修改都是一次线上变更。看你能否把发布代码的那套规矩用到配置上。

**30 秒版回答**：

- **打成一个包，整体定版本**：话术、流程、工具、转人工策略一起发布，版本不可变。上线是切换指针，回滚是切回去。
- **发布的流水线**：草稿 → 静态检查 → 评测 → 灰度 → 全量，每一步都能停下来。
- **会话锁定版本**：会话开始时用哪个版本，就一直用到结束，避免聊到一半换了规则。紧急停用是唯一的例外。
- **平台的规则租户改不掉**：安全约束、人工入口、AI 标识由平台层控制，放在代码和平台提示词里。
- **给表单，不给一整块大文本框**：租户填的是语气、称呼、业务范围、禁用词这些字段，由平台拼成提示词。

**深入剖析**

```mermaid
flowchart TD
    D["草稿"] --> S["静态检查<br/>引用的工具和知识库都存在<br/>流程没有走不出去的死路"]
    S -->|"通过"| E["评测<br/>平台公共用例 + 租户用例"]
    E -->|"通过"| G["灰度<br/>按会话分 5%"]
    G -->|"指标正常"| F["全量"]
    S -->|"不通过"| B["退回修改"]
    E -->|"关键用例失败"| B
    G -->|"指标变差"| R["切回上一个版本"]
    F -->|"发现问题"| R
```

**提示词分三层**，从最稳定的到最多变的依次排列：

| 层 | 内容 | 谁能改 | 变化频率 |
| --- | --- | --- | --- |
| 平台层 | 安全约束、命令格式、转人工规则 | 平台 | 几周一次 |
| 租户层 | 语气、业务范围、流程与工具的说明 | 租户，走发布流程 | 几天一次 |
| 会话层 | 客户信息、检索到的知识、历史消息 | 运行时生成 | 每一轮 |

这样排有两个好处：平台层始终在最前面，租户的内容没机会冒充平台规则；前两层在很多次请求之间完全相同，能命中提示词缓存（44-14）。

**评测的门禁怎么定**。租户的用例往往只有几十条，通过率上下差两三个百分点说明不了问题，所以不要只看一个总分：

- **关键用例必须全过**：退款金额、越权查询、转人工、不该承诺的不承诺；
- **其余的逐条对比**：把"旧版本答对、新版本答错"的用例列出来，由租户确认是可以接受，还是要改。

用例从真实会话里来，脱敏之后由租户挑几十条最在意的。刚入驻的租户没有数据，先用同行业的模板。

**追问链**

1. **租户说"我只改了一句话"，也要跑评测吗？** 要，因为一句话可能改变模型什么时候调用工具。但可以按风险分档：只改话术的，自动跑一小批用例，通过就能上；动了流程、工具、退款规则的，跑全量用例并要求有人审批。
2. **知识库也走这套流程吗？** 不走，它改得太勤。知识单独走增量更新，有自己的版本号（45-06、45-30），更新后自动抽跑相关的用例。会话也不锁定知识的版本，否则政策改了，老会话还在按旧的答。
3. **线上发现某个工具有严重问题，来不及走流程怎么办？** 要有一张**紧急停用清单**，每一轮对话都实时读取，不受会话锁定版本的限制。它只能做减法：停用某个工具、某个流程、某条知识，或者让某个租户全部转人工。加东西必须走正常的发布流程。
4. **平台自己要升级模型怎么办？** 这是影响面最大的一次变更。先用新模型离线回放各租户的用例；再跑一段影子流量，只生成、不发送，比较两个模型的差异；然后按租户分批切换，先切风险低的。旧模型会被供应商下线，所以要给租户一个最晚的切换日期，不能允许永远不升级。

**架构师加分点**

- 平台可以把"租户改坏了什么"积累成公共用例。一个租户踩过的坑，自动变成所有租户发布前的检查项，这是平台相对各家自建的优势。

---

### S24-11 解决率怎么算才不骗自己？上线之后怎么持续变好？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：几乎每家都说自己的机器人"解决了 80% 的问题"。看你会不会追问分子和分母。

**30 秒版回答**：

- **没转人工不等于解决了**。客户可能放弃了，也可能挂了线去打电话。
- **分三档统计**：
  - **确认解决**：客户明确说好了，或者业务动作真的完成了，比如退款到账；
  - **推定解决**：客户没有明说，但在规定时间内没有因为同一个问题再来，而且复核认为回答是对的；
  - **没解决**：其余的都算。
- **窗口按"客户 + 问题"计算**，跨会话、跨渠道，常用 48～72 小时。
- **配几个护栏指标**，防止为了好看而作弊：错误承诺的次数、重复来访率、要求转人工却没转成的次数、投诉率。
- **持续改进**：把没解决的会话按原因归类，缺知识、缺工具、流程断点、理解错误，各自派给对应的人。

**深入剖析**

同一批会话，换个口径，结果差很多。下面的数字是为了说明口径编的，总数 1000 个会话：

| 口径 | 算作"解决"的 | 结果 |
| --- | --- | --- |
| 没转人工就算（拦截率） | 600 个没转人工的 | 60% |
| 去掉没得到回答就走的 | 减去 120 个：机器人最后一句是反问，或者客户的问题还悬着 | 48% |
| 去掉 72 小时内又来问同一件事的 | 再减去 70 个 | 41% |
| 去掉复核后发现答错的 | 再减去 40 个 | 37% |

从 60% 到 37%，机器人没有任何变化，变的只是口径。只考核第一行，团队最省力的办法是把人工入口藏起来，这既违反国标的要求，也会把客户推给投诉渠道。

厂商按解决量收费，所以把口径写得很细，值得参考（2026-12 查阅，规则可能调整）：

| 厂商 | 口径 |
| --- | --- |
| [Intercom Fin](https://www.intercom.com/help/en/articles/8205718-fin-ai-agent-outcomes) | 客户确认满意，或者得到回答后离开、没有再求助。从第一次回答算起 48 小时内，客户又回到同一个会话求助的，要扣掉。只是打招呼、只是反问，都不算 |
| [Zendesk](https://support.zendesk.com/hc/en-us/articles/5352026794010-About-the-automated-resolutions-platform-prior-to-resolution-tiers)（2026-05-18 之前的计费方案） | 会话结束后（消息渠道是第一条消息之后 72 小时），没有升级给人工的才参与评估，再由大模型读一遍对话，确认问题真的解决了才算 |

这两家都没有把"没转人工"直接当成"解决"。自己内部用的口径可以更严：跨渠道查重复来访，并且抽样做人工复核。

**改进的闭环**：

1. 每天取没解决、转人工、差评的会话，按意图聚类；
2. 按"数量 × 没解决的比例 × 人工处理一次的成本"排序，先做最大的几类；
3. 判断原因，派给对应的人：

| 原因 | 表现 | 谁来改 |
| --- | --- | --- |
| 缺知识 | 检索不到，或者分数很低 | 租户的运营补文档 |
| 缺工具 | 机器人知道该做什么，但没有接口可用 | 租户的开发接入 |
| 流程断点 | 大量会话停在同一步 | 改流程 |
| 理解错误 | 意图判错、槽位填错 | 平台改提示词或者换模型 |

4. 修好之后，把这批会话加入评测集，防止以后再犯（44-36）。

**追问链**

1. **满意度评分不是更直接吗？** 可以看，但不能当主要指标。愿意打分的客户很少，而且集中在特别满意和特别不满意的两头。用它来发现问题，不用它来衡量水平。
2. **复核用大模型来判，可信吗？** 先校准：抽几百个会话由人标注，看模型的判断和人是否一致，一致率达标才能用，之后定期再抽查（44-38、A-36）。判断时要给它看业务系统的结果，比如退款到底有没有成功，只看聊天记录会被客气话误导。
3. **上线新版本后，解决率从 40% 涨到 50%，能说明改好了吗？** 先排除两种假象。一是构成变了：简单的问题变多，总体数字自然会上升，要按意图分别比较。二是窗口还没到期：最近三天的会话还没有等满 72 小时，数字天然偏高。最可靠的是同一时期按会话分流做对比。
4. **平台按解决率收费，和租户起争议怎么办？** 判定规则写进合同；每一次判定的依据都能查到；租户可以申诉；窗口期内客户又回来的，自动扣回。

---

### S24-12 模型变慢、挂掉或者费用失控时，怎么降级？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：很多人的预案只有一句"全部转人工"。看你有没有算过坐席接不接得住。

**30 秒版回答**：

- **分四级降级**，从影响小的到影响大的：
  1. 换同一模型的其他部署，再换事先评测过的备用模型（44-29）；
  2. 关掉可有可无的模型调用：查询改写、摘要、复核；
  3. **不用模型也能服务**：固定流程改成按钮菜单，常见问题用检索直接返回原文；
  4. 排队、留言、约定回电。
- **不能直接全部转人工**：坐席是按平时的转接量准备的，瞬间就会被压垮。
- **变慢比挂掉更难处理**：挂了会报错，变慢只会让请求越积越多。要设首个 token 的超时，排队超过几秒就主动降级。
- **费用分三层限制**：单个会话、单个客户、单个租户。缓存命中率突然下降要立即告警，它意味着费用正在成倍上涨。

**深入剖析**

用 S24-01 的假设算一下"全部转人工"的后果：

- 高峰每秒进来 35 个会话。平时只转 30%，需要 1000 个坐席；假设多准备了两成，有 1200 个在线。
- 1200 个坐席每秒能接 1200 × 5 ÷ 480 = 12.5 个会话。
- 模型中断一个小时，积压 (34.7 - 12.5) × 3600，约 **8 万个会话**。之后就算模型恢复、流量也回到平均水平，还要两个多小时才能消化完。

所以第 3 级非常重要，它让一部分客户不用等人：

```mermaid
flowchart TD
    A["模型调用失败或超时"] --> B{"备用模型可用？"}
    B -->|"可用"| B1["切换，并标记会话"]
    B -->|"不可用"| C{"客户要办的事<br/>有固定流程？"}
    C -->|"有"| C1["按钮菜单加表单<br/>查物流、提交退款申请"]
    C -->|"没有"| D{"常见问题检索<br/>分数够高？"}
    D -->|"够高"| D1["直接返回审核过的原文"]
    D -->|"不够"| E{"预计排队时间<br/>可以接受？"}
    E -->|"可以"| E1["转人工排队"]
    E -->|"太长"| E2["留言，约定联系时间"]
```

几种故障的信号和处理：

| 故障 | 信号 | 处理 |
| --- | --- | --- |
| 模型报错 | 错误率上升 | 熔断，切换备用模型 |
| 模型变慢 | 首个 token 的 P95 上升，在途请求数上涨 | 缩短超时，提前降级，避免请求堆积 |
| 被限流 | 返回 429 | 按 `retry-after` 等待；公平调度保住小租户（S24-09）；暂停离线任务 |
| 费用突增 | 单会话 token 上涨，或者缓存命中率下降 | 前者查死循环和滥用；后者查最近的发布有没有改动提示词的前缀 |
| 质量变差但不报错 | 转人工率、差评率、工具参数错误率异常 | 按意图和配置版本拆开看，先回滚最近的变更 |

**追问链**

1. **备用模型平时不用，出事时怎么保证能用？** 平时就让它承担一小部分真实流量，比如 1%～5%，并且每次发布都用它跑一遍评测。只写在预案里、从没接过流量的备用，真切过去多半会出问题。
2. **有人把客服机器人当成免费的大模型用，怎么办？** 让它写代码、写论文、翻译长文，都是在花企业的钱。三道限制：范围检查，和业务无关的不展开；单个客户每天的 token 上限；没登录的客户用更低的上限。OWASP 把这类风险叫作"无限制消耗"（44-16）。
3. **怎么把费用算到每个租户头上？** 每次模型调用都带上租户、会话、配置版本，用响应里返回的实际用量记账，每天和供应商的账单核对总数。对不上，通常是漏记了重试和失败的调用。
4. **降级期间的会话，之后怎么处理？** 打上降级标记。统计解决率时单独看，不和正常时段混在一起。留言的工单恢复后按时间依次处理，注意渠道的回复时限，超过了就换短信通知。
5. **预案怎么验证？** 定期演练：在低峰期对一部分流量切断主模型，看各级降级是否按预期触发、坐席的排队长度是否在预计范围内。
