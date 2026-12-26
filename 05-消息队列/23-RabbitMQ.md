# 23 · RabbitMQ

> 适用岗位：Java 资深开发 / 架构师
> 版本基线：RabbitMQ 4.x（4.0 于 2024 年 9 月发布；4.2 起新部署默认使用 Khepri；4.3 移除了 Mnesia）；Spring AMQP 4.x（随 Spring Boot 4）
> 事实核对：本机没有 RabbitMQ 环境，4.x 的版本变化查阅了 RabbitMQ 官方文档、发布说明和官方博客，附有链接；原理部分以官方文档为准
> 相关分类：[《20 MQ 通用与选型》](20-MQ通用与选型.md)（可靠性、幂等、选型）、[《21 Kafka》](21-Kafka.md)（Stream 与 Kafka 对比）、[《22 RocketMQ》](22-RocketMQ.md)（延时消息的另一种实现）、[《09 分布式理论》](../03-分布式与微服务/09-分布式理论.md)（Raft）

## 题目索引

| 编号 | 题目 | 难度 | 层级 |
| --- | --- | --- | --- |
| [23-01](#23-01-rabbitmq-的核心概念与消息流转) | RabbitMQ 的核心概念与消息流转 | ★ | 资深 |
| [23-02](#23-02-四种交换机类型及路由规则) | 四种交换机类型及路由规则 | ★★ | 资深 |
| [23-03](#23-03-connection-和-channel-是什么关系) | Connection 和 Channel 是什么关系？ | ★★ | 资深 |
| [23-04](#23-04-经典队列quorum-队列stream-怎么选) | 经典队列、Quorum 队列、Stream 怎么选？ | ★★★ | 资深 / 架构师 |
| [23-05](#23-05-quorum-队列的原理) | Quorum 队列的原理 | ★★★ | 资深 / 架构师 |
| [23-06](#23-06-rabbitmq-stream-和-kafka-有什么异同) | RabbitMQ Stream 和 Kafka 有什么异同？ | ★★ | 架构师 |
| [23-07](#23-07-rabbitmq-返回-confirm-ack为什么队列里仍可能没有消息) | RabbitMQ 返回 Confirm ack，为什么队列里仍可能没有消息？ | ★★★ | 资深 |
| [23-16](#23-16-rabbitmq-事务和发布确认怎么选能一起用吗) | RabbitMQ 事务和发布确认怎么选？能一起用吗？ | ★★ | 资深 |
| [23-08](#23-08-消费确认acknackreject-与重新入队的陷阱) | 消费确认：ack、nack、reject 与重新入队的陷阱 | ★★ | 资深 |
| [23-09](#23-09-prefetch-怎么设置) | prefetch 怎么设置？ | ★★ | 资深 |
| [23-10](#23-10-死信交换机ttl-与延迟消息) | 死信交换机、TTL 与延迟消息 | ★★★ | 资深 |
| [23-11](#23-11-集群架构与网络分区) | 集群架构与网络分区 | ★★★ | 架构师 |
| [23-12](#23-12-内存告警磁盘告警与流控) | 内存告警、磁盘告警与流控 | ★★ | 资深 |
| [23-13](#23-13-rabbitmq-开启单活消费者后为什么还会重投或乱序) | RabbitMQ 开启单活消费者后，为什么还会重投或乱序？ | ★★ | 资深 |
| [23-14](#23-14-spring-amqp-的使用要点) | Spring AMQP 的使用要点 | ★★ | 资深 |
| [23-15](#23-15-rabbitmq-4x-有哪些重要变化) | RabbitMQ 4.x 有哪些重要变化？ | ★★ | 架构师 |

## 知识地图

```mermaid
flowchart LR
    ROOT["RabbitMQ"] --> MODEL["模型<br/>Exchange · Binding · Queue · Channel"]
    ROOT --> QT["队列类型<br/>经典队列 · Quorum 队列 · Stream"]
    ROOT --> REL["可靠性<br/>Confirm · 持久化 · 手动确认 · prefetch"]
    ROOT --> DLX["死信与延迟<br/>DLX · TTL · 投递次数上限"]
    ROOT --> OPS["集群与运维<br/>Khepri · 告警与流控 · 4.x 变化"]
    ROOT --> SPRING["Spring AMQP"]
```

---

## 一、模型

### 23-01 RabbitMQ 的核心概念与消息流转

> ★ ｜ 资深 ｜ 高频

**考察意图**：是否理解 AMQP 0-9-1 模型中"生产者不直接发给队列"这一点。

**30 秒版回答**

| 概念 | 含义 |
| --- | --- |
| Exchange（交换机） | 接收生产者的消息，按规则路由到队列。**生产者只把消息发给交换机，不直接发给队列** |
| Queue（队列） | 存储消息，等待消费者取走 |
| Binding（绑定） | 交换机和队列之间的路由规则，带一个绑定键（binding key） |
| Routing Key（路由键） | 生产者发送消息时指定，交换机用它和绑定键匹配 |
| Virtual Host | 逻辑隔离单元，类似命名空间，不同 vhost 的交换机、队列、权限互相隔离 |
| Connection / Channel | 一个 TCP 连接上可以开多个 Channel（信道），大部分操作都在 Channel 上进行 |

**深入剖析**

```mermaid
flowchart LR
    P["生产者"] -->|"消息 + 路由键<br/>order.paid"| X["交换机<br/>topic 类型"]
    X -->|"绑定键 order.*"| Q1["队列：积分服务"]
    X -->|"绑定键 order.paid"| Q2["队列：通知服务"]
    X -.->|"绑定键 user.*<br/>不匹配"| Q3["队列：用户服务"]
    Q1 --> C1["消费者"]
    Q2 --> C2["消费者"]
```

这种"交换机 + 绑定"的设计，让生产者完全不需要知道有哪些消费者：新增一个下游，只需要新建队列并绑定到交换机，生产者代码不用改。

---

### 23-02 四种交换机类型及路由规则

> ★★ ｜ 资深 ｜ 高频

**考察意图**：能否根据业务选择交换机类型。

**30 秒版回答**

| 类型 | 路由规则 | 典型用途 |
| --- | --- | --- |
| direct | 路由键和绑定键**完全相等** | 按类型精确分发，例如按日志级别 |
| fanout | **忽略路由键**，发给所有绑定的队列 | 广播，例如配置变更通知 |
| topic | 路由键和绑定键**按模式匹配**：用 `.` 分隔单词，`*` 匹配一个单词，`#` 匹配零个或多个单词 | 按多个维度订阅，例如 `order.*.cn` |
| headers | 按消息头的键值匹配，不看路由键 | 很少使用，性能比前三种差 |

- **默认交换机**：名字是空字符串的 direct 交换机，每个队列都自动以**队列名**作为绑定键绑定到它上面。所以"直接发给某个队列"本质上是发给默认交换机，路由键填队列名。
- 消息**没有匹配到任何队列**时，默认会被丢弃。要发现这种情况，可以设置 `mandatory` 标志（消息会被退回给生产者），或者给交换机配置**备用交换机**（alternate exchange）。

**追问链**

1. **topic 交换机中 `order.#` 和 `order.*` 的区别？** `order.*` 只匹配 `order.paid` 这种两段的路由键；`order.#` 能匹配 `order`、`order.paid`、`order.paid.cn`。
2. **一条消息能进入多个队列吗？** 能。所有匹配的绑定对应的队列都会收到一份副本，这就是 RabbitMQ 实现"发布 / 订阅"的方式。

---

### 23-03 Connection 和 Channel 是什么关系？

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否了解客户端资源的正确使用方式。

**30 秒版回答**

- **Connection** 是一个 TCP 连接，建立成本高（TCP 握手、TLS、认证），并且占用 Broker 的资源。
- **Channel** 是建立在 Connection 之上的**虚拟连接**，多个 Channel 复用同一个 TCP 连接，每个 Channel 有独立的编号。发布、消费、声明队列等操作都在 Channel 上进行。
- 使用原则：
  - 一个应用通常只需要少量 Connection，在其上为不同的线程创建 Channel；
  - **Channel 不要在多个线程之间共享来并发发布消息**，Java 客户端的官方文档明确不建议这样做，会导致帧交错和 Confirm 错乱；
  - Channel 也不要频繁创建和关闭，Spring 的 `CachingConnectionFactory` 默认会缓存 Channel。

**追问链**

1. **发布和消费用同一个 Connection 有什么问题？** RabbitMQ 的流控（见 23-12）是按 Connection 阻塞的。如果发布速度过快触发流控，同一个 Connection 上的消费也会受影响，消费变慢又会让积压更严重。官方建议**发布和消费使用不同的 Connection**。

---

## 二、队列类型

### 23-04 经典队列、Quorum 队列、Stream 怎么选？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：是否知道 4.x 中镜像队列已经被移除，以及三种队列的定位。

**30 秒版回答**

| 类型 | 复制 | 消费方式 | 适合场景 |
| --- | --- | --- | --- |
| 经典队列（Classic） | **4.0 起不再支持复制**（镜像队列已移除） | 消费后删除 | 临时队列、可以丢失的数据、对延迟要求极高的场景 |
| **Quorum 队列** | 基于 Raft 的多副本 | 消费后删除 | **需要高可用和数据安全的业务消息，4.x 的首选** |
| Stream | 多副本 | **消费后不删除**，按位点读取，可以重复读取 | 大量消费者读同一份数据（扇出很大）、需要回放历史消息、超大积压 |

- 4.0 是一个分水岭：经典队列的**镜像功能被彻底移除**，升级后与镜像相关的策略配置不再生效，需要复制的队列应该迁移到 Quorum 队列或 Stream（来源：[RabbitMQ 4.0 新特性](https://blog.rabbitmq.com/docs/4.0/whats-new)）。

**追问链**

1. **Quorum 队列有什么不支持的？** 不支持非持久化（durable=false）、排他队列（exclusive）、全局 QoS 等。临时性质的队列仍然用经典队列。
2. **为什么不推荐用经典队列 + 镜像了？** 镜像队列的同步机制有多年积累的问题：节点重新加入时要全量同步，同步期间队列阻塞；网络分区后容易丢数据。Quorum 队列基于 Raft，语义清晰，这也是它被移除的原因。

**架构师加分点**

- 从 3.x 升级到 4.x 前，必须先把所有依赖镜像的队列迁移完。迁移的常见做法是新建 Quorum 队列，修改绑定，让新消息进入新队列，等旧队列消费完再删除；队列类型不能原地修改。

---

### 23-05 Quorum 队列的原理

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：是否理解 Quorum 队列的复制、确认和毒消息处理机制。

**30 秒版回答**

- 每个 Quorum 队列是一个**独立的 Raft 组**：一个 Leader 和若干 Follower，分布在不同节点上，副本数一般取奇数（3 或 5）。
- 写入：生产者的消息发给 Leader，Leader 复制给 Follower，**多数派**写入磁盘后，才向生产者返回 Confirm。
- Leader 所在节点宕机，剩余的多数派会选出新的 Leader，队列继续可用；少于多数派存活时，队列不可用（不会出现数据分叉）。
- **毒消息保护**：[4.0 起](https://www.rabbitmq.com/blog/2024/08/28/quorum-queues-in-4.0) Quorum 队列的 `delivery-limit` 默认为 20。超过上限后消息被丢弃或转入已配置的死信流程。4.3 起限制的是失败次数，显式 `basic.nack` 重新入队不计入，见 23-08。
- 4.0 起 Quorum 队列也支持消息优先级，但机制和经典队列不同（官方说明见同一篇文章）。

**深入剖析**

```mermaid
sequenceDiagram
    participant P as 生产者
    participant L as Leader 副本
    participant F1 as Follower 1
    participant F2 as Follower 2
    P->>L: 发布消息
    par 并行复制
        L->>F1: 追加日志
        L->>F2: 追加日志
    end
    F1-->>L: 已写入磁盘
    Note over L: Leader 自己 + F1 = 3 个中的 2 个，达到多数派
    L-->>P: Confirm
    F2-->>L: 已写入磁盘（稍晚到达）
```

Raft 的选主和日志复制原理见[《09 分布式理论》](../03-分布式与微服务/09-分布式理论.md)。

**追问链**

1. **为什么默认的投递次数上限从"无限"改成了 20？** 如果一条消息每次处理都失败、被重新入队，它会被无限次地投递，占用消费者资源，还可能阻塞后面的消息。对计入失败次数的重投，超过上限后可以移走这类消息。
2. **Quorum 队列的性能比经典队列差吗？** 每条消息都要复制到多数派并写磁盘，单队列的吞吐和延迟不如不复制的经典队列，但换来了数据安全。对可靠性有要求的业务，这个代价是值得的。

**生产实践 / 踩坑**

- 从 3.x 升级到 4.x 后，一些原来"一直重新入队、一直重试"的消息，超过限制后没有进入预期的死信队列。上限决定何时停止重投，无法保证死信路由可用。升级前检查源队列的死信路由、目标队列和 `delivery-limit`。4.3 起还要检查失败是否计数，见 23-08。

---

### 23-06 RabbitMQ Stream 和 Kafka 有什么异同？

> ★★ ｜ 架构师 ｜ 中频

**考察意图**：能否说清 Stream 的定位，避免"RabbitMQ 有了 Stream 就能替代 Kafka"这种结论。

**30 秒版回答**

- **相同点**：都是**只追加的日志**，消费不删除，消费者按位点读取，可以从任意位置回放；都支持多副本。
- RabbitMQ Stream 的特点：
  - 可以通过 AMQP 协议当作一个普通队列使用，也可以用专门的 Stream 协议获得更高的吞吐；
  - 单个 Stream 相当于 Kafka 的**一个分区**；需要水平扩展时用**超级流**（Super Stream），把多个 Stream 组成一个逻辑整体，类似 Kafka 的多分区 Topic；
  - 消费位点可以保存在服务端。
- 选择：
  - 已经在用 RabbitMQ，需要"消息被多个消费者重复读取"或"回放"的场景，用 Stream 可以避免再引入一套 Kafka；
  - 以日志采集、流处理、大数据生态为核心的场景，Kafka 的生态（Connect、Streams、各种计算引擎的连接器）仍然有明显优势。

---
## 三、可靠性

<a id="23-07-如何保证消息不丢"></a>
### 23-07 RabbitMQ 返回 Confirm ack，为什么队列里仍可能没有消息？

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否按消息流转的每个环节说出对应的保护措施。

**30 秒版回答**

生产者确认和路由结果要分开看。先区分没有路由到队列、消费后已确认和处理失败三种情况。

| 环节 | 可能丢失的原因 | 保护措施 |
| --- | --- | --- |
| 生产者 → 交换机 | 网络中断、Broker 异常 | **Publisher Confirm** 确认 Broker 已处理发布，是否路由成功还要结合下一行判断。未收到确认时按原事件号核查、重试 |
| 交换机 → 队列 | 没有匹配的队列，消息被丢弃 | 设置 `mandatory`，路由失败的消息会退回给生产者；或者配置备用交换机 |
| 队列存储 | Broker 重启、节点宕机 | 交换机、队列声明为持久化，消息设置为持久化；使用 **Quorum 队列**多副本 |
| 队列 → 消费者 | 消费者收到消息后崩溃 | **手动确认**（或框架的自动确认模式）：处理成功后再确认。连接或通道关闭时，尚未确认的投递会重新入队，仍受队列策略限制 |

**深入剖析**

```mermaid
sequenceDiagram
    participant P as 生产者
    participant X as 交换机
    participant Q as Quorum 队列
    participant C as 消费者
    P->>X: 发布消息<br/>mandatory=true
    alt 主、备用路由均未命中
        X-->>P: Return 退回消息
        X-->>P: Confirm ack<br/>仅确认发布已处理
    else 路由成功
        X->>Q: 写入并复制到多数派
        par 发布确认
            Q-->>P: Confirm ack
        and 消费确认
            Q->>C: 投递
            C->>C: 处理业务
            C->>Q: ack 确认
        end
    end
```

- 图中交换机和队列代表 Broker 内部处理。生产者确认与消费确认相互独立，不能根据收到 Confirm 的时刻推断业务有没有执行。

**追问链**

1. **Confirm 用同步等待还是异步回调？** 每发一条就同步等待，吞吐很低；生产环境用异步回调，按消息的序号或关联 ID 找到对应的消息，没收到 ack（收到 nack 或超时）的消息重发。重发会产生重复，所以消费端要幂等。
2. **都做到了还会丢吗？** 若业务已提交，待发事件却只留在生产者内存中，进程退出就可能漏发。若已发出但还未收到 Confirm，Broker 也可能已经接收。把待发事件和业务一起落库，未确认时按原事件号重投，消费端防重，见[《20 MQ 通用与选型》](20-MQ通用与选型.md)。

**追问　发送端先收到退回消息，随后又收到发布确认，是矛盾的吗？**

没有可匹配的队列，且没有其他路由接住这条消息时，设置了 `mandatory` 的发布可能先收到 `basic.return`，再收到肯定的发布确认。前者说明未路由到队列，后者说明交换机已处理这次发布。按[官方确认语义](https://www.rabbitmq.com/docs/confirms)分别记录路由结果和确认结果，用稳定消息号关联退回信息、用通道内发布序号关联确认，不能让稍后的确认把未路由覆盖成已送达。先修复绑定或路由键，再按原消息号重发。

---

### 23-16 RabbitMQ 事务和发布确认怎么选？能一起用吗？

> ★★ ｜ 资深

**考察意图**　区分通道上发布的结果、业务数据库的提交和消费者执行的结果。

**30 秒版回答**

AMQP 0-9-1 的同一个 Channel 上，事务模式和发布确认模式互斥。只想知道消息是否由 Broker 接管，通常选择异步发布确认。需要把订单落库和后续发消息关联起来，还要设计本地事务消息表。

**深入剖析**

| 步骤 | 事务模式 | 发布确认模式 |
| --- | --- | --- |
| 开启 | `tx.select` | `confirm.select` |
| 发布后 | `tx.commit` 等待提交响应，未提交的操作可 `tx.rollback` | 记录通道内发布序号到业务消息 ID 的映射，处理单条或批量 ack、nack |
| 等待时连接断开 | 提交结果可能未知 | 未确认的消息也可能已经落到队列 |
| 消费结果 | 无法据此证明下游执行成功 | 同样需要下游另行确认 |

事务回滚不会撤销已经提交的 MySQL 更新。也不能把跨多个队列的发布当成一个具有数据库原子性的操作。若交换机找不到匹配队列，仍可能给出发布确认，要结合 `mandatory` 和退回回调发现路由失败。

参考 [RabbitMQ 事务语义](https://www.rabbitmq.com/docs/semantics) 和 [发布确认](https://www.rabbitmq.com/docs/confirms)。

**追问链**

1. **结果未知就发一个新消息号吗？** 保留原业务事件 ID 再试，消费端依此做幂等。重连后 Channel 序号会重新计算。
2. **提交事务和手动 ack 有什么区别？** 前者作用于此通道的事务操作，后者表明消费者处理了某次投递，两者解决的问题不同。

---

### 23-08 消费确认：ack、nack、reject 与重新入队的陷阱

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解几种确认方式的区别，以及 requeue 可能造成的问题。

**30 秒版回答**

| 操作 | 含义 |
| --- | --- |
| `basicAck` | 处理成功，Broker 删除消息。`multiple=true` 时确认这个序号及之前的所有消息 |
| `basicNack` | 处理失败，可以批量；`requeue=true` 重新入队，`false` 丢弃或进入死信 |
| `basicReject` | 只能处理单条。重新入队时，和 nack 对失败计数的影响可能不同 |

- **重新入队的陷阱**：一条每次都会失败的消息（例如数据格式错误），`requeue=true` 可能让它很快重新投递、再次失败，形成**死循环**，消费者 CPU 打满，日志刷屏。[Quorum 队列从 4.3 起](https://www.rabbitmq.com/docs/quorum-queues#poison-message-handling)改按失败次数限制。显式 `basic.nack` 并重新入队不再增加 `x-delivery-count`，可能一直重投。`basic.reject` 并重新入队仍计入失败。不能把 `delivery-limit` 当成所有重试路径的上限。
- 正确做法：区分失败类型。可能恢复的错误（下游超时）有限次重试；不可能恢复的错误（数据错误）拒绝且不重新入队。要保留失败消息，先配好并验证死信路由。
- [确认超时](https://www.rabbitmq.com/docs/consumers#acknowledgement-timeout)默认 30 分钟。4.3 起只支持 Quorum 队列，超时未确认的消息会退回队列。长任务要考虑首次处理尚未结束，消息已被重新投递的情况。

**追问链**

1. **忘记 ack 会怎样？** 未确认的投递会一直占用 prefetch 额度，直到被确认、通道关闭或适用的超时机制生效。额度用尽就暂停投递，连接异常也可能触发重投。
2. **自动确认模式（autoAck=true）有什么问题？** 这是 AMQP 协议层面的自动确认：消息**发出去**就算确认，消费者处理失败或崩溃，消息就丢了。不要和 Spring 的 `AcknowledgeMode.AUTO` 混淆，后者是"方法正常返回后由框架确认"，见 23-14。

---

### 23-09 prefetch 怎么设置？

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否理解 prefetch 对吞吐、延迟和负载均衡的影响。

**30 秒版回答**

- prefetch（`basicQos`）限制一个消费者**最多持有多少条未确认的消息**。达到上限后，Broker 暂停给这个消费者投递，直到它确认了一部分。
- 在同一通道上先调用 `basicQos(0, 10, false)`，再注册两个手动确认的消费者，[每个消费者](https://www.rabbitmq.com/docs/consumer-prefetch)各可持有 10 条，合计最多 20 条。单条确认用 `basicAck(tag, false)`。两个消费者共用通道，批量确认可能把另一消费者尚未处理完的较早投递也确认掉。
- 显式设置 0 表示客户端不设上限。未设置时还要看框架和 Broker 默认值。[Quorum 队列](https://www.rabbitmq.com/docs/confirms)有 2000 条的 prefetch 上限。设置过大仍会占用内存，影响消费者间的分配。
- 设置原则：
  - 处理快、追求吞吐：设大一些，减少等待；
  - 处理慢或耗时差异大：设小一些（例如 1～10），让空闲的消费者能拿到消息，负载更均衡；
  - Spring AMQP 的默认值是 250。

**架构师加分点**

- prefetch 本质上是消费端的**背压**（反压）机制：用"未确认消息的数量"控制 Broker 的推送速度，和 RocketMQ、Kafka 的"消费者主动拉取"殊途同归。

---

### 23-10 死信交换机、TTL 与延迟消息

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：是否清楚消息变成死信的条件，以及 RabbitMQ 实现延迟消息的方法和限制。

**30 秒版回答**

- 给队列配置**死信交换机**（`x-dead-letter-exchange`）后，以下情况的消息会被转发到死信交换机：
  1. 被消费者拒绝，且不重新入队（`nack` / `reject`，`requeue=false`）；
  2. 消息过期（TTL）；
  3. 队列长度超过上限，被挤出的消息；
  4. Quorum 队列中超过投递次数上限的消息。
- 死信消息的头部 `x-death` 中记录了变成死信的原因、来源队列和次数，便于排查。
- **RabbitMQ 没有内建的任意时间延迟消息**，常见实现：
  - **TTL + 死信交换机**：消息先进入一个没有消费者的"延迟队列"，过期后成为死信，转发到真正的业务队列；
  - **延迟消息插件**（rabbitmq-delayed-message-exchange）：官方仓库**已经归档、不再维护**，新项目不建议依赖它。

**深入剖析**

TTL + 死信实现延迟的流程：

```mermaid
flowchart LR
    P["生产者"] --> D["延迟队列<br/>队列级 TTL = 30 分钟<br/>没有消费者"]
    D -->|"过期后变成死信"| X["死信交换机"]
    X --> Q["业务队列"]
    Q --> C["消费者<br/>检查订单是否已支付"]
```

**按消息设置 TTL 的陷阱**：如果同一个队列中的消息 TTL 各不相同，[Quorum 队列](https://www.rabbitmq.com/docs/ttl)在过期消息到达**队头**时才把它转成死信。队头是一条 30 分钟的消息，它后面一条 10 秒的消息即使早就过期，也要等前面那条处理掉才会被转发。

解决办法是**每种延迟时间一个队列，使用队列级 TTL**（同一个队列中的消息 TTL 相同，先进入的一定先过期），这和 RocketMQ 4.x 中"每个延时级别一个队列"的思路一样，见[《22 RocketMQ》](22-RocketMQ.md)22-08。

**追问链**

1. **需要任意时间的延迟怎么办？** RabbitMQ 本身不擅长。可以使用支持任意时间定时消息的 MQ（例如 RocketMQ 5.x），或者用 Redis 的有序集合、数据库加定时扫描实现，见[《34 定时任务》](../07-工程实践与稳定性/34-定时任务.md)。
2. **死信交换机会不会也丢消息？** 默认转发至多一次，目标队列不可用时可能丢失。[Quorum 源队列](https://www.rabbitmq.com/docs/quorum-queues#dead-lettering)启用至少一次转发时，需同时配置 `dead-letter-exchange`、`dead-letter-strategy=at-least-once` 和 `overflow=reject-publish`，并确保所需的 `stream_queue` 功能标志已启用。目标队列仍需防重。

---

## 四、集群与运维

### 23-11 集群架构与网络分区

> ★★★ ｜ 架构师 ｜ 中频

**考察意图**：是否理解 RabbitMQ 集群中"元数据"和"消息数据"的不同处理方式。

**30 秒版回答**

- **元数据**（交换机、队列定义、绑定、用户、权限、策略）在**所有节点上都有**：
  - 4.2 之前默认用 Erlang 自带的数据库 **Mnesia** 存储；
  - 4.2 起新部署默认使用基于 Raft 的 **Khepri**，已有集群升级后要由管理员显式开启（来源：[RabbitMQ 文档：Metadata store](https://www.rabbitmq.com/docs/4.2/metadata-store)）；
  - 4.3 彻底移除了 Mnesia，Khepri 是唯一的元数据存储，并且只支持从 4.2.x 升级到 4.3。
- **消息数据**：
  - 经典队列只存在于**一个节点**上，其他节点只知道它的元数据，客户端连到其他节点时，消息会在集群内部转发；
  - Quorum 队列和 Stream 在多个节点上有副本。
- **网络分区**：
  - Mnesia 时代需要配置分区处理策略（`pause_minority`、`autoheal` 等），处理不好会出现两边各自写入、恢复后数据冲突；
  - Khepri 元数据和每条 Quorum 队列分别需要[各自成员的多数派](https://www.rabbitmq.com/docs/partitions)。比如 5 节点集群中某队列的[三个副本](https://www.rabbitmq.com/docs/quorum-queues)在 A、B、C，分区后只有 C、D、E 互通，它们可以形成元数据多数派，但其中只有一个该队列的副本，无法提交该队列的写入。

**追问链**

1. **客户端连接集群中的哪个节点？** 前面放一个负载均衡（或者客户端配置多个地址），任意节点都可以接入。但为了减少集群内部转发，可以让消费者尽量连到队列 Leader 所在的节点。
2. **集群节点数取多少？** 和 Raft 一样取奇数，常见 3 个或 5 个。

**架构师加分点**

- RabbitMQ 的集群设计假设节点之间是**低延迟的局域网**，不适合跨地域部署成一个集群。跨机房的数据同步使用 Federation 或 Shovel 插件，在两个独立集群之间转发消息。

---

### 23-12 内存告警、磁盘告警与流控

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否了解 RabbitMQ 的自我保护机制和它对生产者的影响。

**30 秒版回答**

- **内存告警**：节点使用的内存超过 `vm_memory_high_watermark`（相对值，**4.0 起默认 0.6**，即可用内存的 60%，3.x 中默认 0.4，来源：[RabbitMQ 4.0 内存文档](https://www.rabbitmq.com/docs/4.0/memory)）时触发。
- **磁盘告警**：剩余磁盘空间低于 `disk_free_limit`（默认 50 MB，官方建议生产环境调高）时触发。
- 告警触发后，**整个集群中所有发布消息的连接都会被阻塞**，直到告警解除；消费不受影响，可以继续消费来释放资源。
- **流控**（credit flow）：即使没有触发告警，当某个环节（例如队列）处理不过来时，RabbitMQ 也会逐级减慢上游的读取速度，最终表现为发布者所在的 Connection 状态变成 `flow`，发送变慢。

**追问链**

1. **生产者发现发送卡住了，怎么排查？** 看管理界面中 Connection 的状态：`blocked` / `blocking` 说明触发了资源告警，看节点的内存和磁盘；`flow` 说明触发了流控，看下游哪个队列处理不过来。
2. **为什么容器环境中特别容易触发内存告警？** 如果 RabbitMQ 识别到的"可用内存"是宿主机的内存而不是容器的限制，水位线会算得过高，容器先被 OOM Kill。要确认 RabbitMQ 正确识别了容器的内存限制，或者用绝对值配置水位线，原理类似[《04 JVM》](../01-Java核心/04-JVM.md)中容器内存的问题。

---

<a id="23-13-如何保证消息的顺序"></a>

### 23-13 RabbitMQ 开启单活消费者后，为什么还会重投或乱序？

> ★★ ｜ 资深 ｜ 中频

**考察意图**　能否区分入队顺序、投递顺序和业务提交顺序。

**30 秒版回答**

[单活消费者](https://www.rabbitmq.com/docs/consumers#single-active-consumer)让一个队列同一时刻只向一个活动消费者派发消息。旧消费者断连时，未确认的消息可能交给接任者。两个发布通道可能把消息发反，消费端的线程池也可能让后到的消息先完成。

**深入剖析**

以 AMQP 0-9-1 为例，声明经典队列或 Quorum 队列时设置 `x-single-active-consumer=true`，注册两个消费者 A、B。假设 A 先成为活动消费者，下表分别演示三种故障。

| 时序 | 单活能控制什么 | 如何处理 |
| --- | --- | --- |
| 创建、支付分别走两个发布通道，支付先入队 | A 仍可能先拿到支付 | 同一订单按业务版本依次发布，固定路由 |
| A 先收到创建，再收到支付，交给两个线程并行执行 | 两条都派给 A，支付仍可能先提交 | 同一订单串行处理，事务提交后才确认 |
| A 已提交支付，尚未确认就断连，B 接任 | B 可能再次收到支付，A 的旧任务也可能还在运行 | 以事件号防重，写入时检查前置状态和版本 |

需要扩展时按业务 ID 分到多个队列，每个队列启用单活。跨队列分区和扩容的取舍见 <a href="20-MQ通用与选型.md#20-05-如何保证消息的顺序">20-05</a>。

**追问链**

1. **活动消费者提交后、确认前掉线，新消费者会怎样？** 前一条消息可能重投。以事件 ID 去重，将去重记录和业务更新放进同一事务。已经成功的事件再次到达时，确认即可，不能重复执行扣款。
2. **支付先到了，能一直重新入队等创建事件吗？** 反复重投可能使创建事件一直得不到处理。若要求逐个执行增量事件，用订单号和版本号识别缺口，将越序事件可靠保存后再确认，补齐缺失版本再顺序推进。若等待超时，按订单号回查并告警。

---

### 23-14 Spring AMQP 的使用要点

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否知道 Spring AMQP 的默认行为，特别是异常处理。

**30 秒版回答**

- **确认模式**：监听容器默认使用 `AcknowledgeMode.AUTO`：监听方法正常返回，框架发送 ack；抛出异常，框架发送 nack。
- **异常后默认重新入队**：默认情况下（`defaultRequeueRejected=true`），抛出普通异常的消息会被重新入队，容易形成 23-08 所说的死循环。避免的方法：
  - 抛出 `AmqpRejectAndDontRequeueException`，消息被拒绝且不重新入队。未配置死信交换机时会丢弃；
  - 消息转换失败这类"致命错误"，框架默认的错误处理器会直接拒绝且不重新入队；
  - 开启重试（`spring.rabbitmq.listener.simple.retry.enabled=true`）：在消费者本地有限次重试，用完后默认拒绝且不重新入队；
  - 核对 Quorum 队列的投递上限能否覆盖所用的拒绝方式，见 23-08。
- **发送端**：开启 Publisher Confirm（`spring.rabbitmq.publisher-confirm-type=correlated`）和 Return（`spring.rabbitmq.publisher-returns=true`，并设置 `RabbitTemplate` 的 `mandatory=true`），在回调中处理失败。
- **prefetch**：默认 250，按 23-09 的原则调整。

**深入剖析**

以 Spring AMQP 3.2.7 为例。源队列绑定在业务交换机上，死信保留原路由键，另建[死信交换机及其绑定](https://www.rabbitmq.com/docs/dlx)。假设启用自动声明且消息转换器已经配置。为避免无限重新入队，示例为 Simple 容器设置 `spring.rabbitmq.listener.simple.default-requeue-rejected=false`，未在本地恢复的异常交给死信流程。示例使用默认的至多一次死信转发，目的队列不可用时仍可能丢失，见 23-10。

```java
@Configuration
public class OrderPaidQueueConfig {

    public static final String ORDER_EXCHANGE = "order.exchange";
    public static final String ORDER_PAID_QUEUE = "order.paid.points";
    public static final String ORDER_PAID_ROUTING_KEY = "order.paid";
    public static final String ORDER_DLX = "order.dlx";
    public static final String ORDER_DLQ = "order.paid.points.dlq";
    /** 对计入失败次数的重投设置上限 */
    private static final int DELIVERY_LIMIT = 5;

    @Bean
    public Queue orderPaidQueue() {
        return QueueBuilder.durable(ORDER_PAID_QUEUE)
                .quorum()
                .deliveryLimit(DELIVERY_LIMIT)
                .deadLetterExchange(ORDER_DLX)
                .build();
    }

    @Bean
    public Declarables orderPaidDeadLetters() {
        DirectExchange exchange = new DirectExchange(ORDER_DLX);
        Queue queue = QueueBuilder.durable(ORDER_DLQ).quorum().build();
        Binding binding = BindingBuilder.bind(queue).to(exchange).with(ORDER_PAID_ROUTING_KEY);
        return new Declarables(exchange, queue, binding);
    }

    @Bean
    public TopicExchange orderExchange() {
        return new TopicExchange(ORDER_EXCHANGE);
    }

    @Bean
    public Binding orderPaidBinding(Queue orderPaidQueue, TopicExchange orderExchange) {
        return BindingBuilder.bind(orderPaidQueue).to(orderExchange).with(ORDER_PAID_ROUTING_KEY);
    }
}
```

```java
@Slf4j
@Component
@RequiredArgsConstructor
public class OrderPaidListener {

    private final PointsService pointsService;

    @RabbitListener(queues = OrderPaidQueueConfig.ORDER_PAID_QUEUE)
    public void onMessage(OrderPaidEvent event) {
        if (!event.isValid()) {
            // 数据本身有问题，重试也不会成功：拒绝且不重新入队，直接进入死信
            throw new AmqpRejectAndDontRequeueException("invalid order paid event, orderNo=" + event.orderNo());
        }
        // 下游超时向外抛出，由容器按上述配置拒绝入死信，核实结果后再重放
        // 本例每单只发一次积分，流水和积分同事务提交，冲突时核对原发放结果
        pointsService.grantOnce(event.orderNo(), event.points());
        log.info("Points event processed, orderNo={}", event.orderNo());
    }
}
```

**追问链**

1. **Spring AMQP 4.0 有什么变化？** 随 Spring Boot 4 发布，新增了基于 RabbitMQ AMQP 1.0 客户端的 `spring-rabbitmq-client` 模块，JSON 转换支持 Jackson 3，重试改为使用 Spring Framework 7 内置的重试能力。原来基于 AMQP 0-9-1 的 `spring-rabbit` 模块继续可用（来源：[Spring AMQP 4.0.0 发布公告](https://spring.io/blog/2025/11/19/spring-amqp-4-0-0-available/)）。
2. **本地重试和重新入队有什么区别？** 本地重试在同一个消费者线程中进行，期间这条消息一直占着 prefetch 额度，也阻塞这个线程；重新入队把消息还给 Broker，可能被其他消费者处理。重试间隔较长时，更好的办法是把消息发到一个带 TTL 的重试队列中。

---

### 23-15 RabbitMQ 4.x 有哪些重要变化？

> ★★ ｜ 架构师 ｜ 中频

**考察意图**：是否了解版本演进，能否评估升级影响。

**30 秒版回答**

| 版本 | 重要变化 |
| --- | --- |
| 4.0（2024 年 9 月） | **移除经典队列镜像**；AMQP 1.0 成为原生的核心协议，不再需要插件；Quorum 队列默认投递次数上限 20、支持优先级；Khepri 正式支持（需要手动开启）；内存水位线默认值从 0.4 改为 0.6 |
| 4.2 | **新部署默认使用 Khepri**，已有集群升级后仍用 Mnesia，直到管理员开启 |
| 4.3 | **移除 Mnesia**，Khepri 成为唯一的元数据存储；只支持从 4.2.x 升级；4.2 及以前引入的特性开关全部变为必需 |

来源：[RabbitMQ 4.0 新特性](https://blog.rabbitmq.com/docs/4.0/whats-new)、[RabbitMQ 4.0.1 发布说明](https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.0.1)、[Khepri 成为默认元数据存储的路线图](https://www.rabbitmq.com/blog/2025/09/01/6-khepri-default)、[RabbitMQ 4.3.0 发布说明](https://newreleases.io/project/github/rabbitmq/rabbitmq-server/release/v4.3.0)。

**深入剖析**

从 3.x 升级到 4.3 的路径：

```mermaid
flowchart TD
    A["3.13.x"] --> B["迁移所有镜像队列<br/>到 Quorum 队列或 Stream"]
    B --> C["升级到 4.x<br/>检查 Quorum 队列的投递次数上限"]
    C --> D["升级到最新的 4.2.x"]
    D --> E["开启 Khepri<br/>迁移后不能回退到 Mnesia"]
    E --> F["开启全部必需的特性开关"]
    F --> G["升级到 4.3"]
```

**架构师加分点**

- 4.x 的主线是"**用 Raft 统一一致性**"：队列复制用 Quorum 队列（Raft），元数据用 Khepri（Raft），把过去镜像队列和 Mnesia 在网络分区下的各种问题从根上去掉。代价是对节点数（奇数）、磁盘性能和多数派存活有了明确要求。
- 依赖 Mnesia 的社区插件在 4.3 上会受影响，延迟消息插件的仓库也已经归档。升级前要盘点所有插件。
