# 21 · Kafka

> 适用岗位：Java 资深开发 / 架构师
> 版本基线：Apache Kafka 4.x（4.0 于 2025 年 3 月发布，只支持 KRaft 模式；最新的 4.4 于 2026 年 10 月发布）；3.x 的差异单独标注
> 事实核对：4.x 的版本变化查阅了 Apache Kafka 官方发布公告和 KIP 文档。生产者实验使用 4.1.0 Java 客户端和模拟元数据，未连接实际 Broker
> 相关分类：[《14 ZooKeeper》](../03-分布式与微服务/14-ZooKeeper.md)（KRaft 取代 ZooKeeper）、[《20 MQ 通用与选型》](20-MQ通用与选型.md)（可靠性、顺序、积压、Exactly-Once）、[《22 RocketMQ》](22-RocketMQ.md)

## 题目索引

| 编号 | 题目 | 难度 | 层级 |
| --- | --- | --- | --- |
| [21-01](#21-01-kafka-的整体架构与核心概念) | Kafka 的整体架构与核心概念 | ★★ | 资深 |
| [21-02](#21-02-kafka-的消息是如何存储和查找的) | Kafka 的消息是如何存储和查找的？ | ★★★ | 资深 |
| [21-03](#21-03-副本机制isrhwleo-是什么) | 副本机制：ISR、HW、LEO 是什么？ | ★★★ | 资深 |
| [21-04](#21-04-acks-和-mininsyncreplicas-怎么配才不丢消息) | acks 和 min.insync.replicas 怎么配才不丢消息？ | ★★★ | 资深 |
| [21-05](#21-05-只靠-hw-会出什么问题leader-epoch-解决了什么) | 只靠 HW 会出什么问题？Leader Epoch 解决了什么？ | ★★★ | 资深 / 架构师 |
| [21-06](#21-06-生产者是怎么发送消息的) | 生产者是怎么发送消息的？ | ★★★ | 资深 |
| [21-07](#21-07-消费者组如何分配分区) | 消费者组如何分配分区？ | ★★ | 资深 |
| [21-08](#21-08-再平衡有什么问题新的再平衡协议做了什么改进) | 再平衡有什么问题？新的再平衡协议做了什么改进？ | ★★★ | 资深 / 架构师 |
| [21-09](#21-09-位点如何提交什么情况下会重复或丢失) | 位点如何提交？什么情况下会重复或丢失？ | ★★ | 资深 |
| [21-10](#21-10-kafka-的幂等与事务是怎么实现的) | Kafka 的幂等与事务是怎么实现的？ | ★★★ | 资深 |
| [21-11](#21-11-kraft-模式是怎么工作的) | KRaft 模式是怎么工作的？ | ★★★ | 架构师 |
| [21-12](#21-12-日志保留策略与日志压缩) | 日志保留策略与日志压缩 | ★★ | 资深 |
| [21-13](#21-13-分区数如何确定分区越多越好吗) | 分区数如何确定？分区越多越好吗？ | ★★★ | 架构师 |
| [21-14](#21-14-kafka-常见的线上问题有哪些) | Kafka 常见的线上问题有哪些？ | ★★★ | 资深 |
| [21-15](#21-15-共享组queues-for-kafka是什么) | 共享组（Queues for Kafka）是什么？ | ★★ | 资深 / 架构师 |
| [21-16](#21-16-spring-kafka-的使用要点) | Spring Kafka 的使用要点 | ★★ | 资深 |
| [21-17](#21-17-kafka-4x-有哪些重要变化) | Kafka 4.x 有哪些重要变化？ | ★★ | 架构师 |

## 知识地图

```mermaid
flowchart LR
    ROOT["Kafka"] --> ARCH["架构<br/>Broker · Topic · 分区 · 副本 · KRaft"]
    ROOT --> STORE["存储<br/>segment · 稀疏索引 · 保留与压缩"]
    ROOT --> REP["复制<br/>ISR · HW · LEO · Leader Epoch"]
    ROOT --> PROD["生产者<br/>批量 · 分区器 · acks · 幂等 · 事务"]
    ROOT --> CONS["消费者<br/>消费者组 · 分配 · 再平衡 · 位点 · 共享组"]
    ROOT --> OPS["运维<br/>分区规划 · 线上问题 · 4.x 变化"]
```

---

## 一、架构与存储

### 21-01 Kafka 的整体架构与核心概念

> ★★ ｜ 资深 ｜ 高频

**考察意图**：能否清楚地说出各个概念及其关系。

**30 秒版回答**

| 概念 | 含义 |
| --- | --- |
| Broker | Kafka 的服务节点 |
| Topic | 消息的逻辑分类 |
| **Partition（分区）** | Topic 的物理分片，是**并行和有序的基本单位**：一个分区内的消息严格有序，不同分区之间无序 |
| Replica（副本） | 每个分区有多个副本，分布在不同的 Broker 上，其中一个是 **Leader**，负责写入和默认情况下的读取，其余是 Follower，从 Leader 复制数据。跨机房部署时可以让消费者就近读 Follower：Broker 配 `replica.selector.class`，消费者配 `client.rack` |
| Producer | 生产者，按分区策略把消息写入某个分区的 Leader |
| **Consumer Group（消费者组）** | 一组消费者共同消费一个 Topic，**每个分区在同一时刻只分配给组内的一个消费者**；不同的组互不影响，各自完整地消费一遍 |
| Offset（位点） | 消息在分区中的序号；消费者组的消费进度保存在内部 Topic `__consumer_offsets` 中 |
| Controller | 负责管理集群元数据（分区 Leader 的选举、副本分配）。Kafka 4.x 中由一组运行 Raft 协议的 Controller 节点承担，见 21-11 |

**深入剖析**

```mermaid
flowchart LR
    P["生产者"] -->|"写入 Leader"| B1
    subgraph CLUSTER["Kafka 集群"]
        B1["Broker 1<br/>分区 0 Leader<br/>分区 1 Follower"]
        B2["Broker 2<br/>分区 1 Leader<br/>分区 0 Follower"]
    end
    P --> B2
    B1 -.->|"复制"| B2
    B2 -.->|"复制"| B1
    B1 --> C1["消费者组 A：消费者 1<br/>负责分区 0"]
    B2 --> C2["消费者组 A：消费者 2<br/>负责分区 1"]
    B1 --> G["消费者组 B<br/>独立地消费全部分区"]
    B2 --> G
```

---

### 21-02 Kafka 的消息是如何存储和查找的？

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解分区、segment 和稀疏索引的设计。

**30 秒版回答**

- 每个分区在磁盘上是一个目录，目录中的数据被切分为多个 **segment**（默认每个 1 GB），每个 segment 包含：
  - `.log`：消息数据，**只追加写入**；
  - `.index`：**位点索引**，记录"位点 → 在 .log 文件中的物理位置"；
  - `.timeindex`：**时间索引**，记录"时间戳 → 位点"。
  - 文件名是这个 segment 第一条消息的位点（基准位点），例如 `00000000000000368769.log`。
- 索引是**稀疏的**：不是每条消息都建索引，而是每写入一定量的数据（默认 4 KB）才记录一条，所以索引文件很小，可以通过 mmap 映射到内存中。
- 按位点查找消息：
  1. 在所有 segment 的基准位点中**二分查找**，确定消息在哪个 segment 中；
  2. 在这个 segment 的 `.index` 中**二分查找**不大于目标位点的最大索引项，得到一个物理位置；
  3. 从这个位置开始**顺序扫描** `.log`，直到找到目标位点。
- 按时间查找（例如"从 1 小时前开始消费"）：先通过 `.timeindex` 找到位点，再按位点查找。
- segment 的设计让**过期删除**非常高效：直接删除整个旧的 segment 文件，不需要在文件中间删除数据。

**深入剖析**

```mermaid
flowchart TD
    Q["查找位点 368776"] --> S{"二分查找 segment<br/>基准位点：0 · 368769 · 737337"}
    S --> SEG["segment 368769"]
    SEG --> IDX[".index 稀疏索引<br/>368769 → 0<br/>368772 → 4123<br/>368775 → 8210"]
    IDX -->|"不大于 368776 的最大项：368775 → 位置 8210"| LOG[".log 从位置 8210 开始顺序扫描"]
    LOG --> R["找到位点 368776"]
```

---

### 21-03 副本机制：ISR、HW、LEO 是什么？

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否讲清副本同步状态的几个核心概念。

**30 秒版回答**

- **AR**（Assigned Replicas）：分区的所有副本。
- **ISR**（In-Sync Replicas）：与 Leader **保持同步**的副本集合（包括 Leader 自己）。Follower 在 `replica.lag.time.max.ms`（默认 30 秒）内没有追上 Leader，就被移出 ISR；追上后再加回来。
- **LEO**（Log End Offset）：每个副本日志中**下一条待写入**消息的位点。
- **HW**（High Watermark，高水位）是已提交日志的排他上界。常规稳定复制下，可用 Leader 已知的 ISR 最小 LEO 理解它如何推进。副本刚写完还没报告、ISR 变化或下文的 ELR 规则都可能影响推进。消费者最多读到 HW 之前，`read_committed` 还受未结束事务限制，见 21-10。
- Leader 优先从 ISR 里选。4.1 起新集群默认还会维护一份 **ELR**（Eligible Leader Replicas）：副本已经掉出 ISR，但能确定它没有缺少已提交的消息，ISR 空了以后可以从这里选。两边都没有合适的，就等最后一任 Leader 回来；只有开启 unclean 选举才会去选数据落后的副本，见 21-04。

**深入剖析**

```mermaid
flowchart LR
    subgraph L["Leader：LEO = 10"]
        L1["0 ~ 9 已写入"]
    end
    subgraph F1["Follower 1：LEO = 8"]
        F11["0 ~ 7 已复制"]
    end
    subgraph F2["Follower 2：LEO = 9"]
        F21["0 ~ 8 已复制"]
    end
    HW["稳定 ISR，已报告进度<br/>HW = min(10, 8, 9) = 8<br/>消费者只能读到位点 0 ~ 7"]
    F11 ~~~ HW
```

**ELR 为什么敢从 ISR 外面选**（[KIP-966](https://cwiki.apache.org/confluence/x/mpOzDw)、[官方文档](https://kafka.apache.org/44/operations/eligible-leader-replicas/)）：

- 前提是一条更严格的规则：ISR 的数量小于 `min.insync.replicas` 时，高水位不再往前走。以 3 副本、`min.insync.replicas=2` 为例，ISR 只剩 1 个时，新消息不算提交，消费者也读不到；
- 所以第二个掉出 ISR 的副本，已提交的消息它都有。后来连最后那个 Leader 也坏了，选它不会丢已提交的消息。以前遇到这种情况，只能干等原来的 Leader 回来，或者冒着丢数据的风险做 unclean 选举；
- 4.0 引入时默认不开，要设置 `eligible.leader.replicas.version=1`；4.1 起新建的集群默认开启，从旧版本升级上来的要自己打开。

---

### 21-04 acks 和 min.insync.replicas 怎么配才不丢消息？

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否把生产者参数和 Broker 参数组合起来分析。

**30 秒版回答**

常见配置是 3 副本、`min.insync.replicas=2`、`acks=all`，关闭非同步副本的强制选主。确认时要求至少两个同步副本，副本不足就让写入失败。一个副本故障后，只要还有两个同步副本且 Leader 可用，就能继续写。选主和重试期间可能短暂不可用。发送方要处理结果未知，消费端处理成功后再提交位点。

**深入剖析**

- 生产者的 `acks`：

| acks | 含义 | 可靠性 |
| --- | --- | --- |
| 0 | 发出即认为成功，不等待任何确认 | 最低，可能丢 |
| 1 | Leader 写入本地日志即返回 | Leader 在 Follower 复制前宕机，已确认的记录可能丢失 |
| **all**（即 -1） | **ISR 中所有副本**都写入后才返回 | 最高（Kafka 3.0 起生产者的默认值就是 `all`，并默认开启幂等） |

- **只设置 `acks=all` 还不够**：**`min.insync.replicas`** 默认为 1，ISR 只剩 Leader 时也能确认。提高下限后，ISR 不足时写入会报错。副本数可能在追加日志后才跌破下限，收到失败不能据此认定消息没写入。
- **`unclean.leader.election.enable=false`**（默认值）：不允许让数据落后的副本当 Leader，否则已确认的消息会丢失。
- 再加上生产者的重试和消费者"处理成功后再提交位点"，见[《20 MQ 通用与选型》](20-MQ通用与选型.md)20-03。

**坏几台会怎样？** 以下假设 3 个副本原先都在 ISR 中，`acks=all`，故障副本已经移出 ISR。剩余副本均保持同步，且已有可用的 Leader 和控制器多数派。

| `min.insync.replicas` | 坏 1 台 | 坏 2 台 | 返回成功的消息至少有几份 |
| --- | --- | --- | --- |
| 1（默认） | 能写 | 能写 | 1 份，唯一副本永久损坏时有丢失风险 |
| **2（推荐）** | 能写 | 不能写，报 `NotEnoughReplicas` | 2 份 |
| 3 | 不能写 | 不能写 | 3 份，但重启任何一台都会停写 |

**开启 ELR 以后，`min.insync.replicas` 要换个地方配**（ELR 见 21-03，4.1 起新集群默认开启）。Broker 级别的动态配置会被移除，也不允许再设；要配在集群级或者主题级，集群级没配过的，会按控制器的静态配置自动补一份（[官方文档](https://kafka.apache.org/44/operations/eligible-leader-replicas/)）。升级以后要用 `kafka-configs.sh` 查一遍实际生效的值，不要以为还是原来那个。

**追问链**

1. **3 个副本、`min.insync.replicas=2`，`acks=all` 等的是 2 个还是 3 个？** 2 是下限。ISR 稳定为 3 个时要等 3 个，稳定为 2 个时要等 2 个。在 ISR 内的慢副本会拖长确认时间。等待过程中副本可能追上、退出 ISR，也可能先发生请求超时。
2. **发送超时了，消息到底写进去没有？** 先分阶段。等元数据或缓冲区超时且尚未入队，这次调用没有发出记录。请求发出后迟迟收不到确认，可能已经写入，只是响应丢了。[`delivery.timeout.ms`](https://kafka.apache.org/41/configuration/producer-configs/#producerconfigs_delivery.timeout.ms) 默认 2 分钟，覆盖排队、等待确认和重试。遇到不可重试的错误、重试次数耗尽或加入了更早到期的批次，都可能提前失败。开启幂等能防止客户端重试同一批次造成重复，应用重新调用 `send()` 则是新记录。重要业务用发件箱配合消费端幂等，见[《20 MQ 通用与选型》](20-MQ通用与选型.md)20-09。
3. **`NotEnoughReplicas` 和 `NotEnoughReplicasAfterAppend` 有什么区别？** 前一个在写之前就发现同步副本不够，消息没有写。后一个是已经写进 Leader，等其他副本时才发现不够，消息已经在 Leader 的日志里，只是没达到要求。两个都可以重试，都应该告警。
4. **机房断电，三台一起停，还会丢吗？** 可能会。Kafka 默认不主动刷盘，三台的页缓存一起没了，最后一小段就丢了。所以三个副本要分到不同的机架或可用区（用 `broker.rack` 告诉 Kafka），让它们不会同时断电。也可以强制每条都刷盘，但吞吐会掉得很厉害，见 20-11 的实测。

---

### 21-05 只靠 HW 会出什么问题？Leader Epoch 解决了什么？

> ★★★ ｜ 资深 / 架构师 ｜ 中频，区分度高

**考察意图**：是否理解 HW 的更新存在延迟，以及由此导致的数据丢失和不一致。

**30 秒版回答**

- 问题根源：Follower 的 HW 是在**下一次**拉取请求的响应中才从 Leader 那里得知的，比 Leader 的 HW **滞后一轮**。
- 早期版本中，副本重启后会把日志**截断到自己记录的 HW**。由于 HW 滞后，可能出现：
  - **数据丢失**：Follower B 已经有消息 m2，但它的 HW 还没更新，重启后把 m2 截掉；此时 Leader A 宕机，B 成为 Leader，A 恢复后作为 Follower 又按 B 的状态截断了 m2，m2 被彻底丢失；
  - **数据不一致**：两个副本在同一个位点上存放了不同的消息。
- **Leader Epoch**（Kafka 0.11 引入）：每一任 Leader 有一个递增的 epoch 编号，每个副本记录"每个 epoch 从哪个位点开始"。副本重启或成为 Follower 时，**不再依据自己的 HW 截断**，而是向当前 Leader 询问"我的最后一个 epoch 在你那里结束于哪个位点"，再截断到这个准确的位置。这样就避免了因 HW 滞后造成的误截断。

**深入剖析**

```mermaid
sequenceDiagram
    participant A as 副本 A（Leader，epoch 1）
    participant B as 副本 B（Follower）
    Note over A,B: 两者都已写入 m1、m2；B 记录的 HW 还停在 m1 之后
    B->>B: 重启
    Note over B: 旧机制：按自己的 HW 截断，删掉了 m2
    B->>A: Leader Epoch 机制：询问 epoch 1 在 A 上结束于哪个位点
    A-->>B: epoch 1 结束于 m2 之后
    B->>B: 保留 m2，不做错误截断
```

---

## 二、生产与消费

### 21-06 生产者是怎么发送消息的？

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解生产者的批量发送机制及其关键参数。

**30 秒版回答**

1. 调用 `KafkaProducer.send()` 的业务线程执行拦截器，获取主题元数据，序列化键和值。显式分区优先，其次是自定义分区器，再走内置策略。
2. **RecordAccumulator** 按主题和分区维护批次队列。能放下就追加到队尾的 `ProducerBatch`，否则申请缓冲区建新批次。正常入队后 `send()` 返回这条记录的 Future。获取元数据和申请缓冲区都可能阻塞调用线程。
3. 后台 **Sender 线程**按 Leader 所在的 Broker 组织请求。同一请求可以携带多个分区的批次。
4. 根据 `acks` 判断何时算发送成功。遇到可重试错误且还有预算时重新入队。批次最终成功或失败时，客户端通知回调并让等待结果的调用方继续执行。

关键参数：

| 参数 | 作用 |
| --- | --- |
| `batch.size`（默认 16 KiB） | 分区批量累积的目标大小。超过该值的单条记录可单独成批，还要检查 `max.request.size` 等限制 |
| `linger.ms` | 为了攒批主动等待的时间上限。**Kafka 4.0 起默认值由 0 改为 5 毫秒**（KIP-1030）。连接未就绪等情况仍可能让实际排队时间更长 |
| `buffer.memory`（默认 32 MiB） | 记录缓冲池的容量。压缩、在途请求等还会占用额外内存 |
| `max.block.ms`（默认 60 秒） | `send()` 等待元数据和分配缓冲区共用的预算。用户序列化器和分区器自身的耗时不计入 |
| `compression.type` | 按批次压缩（lz4、zstd 等） |
| `max.in.flight.requests.per.connection`（默认 5） | 每个连接上未确认的请求数上限。开启幂等时必须不超过 5，关闭幂等且允许多个请求在途时，重试可能打乱分区内顺序 |
| `enable.idempotence`（3.0 起无冲突配置时默认 true） | 幂等发送，见 21-10 |

- **分区器**　没有显式指定分区且使用[默认分区策略](https://kafka.apache.org/41/configuration/producer-configs/)时，有 key 的消息按序列化后的键计算分区。需保持分区数、序列化规则不变，且不能忽略键。无 key 时采用粘性分区，以便形成较大的批次。[4.1.0 的内置分区器](https://github.com/apache/kafka/blob/4.1.0/clients/src/main/java/org/apache/kafka/clients/producer/internals/BuiltInPartitioner.java#L196-L208)按累积写入字节数和是否允许切换决定何时重选，重选也可能回到原分区。
- **自定义分区器可以直接写 `Math.abs(hash) % n` 吗？** 本机 JDK 8 验证，`hash = Integer.MIN_VALUE`、分区数为 3 时结果是 -2，因为该整数取绝对值后仍为负数。对正分区数使用 `Math.floorMod(hash, n)` 得到 1。两种算法对一般负数也可能选出不同分区，已有流量切换前要处理同一键跨分区的顺序问题。
- 来源：[KIP-1030](https://cwiki.apache.org/confluence/display/KAFKA/KIP-1030:+Change+constraints+and+default+values+for+various+configurations)。从 3.x 升级到 4.x 后，对延迟非常敏感的场景要留意 `linger.ms` 默认值的变化。

**深入剖析**

下图按 [Kafka 4.1.0 Java 客户端](https://github.com/apache/kafka/blob/4.1.0/clients/src/main/java/org/apache/kafka/clients/producer/KafkaProducer.java#L942-L1061)自绘，展示非事务、默认分区策略、未指定分区且 `acks=all` 时的常规路径。

```mermaid
flowchart TD
    APP["业务线程 send()"] --> SER["拦截器、获取元数据<br/>序列化键和值"]
    SER --> PART["有键按哈希选分区<br/>无键由累加器按粘性策略选分区"]
    PART --> ACC["RecordAccumulator<br/>追加到分区批次队列"]
    ACC --> RET["向调用方返回 Future"]
    ACC --> SENDER["Sender 线程<br/>按 Broker 取批次并组装请求"]
    SENDER --> BROKER["各分区 Leader"]
    BROKER --> RES["Sender 处理响应"]
    RES -->|"可重试且还有预算"| ACCQ["批次重新入队，退避后再试"]
    ACCQ --> SENDER
    RES -->|"成功或最终失败"| CB["执行批次内的回调<br/>唤醒等待 Future 的线程"]
```

**追问链**

1. **`acks=all` 要等上一条确认后才能发下一条吗？** `acks=1` 和 `acks=all`（即 `-1`）决定 Broker 的确认条件，见 21-04。业务线程可以连续调用 [`send()`](https://kafka.apache.org/41/javadoc/org/apache/kafka/clients/producer/KafkaProducer.html)。如果在循环里每次都调用 `send(record).get()`，这个线程就会逐条等待。即使把每条连接的在途请求上限设为 1，一个请求也能携带多条记录。若设 `acks=0`，客户端不等 Broker 确认，返回的偏移量为 -1。

   本机用 4.1.0 的 `ProducerConfig` 验证，只写旧参数 `request.required.acks=1`，实际仍为默认的 `all`。改用 `acks=1` 后，默认幂等随之关闭。若同时显式指定 `enable.idempotence=true`，配置校验抛出 `ConfigException`。
2. **没攒满也没等够 5 毫秒，为什么这批就被取走了？** [Sender](https://github.com/apache/kafka/blob/4.1.0/clients/src/main/java/org/apache/kafka/clients/producer/internals/Sender.java#L357-L397) 先判断哪些节点可发，再让[累加器](https://github.com/apache/kafka/blob/4.1.0/clients/src/main/java/org/apache/kafka/clients/producer/internals/RecordAccumulator.java#L848-L929)按节点取批次。用 4.1.0 客户端、模拟时钟和分区元数据，令 P0、P1 的 Leader 在 A，P2 的 Leader 在 B。三个批次同时创建，只有 P0 已满，`linger.ms=5`。请求空间足够时，第 1 毫秒就能从 P0 和 P1 各取走一批，B 到第 5 毫秒才就绪。这是本机队列实验，未连接 Broker。
3. **回调里能等同一批的 Future 吗？** 不要这样做。4.1.0 的 [ProducerBatch](https://github.com/apache/kafka/blob/4.1.0/clients/src/main/java/org/apache/kafka/clients/producer/internals/ProducerBatch.java#L294-L320) 先写入结果，再依次执行回调，最后才唤醒等待者。本机给一个批次放入两条记录，模拟完成时，两个回调内看到的 `isDone()` 都是 false，回调返回后才都是 true。在回调里阻塞等待同批结果会卡住发送线程。调用方用 `get(timeout, unit)` 等待超时也只结束本次等待，不会取消发送。
4. **回调一定由 Sender 线程执行吗？** 还没入队就失败时，要看异常类型。[KafkaProducer.doSend](https://github.com/apache/kafka/blob/4.1.0/clients/src/main/java/org/apache/kafka/clients/producer/KafkaProducer.java#L1049-L1074) 捕获 `ApiException` 时，有回调就先在调用线程执行，再返回失败的 Future。本机用 4.1.0 客户端，在没有主题元数据时将 `max.block.ms` 设为 0，实测超时回调在调用线程执行，`send()` 返回时 Future 已失败。序列化器抛出的 `SerializationException` 则可直接从 `send()` 抛出。

---

### 21-07 消费者组如何分配分区？

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否了解几种分配策略及其区别。

**30 秒版回答**

- 一个分区在同一时刻只能分配给消费者组中的一个消费者，所以**组内的消费者数量超过分区数时，多出来的消费者会空闲**。
- 传统（classic）协议中，由组内的一个消费者（Leader 消费者）在客户端执行分配策略：

| 策略 | 做法 | 特点 |
| --- | --- | --- |
| Range | 对每个 Topic，把分区按范围平均分给消费者 | 订阅多个 Topic 时，排在前面的消费者可能分到更多分区 |
| RoundRobin | 把所有 Topic 的分区轮流分给消费者 | 更均匀 |
| Sticky | 尽量均匀，并且再平衡时**尽量保持原来的分配** | 减少分区的迁移 |
| **CooperativeSticky** | 在 Sticky 的基础上使用**增量协作式再平衡** | 再平衡时只撤销需要移动的分区，其他分区继续消费，见 21-08 |

- Kafka 3.0 起，消费者的默认配置是 `[RangeAssignor, CooperativeStickyAssignor]`。
- Kafka 4.0 正式推出的**新消费者组协议**（KIP-848）把分配逻辑移到了服务端的组协调器中，见 21-08。

---

### 21-08 再平衡有什么问题？新的再平衡协议做了什么改进？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：是否遇到过频繁再平衡的问题，是否了解 Kafka 4.0 的新协议。

**30 秒版回答**

消费者上线、下线、超时，分区数变化，都会触发再平衡。老协议会让整个组先停下来，重新分完再干活，消费者越多停得越久。后来有了增量式，只动需要换手的分区。4.0 的新协议更进一步，由服务端来分，每个消费者自己跟服务端对，不用大家一起等。不过客户端要自己把 group.protocol 改成 consumer 才用得上。平时要防的，是处理太慢被踢出组。

**深入剖析**

- **触发条件**：消费者加入或离开（包括崩溃、发布重启）；消费者被判定为失效（心跳超时，或两次 `poll` 之间的间隔超过 `max.poll.interval.ms`，默认 5 分钟）；订阅的 Topic 的分区数变化。
- **传统协议（eager）的问题**：再平衡开始时，**所有消费者都放弃自己的全部分区**，等待重新分配，期间整个组停止消费（类似一次全局停顿）。消费者越多、再平衡越频繁，影响越大。滚动发布时，每重启一个实例就触发一次再平衡。
- 改进的历程：
  1. **增量协作式再平衡**（2.4，CooperativeStickyAssignor）：只撤销需要移动到其他消费者的那部分分区，其余分区继续消费；
  2. **静态成员**（`group.instance.id`，2.3）：消费者有固定的身份，短暂重启时有机会保留原分配，适合滚动发布；
  3. **新的消费者组协议**（KIP-848，**Kafka 4.0 正式发布**）：
     - 分配由**服务端的组协调器**完成，不再依赖客户端的 Leader 消费者；
     - 完全是**增量**的：每个消费者通过心跳独立地获取自己的目标分配，没有全组的同步屏障，一个消费者的变化不会让整个组停下来；
     - Broker 端默认开启，**但消费者客户端默认仍使用旧协议**，需要设置 `group.protocol=consumer` 才会启用（来源：[Apache Kafka 4.0.0 发布公告](https://kafka.apache.org/blog/2025/03/18/apache-kafka-4.0.0-release-announcement/)）。
- 避免意外再平衡的常见措施：
  - 单次 `poll` 返回的消息要能在 `max.poll.interval.ms` 内处理完，必要时调小 `max.poll.records`；
  - 耗时的处理不要放在 `poll` 循环中同步执行；
  - 使用静态成员或新协议。

**换成新协议，有几个配置搬到了服务端**（[官方文档](https://kafka.apache.org/44/operations/consumer-rebalance-protocol/)）：

| 旧协议的客户端配置 | 新协议 |
| --- | --- |
| `partition.assignment.strategy` | 不能再用。服务端 `group.consumer.assignors` 提供 `uniform`（默认）和 `range`，客户端用 `group.remote.assignor` 选 |
| `heartbeat.interval.ms` | 不能再用。服务端 `group.consumer.heartbeat.interval.ms`，默认 5 秒 |
| `session.timeout.ms` | 不能再用。服务端 `group.consumer.session.timeout.ms`，默认 45 秒 |
| `max.poll.interval.ms` | 不变，还在客户端，默认 5 分钟 |

所以只加一行 `group.protocol=consumer` 不够，原来写在客户端的那三项要删掉，需要特别调整的，去服务端按组配置。

**追问链**

1. **怎么判断再平衡是不是太频繁？** 看消费者的 `rebalance-rate-per-hour` 和 `rebalance-latency-avg` 两个指标。先对照发布、扩缩容和订阅分区变化的时间。平时也一直有，就看日志里的原因：多半是处理超过了 `max.poll.interval.ms`，其次是长时间 GC 或者网络抖动，让心跳超时。
2. **一条消息要处理 10 分钟，怎么办？** 超过 [`max.poll.interval.ms`](https://kafka.apache.org/41/configuration/consumer-configs/) 会让动态成员失效，未提交的记录可能被再次处理。静态成员超时会停止心跳，分区通常要等到会话超时才重新分配。可以把这个值调大，并把 `max.poll.records` 设成 1。若把消息交给工作线程，要关闭自动提交。拉取线程用 `pause()` 暂停该分区，继续按时 `poll()`，只提交已连续完成的位置，再按处理能力 `resume()`，见 21-09。最彻底的是把长任务拆出去，消息里只放任务号。
3. **滚动发布时，怎么减少再平衡？** 给每个实例配固定的 `group.instance.id`，变成静态成员。在会话超时之前以相同身份重启、订阅和组成员等条件不变时，有机会免去一次再平衡。代价是它真的挂了，也要等到会话超时，分区才会交给别人，这段时间没人消费。所以超时时间比一次重启略长就行，不要设得太大。
4. **升级到新协议要停机吗？** 不用。服务端 4.0 起就支持，把消费者一个一个改成 `group.protocol=consumer` 重启，期间新旧成员可以在同一个组里。用了自定义分配器的先别换：新协议目前不支持在客户端自己分配。各版本的默认值什么时候变，见 21-17。

---

### 21-09 位点如何提交？什么情况下会重复或丢失？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解提交时机与处理时机的关系。

**30 秒版回答**

- 位点保存在内部 Topic `__consumer_offsets` 中（默认 50 个分区，按消费者组哈希分布）。
- 提交方式：
  - **自动提交**（`enable.auto.commit=true`，默认间隔 5 秒）：客户端按间隔提交消费位置。它不知道业务线程是否已经处理完成。若把记录交给其他线程后继续 `poll`，可能先提交位点，崩溃后跳过未完成的记录；
  - **手动同步提交**（`commitSync`）：可靠，但会阻塞；
  - **手动异步提交**（`commitAsync`）：不阻塞，失败不会自动重试（因为重试可能用旧位点覆盖新位点），通常在关闭前再同步提交一次。
- 两类问题：
  - **先提交、后处理** → 崩溃时**丢失**；
  - **先处理、后提交** → 崩溃时**重复**（处理完还没来得及提交）。
- 结论：采用"**先处理、后提交**"，接受可能的重复，由**消费端幂等**来解决，见[《20 MQ 通用与选型》](20-MQ通用与选型.md)20-04。
- 需要严格不重复时，可以把位点和处理结果**在同一个数据库事务中**保存，每次分区分配后都从数据库读取进度并用 `seek` 定位。分区被撤销时还要防止旧持有者继续写入。

**追问　一次 poll 拉到一批记录，工作线程乱序完成，提交哪个位点？**

按分区分别维护进度。某分区拉到 40、41、42，先完成 40 和 42，此时只能提交 41，即恢复时先读尚未完成的 41。等 41 也成功后才可以推进到本批末尾的下一位置。实际日志偏移量允许有空洞，跟踪已拉取记录的顺序和 [ConsumerRecords.nextOffsets()](https://kafka.apache.org/41/javadoc/org/apache/kafka/clients/consumer/KafkaConsumer.html) 提供的批末位置，无须等待一个根本不存在的编号。再均衡时要阻止旧任务提交已交出去的分区。

**仅在整批成功时提交，失败就直接返回，能重读吗？** 原生消费者的 `poll` 拿到记录后，当前读取位置就向前移动了，未提交只影响恢复位置。如果直接处理并提交下一批，仍可能越过失败记录。可先暂停该分区、原地重试，或由消费线程在处理好在途任务后用 `seek` 回到失败处。使用监听容器时，应把失败交给其错误处理机制，避免吞掉异常后按成功处理。

**追问　只有一个分区和一个普通消费者实例，既要并行又不能漏，怎么安排线程？**

先判断顺序要求。全分区严格有序时只能把独立的预处理并行化，按顺序提交业务效果，或者做有序批写。只要求同一订单有序时，可以由拉取线程按订单号把消息交到有限个串行队列，不同队列并行。工作线程只报告完成结果，关闭 `enable.auto.commit`，由拉取线程按各分区可安全恢复的位置调用 `commitSync(offsets)`。无参 `commitSync()` 会按最近一批拉取进度提交，可能越过尚未完成的记录。[KafkaConsumer](https://kafka.apache.org/41/javadoc/org/apache/kafka/clients/consumer/KafkaConsumer.html) 不能由多个工作线程随意并发操作。

队列到高水位前预留一批拉取空间，暂停相应分区，继续按时调用 `poll`。低水位恢复。重新分配后重新建立暂停状态。对已撤销的分区，不再派发旧任务，迟到的成功结果不能推进新一代的位点。若第一条失败而后面九十九条已经落库，重启后仍可能重读这九十九条，业务写入必须能防重。

---

### 21-10 Kafka 的幂等与事务是怎么实现的？

> ★★★ ｜ 资深 ｜ 中频

**考察意图**：是否理解幂等生产者和事务的实现原理与适用范围。

**30 秒版回答**

- **幂等生产者**：
  - 生产者初始化时获得一个**生产者 ID**（PID），发往每个分区的消息带有一个**单调递增的序列号**；
  - Broker 为每个"PID + 分区"记录最近的序列号，收到序列号重复的消息就丢弃（仍返回成功），序列号不连续就报错；
  - 效果：生产者的重试不会在**单个分区**中产生重复，并且在开启幂等时能保证分区内的顺序。
  - 局限：只在一个生产者会话内有效，生产者重启后 PID 会变。
- **事务**：
  - 配置 `transactional.id`（跨重启保持不变），由**事务协调器**管理事务状态（记录在内部 Topic `__transaction_state` 中）；
  - 一个事务可以原子地写入**多个分区**，并且可以把**消费位点的提交**也加入同一个事务（`sendOffsetsToTransaction`）；
  - 提交时采用两阶段：协调器先写入"准备提交"，再向涉及的分区写入**事务标记**（控制消息）；
  - 消费者设置 [`isolation.level=read_committed`](https://kafka.apache.org/41/configuration/consumer-configs/) 后，会跳过已中止的事务记录，仍能读到非事务记录。但若分区中位点 40 的事务未结束，即使 41 是非事务记录，也要等前面的事务结束才能按顺序交付。
  - 同一个 `transactional.id` 的新生产者实例启动后，旧实例会被**隔离**（通过递增的 epoch），防止"僵尸实例"继续写入。
  - 4.0 加强了事务协议（[KIP-890](https://cwiki.apache.org/confluence/x/B40ODg)，服务端 `transaction.version=2`，配合 4.0 及以上的生产者）：**每个事务**都会递增一次 epoch，上一个事务里迟到的消息会被拒绝，不会混进下一个事务。
- 适用范围："从 Kafka 读、处理、写回 Kafka"的闭环（Kafka Streams 的 `exactly_once_v2`）。涉及外部数据库时不能保证，见[《20 MQ 通用与选型》](20-MQ通用与选型.md)20-12。

---
## 三、集群与运维

### 21-11 KRaft 模式是怎么工作的？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：是否理解 Kafka 为什么去掉 ZooKeeper，以及新的元数据管理方式。

**30 秒版回答**

- KRaft 把集群元数据（Topic、分区、副本分配、ISR、Broker 注册信息、配置、ACL 等）从 ZooKeeper 搬回 Kafka 自己管理。
- 若干个节点担任 **Controller**（通常 3 个或 5 个），用 Raft 协议组成一个仲裁组，选出一个 **Active Controller** 处理所有元数据变更。
- 元数据变更被写成一条条记录，追加到内部 Topic **`__cluster_metadata`**（只有一个分区），由 Raft 复制到多数派 Controller 后才算提交。
- Broker 主动从 Active Controller **拉取**这份元数据日志，按顺序应用到内存中的元数据视图；日志定期生成快照，防止无限增长。
- 时间线：3.3 起 KRaft 可用于生产；3.9 是最后一个支持 ZooKeeper 的版本，也是迁移的桥梁；**4.0 彻底移除 ZooKeeper**。

**深入剖析**

```mermaid
flowchart TD
    subgraph CQ["Controller 仲裁组（Raft）"]
        AC["Active Controller<br/>处理所有元数据变更"]
        C2["Controller 2<br/>热备"]
        C3["Controller 3<br/>热备"]
    end
    AC -->|"复制 __cluster_metadata"| C2
    AC -->|"复制 __cluster_metadata"| C3
    B1["Broker 1"] -->|"注册、心跳<br/>拉取元数据日志"| AC
    B2["Broker 2"] -->|"注册、心跳<br/>拉取元数据日志"| AC
    B3["Broker 3"] -->|"注册、心跳<br/>拉取元数据日志"| AC
```

和 ZooKeeper 模式相比，根本变化是**元数据从"一份需要反复同步的状态"变成了"一条有序的事件日志"**：

| 对比项 | ZooKeeper 模式 | KRaft 模式 |
| --- | --- | --- |
| 元数据存放 | ZooKeeper 的 znode | `__cluster_metadata` 日志 + 快照 |
| Controller | 某个 Broker 抢到 ZooKeeper 临时节点后成为 Controller | 专门的 Controller 仲裁组，Raft 选主 |
| Controller 故障切换 | 新 Controller 要从 ZooKeeper **重新加载全部元数据**，分区越多越慢 | 热备 Controller 内存中已有最新元数据，切换快 |
| 元数据传播 | Controller 向每个 Broker 推送更新请求，可能不一致 | Broker 按位点拉取日志，清楚知道自己落后多少 |
| 运维 | 两套系统，各自部署、监控、做安全配置 | 一套系统 |

KRaft 的 Raft 实现和教科书上的 Raft 有一个明显区别：Follower 是**主动拉取**日志（和 Kafka 分区副本的复制方式一致），而不是由 Leader 推送（KIP-595）。

**追问链**

1. **Controller 为什么部署 3 个或 5 个，而不是 4 个？** Raft 需要多数派存活：3 个容忍 1 个故障，5 个容忍 2 个；4 个仍然只能容忍 1 个故障，多一台机器没有带来更高的容错能力，原理见[《09 分布式理论》](../03-分布式与微服务/09-分布式理论.md)中的 Raft 部分。
2. **Controller 和 Broker 能部署在同一个进程里吗？** 可以（`process.roles=broker,controller`，称为合并模式），适合开发测试；生产环境建议 Controller 独立部署，避免 Broker 的负载影响元数据管理。
3. **Controller 的成员能在线调整吗？** 3.9 引入了动态仲裁组（KIP-853），可以在线增减 Controller；之前的静态配置方式需要停机修改。
4. **ZooKeeper 模式的集群怎么升级到 4.x？** 不能直接升级。要先在 3.x（推荐 3.9）上完成迁移：部署 KRaft Controller 并开启迁移模式 → Controller 从 ZooKeeper 复制元数据 → 逐个重启 Broker 切换到 KRaft → 确认无误后结束迁移。结束迁移后不能回退，然后才能升级到 4.x。

**架构师加分点**

- 迁移是一次元数据层的切换，最好安排在业务低峰，并提前在演练环境中完整走一遍，包括"迁移中途回退"的预案。
- 原来依赖 ZooKeeper 的外围工具（例如直接读 ZooKeeper 节点的监控脚本、老版本的管理平台）在 4.x 上都会失效，要提前盘点。

**追问　Kafka 选主到底选的是谁？**

元数据仲裁组选出的活动 Controller 负责集群元数据变更。分区 Leader 是每个数据分区负责读写协调的副本。消费组的协调器负责成员和分配管理，经典组协议中还可能选一个成员计算分配方案。新消费组协议由服务端计算分配。排查故障时要先说清是哪一种角色失效。

元数据仲裁组的多数派只解释元数据变更如何提交。判断一条业务消息是否提交，还要看对应分区的副本同步进度，见 21-03。

---

### 21-12 日志保留策略与日志压缩

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否清楚 Kafka 两种清理策略的语义和适用场景。

**30 秒版回答**

- 由 Topic 的 `cleanup.policy` 决定，有三种取值：`delete`（默认）、`compact`、`compact,delete`。
- **delete（按时间或大小删除）**：
  - `retention.ms` 默认 7 天，`retention.bytes` 默认 -1（不按大小限制，且这个值是**每个分区**的上限）；
  - 删除以 **segment 为单位**：只有整个 segment 都过期才会被删除，正在写入的 active segment 不会被删除，所以实际保留时间会比配置的长一些；
  - 按时间判断时，使用的是 segment 中消息的**最大时间戳**。
- **compact（日志压缩）**：同一个 key 只保留**最新的一条**，key 相同的旧值会被清理。
  - 典型用途：`__consumer_offsets`、Kafka Streams 的状态变更日志、用 Kafka 保存"每个实体的最新状态"。

**深入剖析**

日志压缩前后对比（示例）：

| 位点 | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 压缩前 | K1=a | K2=b | K1=c | K3=d | K2=null | K1=e | K3=f |
| 压缩后 | | | | | K2=null | K1=e | K3=f |

需要注意的几点：

- **位点不变**：压缩只删除记录，不会重新编号，所以压缩后位点之间会有空洞，消费者读取时会自动跳过。
- **顺序不变**：保留下来的记录仍然按原来的顺序排列。
- **删除用墓碑**：value 为 `null` 的记录叫**墓碑**（tombstone），表示删除这个 key。墓碑本身会再保留 `delete.retention.ms`（默认 1 天），让落后的消费者也有机会看到"这个 key 被删除了"，之后墓碑也会被清理。
- **压缩不是实时的**：后台的 cleaner 线程只处理非 active 的 segment，并且要等"未压缩部分"的占比超过 `min.cleanable.dirty.ratio`（默认 0.5）才会开始。所以消费者**仍然可能读到同一个 key 的多个旧值**，不能把压缩当成"读到的一定是唯一值"。

**追问链**

1. **压缩 Topic 能当数据库用吗？** 可以用来保存"每个 key 的最新状态"并在启动时重建本地状态（Kafka Streams 的 KTable 就是这么做的），但它不支持按 key 查询，也不保证读到的是唯一值，不能替代数据库。
2. **`compact,delete` 有什么用？** 既按 key 去重，又给整体数据设置过期时间。适合"保留最近一段时间内每个 key 的最新值"。
3. **数据要保存很久但磁盘不够怎么办？** 使用分层存储（Tiered Storage，3.9 起官方标注为生产可用）：Broker 本地只保留最近的数据（`local.retention.ms`），更早的 segment 上传到对象存储，`retention.ms` 控制总保留时间，消费者读旧数据时由 Broker 从远端读取。

**生产实践 / 踩坑**

- 某个分区流量特别大，`retention.bytes` 没配，磁盘被写满导致 Broker 下线。按大小限制时要记住它是**每个分区**的上限，总占用 = 分区数 × 副本数 × `retention.bytes`。
- 业务以为"7 天后消息就没了"，但 segment 一直没滚动（流量很小，`segment.ms` 默认也是 7 天），实际保留接近 14 天。对保留时间有合规要求的 Topic，要同时调小 `segment.ms`。

---

### 21-13 分区数如何确定？分区越多越好吗？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：能否量化地规划分区数，并说出分区过多的代价。

**30 秒版回答**

- 分区是并行的上限：一个消费者组里，**同时工作的消费者数不会超过分区数**。
- 常用的估算方法：先压测出单个分区的生产吞吐 Tp 和消费吞吐 Tc，目标吞吐为 T，则分区数至少为 `max(T / Tp, T / Tc)`，再按未来一到两年的增长留出余量。
- 分区不是越多越好，代价有：
  - 每个分区副本都对应一组 segment 文件和索引文件，占用文件句柄和内存；
  - Follower 要为每个分区拉取数据，分区越多复制开销越大，`acks=all` 的延迟可能上升；
  - 生产者按分区攒批，分区越多，每批越小，批量和压缩的效果越差，占用的缓冲区也越多；
  - Broker 故障时需要切换 Leader 的分区越多，恢复时间越长。
- **分区只能增加，不能减少**；而且增加分区会改变 key 到分区的映射，破坏按 key 的顺序。

**深入剖析**

为什么增加分区会破坏顺序：默认分区器对 key 计算哈希，再对分区数取模。分区数变了，同一个 key 会被路由到另一个分区。

```mermaid
flowchart LR
    K["key = order-7"] --> H["hash(key)"]
    H -->|"扩容前：对 3 取模"| P1["分区 1<br/>还有未消费的旧消息"]
    H -->|"扩容后：对 4 取模"| P3["分区 3<br/>新消息"]
    P1 --> CA["消费者 A"]
    P3 --> CB["消费者 B<br/>可能先处理新消息"]
```

图中的分区号是示例值。关键在于：扩容的那一刻，同一个订单的旧消息和新消息分别在两个分区，由两个消费者并行处理，新消息可能先于旧消息被处理。

**追问链**

1. **需要按 key 有序的 Topic，以后流量涨了怎么办？** 一开始就按长期峰值预留足够的分区；确实要扩容时，选择业务低峰，先停止生产、等旧分区消费完，再扩分区、恢复生产，或者新建 Topic 做迁移。
2. **分区数已经到上限，消费还是跟不上？** 不一定要加分区：可以在消费者内部按 key 把消息分发到多个线程（同一个 key 进同一个线程，保持顺序）；不要求顺序的场景，可以考虑 4.2 起生产可用的共享组（见 21-15）。
3. **分区数怎么取值？** 尽量取消费者实例数的整数倍（例如 12、24、48），让分配更均匀。

**架构师加分点**

- 分区数是 Topic 设计中最难修改的参数，要和"是否需要按 key 有序""消费者能扩到多少个实例"一起设计，并写进 Topic 的设计评审。
- 单个 Broker 能承载的分区副本数有经验上限，KRaft 提高了集群整体的上限，但每个分区的文件、内存、复制成本依然存在，具体数值以所用版本和云厂商的建议为准。

---

### 21-14 Kafka 常见的线上问题有哪些？

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：是否有真实的 Kafka 运维和排障经验。

**30 秒版回答**

| 现象 | 常见原因 | 处理方式 |
| --- | --- | --- |
| 消费积压持续增长 | 消费逻辑慢、下游慢、消费者数不足 | 见[《20 MQ 通用与选型》](20-MQ通用与选型.md)中的积压处理 |
| 频繁再平衡，日志里出现 poll 超时 | 单次 poll 的消息处理时间超过 `max.poll.interval.ms`（默认 5 分钟） | 调小 `max.poll.records`、优化处理逻辑、使用静态成员或新协议 |
| 重复消费 | 再平衡或崩溃时位点还没提交 | 消费端幂等 |
| 生产者发送超时 | 入队前等待元数据与申请缓冲区耗尽 `max.block.ms`，或批次到达 `delivery.timeout.ms` 期限，见 21-04、21-06 | 查 Broker 负载；不要在发送回调里做耗时操作 |
| 写入报 NotEnoughReplicas | ISR 数量低于 `min.insync.replicas` | 查 Follower 为什么跟不上 |
| ISR 频繁收缩、扩张 | Follower 落后超过 `replica.lag.time.max.ms`（默认 30 秒）：磁盘 IO 慢、网络抖动、GC 停顿 | 查磁盘、网络、GC 日志 |
| 磁盘写满，Broker 下线 | 保留策略配置不当、某个分区数据倾斜 | 加磁盘、调保留策略、做好磁盘告警 |
| 报 RecordTooLargeException | 消息超过 1 MB 左右的默认上限 | 压缩；大内容存对象存储，消息里只放引用 |
| 某个分区特别忙 | 热点 key | 拆分热点 key（会失去这个 key 的顺序）或自定义分区器 |
| 开启 TLS 后 Broker CPU 明显升高 | 数据要在用户态加密，无法再使用 sendfile 零拷贝 | 评估 CPU 余量，按需扩容 |

**深入剖析**

```mermaid
flowchart TD
    S["消费变慢 / 积压告警"] --> Q1{"消费者组<br/>在频繁再平衡？"}
    Q1 -->|是| R1["看 max.poll.interval.ms<br/>和单批处理耗时"]
    Q1 -->|否| Q2{"所有分区都积压？"}
    Q2 -->|"只有少数分区"| R2["热点 key 或<br/>某个消费者实例异常"]
    Q2 -->|是| Q3{"消费者 CPU / 下游<br/>是否到瓶颈？"}
    Q3 -->|是| R3["优化处理逻辑<br/>扩消费者，不超过分区数"]
    Q3 -->|否| R4["查 Broker：<br/>磁盘 IO、Page Cache 命中率、网络"]
```

排查常用工具和指标：

- `kafka-consumer-groups.sh --describe --group <组名>`：看每个分区的 LAG 和当前分配给哪个消费者。
- `kafka-topics.sh --describe --under-replicated-partitions`：找出副本不足的分区。
- Broker 指标：`UnderReplicatedPartitions`、`UnderMinIsrPartitionCount`、`OfflinePartitionsCount`、`RequestHandlerAvgIdlePercent`（请求处理线程的空闲率，持续偏低说明 Broker 忙不过来）。

**生产实践 / 踩坑**

- **回溯消费拖慢整个集群**：某个消费者从几天前的位点开始重新消费，大量读取不在 Page Cache 中的旧 segment，磁盘 IO 打满，同时把热数据挤出了 Page Cache，导致其他正常消费者也变慢。回溯要限速，或者放到业务低峰进行。
- **消息大小的限制有三层**：Broker 的 `message.max.bytes`、Topic 的 `max.message.bytes`、生产者的 `max.request.size`，消费者一侧还有拉取大小的配置。只改其中一处，问题会换个地方出现。

---

## 四、新特性与框架

### 21-15 共享组（Queues for Kafka）是什么？

> ★★ ｜ 资深 / 架构师 ｜ 中频（新特性）

**考察意图**：是否关注 Kafka 的新特性，能否说清它和传统消费者组的区别。

**30 秒版回答**

- 共享组（Share Group，KIP-932）给 Kafka 加上了"队列"语义：**同一个分区的消息可以被组内多个消费者同时消费**，并行度不再受分区数限制。
- 消息**逐条确认**，每条消息有投递次数；处理失败的消息可以放回去重新投递，超过次数上限后不再投递；4.4 起可以把它们转到死信主题。
- 代价是**不保证顺序**。
- 版本：4.0 抢先体验，4.1 预览，**4.2（2026 年 2 月）官方宣布生产可用**（来源：[Apache Kafka 4.2.0 发布公告](https://kafka.apache.org/blog/2026/02/17/apache-kafka-4.2.0-release-announcement/)）。

**深入剖析**

每条消息在共享组中的状态变化：

```mermaid
stateDiagram-v2
    [*] --> Available
    Available --> Acquired: 被某个消费者获取，投递次数加一
    Acquired --> Acknowledged: ACCEPT 处理成功
    Acquired --> Available: RELEASE 放回，或锁超时
    Acquired --> Archived: REJECT，或放回时已达投递上限
    Acknowledged --> [*]
    Archived --> [*]
```

- 消费者获取消息时，消息被加上一把**有时限的锁**（KIP-932 中默认 30 秒），锁到期还没确认，消息回到可投递状态。
- 投递次数的上限在 KIP-932 中默认是 5 次。
- 处理时间较长时，4.2 新增的 `RENEW` 确认类型可以延长锁的时间。
- 共享组的状态由 Broker 上的共享协调器管理，持久化在内部 Topic `__share_group_state` 中。

和传统消费者组的对比：

| 对比项 | 消费者组 | 共享组 |
| --- | --- | --- |
| 分区分配 | 一个分区同一时刻只分给一个消费者 | 一个分区可以同时被多个消费者消费 |
| 并行度上限 | 分区数 | 不受分区数限制 |
| 顺序 | 分区内有序 | 不保证 |
| 确认方式 | 提交位点（批量、累积） | 逐条确认 |
| 失败重投 | 需要自己 seek 或借助框架 | 内置，带投递次数 |
| 死信 | 需要自己实现 | 4.4 起内置，配在组上 |
| 适合场景 | 事件流、需要按 key 有序的处理 | 任务队列：每条消息独立处理，耗时差异大 |

**死信主题怎么开**（4.4 起，KIP-1191；按[官方文档](https://kafka.apache.org/44/operations/basic-kafka-operations/)整理，本机没有跑）：

```bash
# 前提：share.version 已经升到 2。给共享组指定死信主题，名字默认必须以 dlq. 开头
bin/kafka-configs.sh --bootstrap-server localhost:9092 --alter \
  --entity-type groups --entity-name order-workers \
  --add-config "errors.deadletterqueue.topic.name=dlq.order-workers"
```

- 超过投递次数上限的，和被消费者明确拒绝的，都会进死信；
- **默认只记录原消息的主题、分区、位点，不带内容**。原主题过了保留时间，内容就找不回来了。要留内容，给组加上 `errors.deadletterqueue.copy.record.enable=true`；
- 死信主题默认不会自动创建。自己建的主题，还要给它设 `errors.deadletterqueue.group.enable=true` 才能用。

**追问链**

1. **有了共享组，还需要 RabbitMQ 吗？** 如果已经在用 Kafka，又只需要"多个消费者分摊任务、失败重投"，共享组可以减少引入第二套 MQ。但延迟消息、优先级、灵活的路由规则仍然是 RabbitMQ / RocketMQ 的强项，见[《20 MQ 通用与选型》](20-MQ通用与选型.md)。
2. **共享组能和消费者组同时消费同一个 Topic 吗？** 可以。它们是不同的组，各自维护自己的消费进度，互不影响。

**架构师加分点**

- 新特性落地要看整条链路：Broker 版本、客户端版本、框架支持（Spring Kafka 4.0 中为抢先体验，4.1 配合 Kafka 4.2 转为正式支持，来源：[Spring for Apache Kafka 文档](https://docs.spring.io/spring-kafka/reference/kafka/kafka-queues.html)）、监控指标（4.2 新增了共享分区的积压指标）都要跟上，再决定是否用于核心业务。

---

### 21-16 Spring Kafka 的使用要点

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否在 Spring 项目中正确使用过 Kafka，知道框架默认行为。

**30 秒版回答**

- **并发**：`@KafkaListener` 的 `concurrency` 表示一个应用实例内启动几个消费者线程，每个线程是一个独立的 KafkaConsumer。所有实例的线程总数超过分区数时，多出来的线程会空闲。
- **位点提交**：Spring Kafka 默认关闭客户端的自动提交，由容器负责提交。默认的 `AckMode.BATCH` 在一次 poll 返回的消息**全部处理完之后**才提交，已经是"先处理、后提交"。若监听方法派发任务后立即返回，容器可能提前提交。使用 `MANUAL` 或 `MANUAL_IMMEDIATE` 时，默认按序确认。开启 `asyncAcks` 后允许同一次 poll 内乱序确认，容器仍要等缺口补齐才推进位点。
- **异常处理**：单条记录监听器抛出可重试异常时，默认的 `DefaultErrorHandler` 把位点 seek 回失败的那条消息，**默认最多投递 10 次**（第一次加 9 次重试，没有间隔），用完后记录日志并跳过。生产环境一般配置重试间隔，并在重试耗尽后发到**死信 Topic**。
- **非阻塞重试**：`@RetryableTopic` 把失败的消息转发到专门的重试 Topic 中延迟处理，不阻塞原分区，但会**失去顺序**。

**深入剖析**

以下以非事务的单条记录监听为例，给 `DefaultErrorHandler` 配置死信发布器。

```mermaid
flowchart TD
    A["处理一条记录"] --> B{"处理结果"}
    B -->|成功| F
    B -->|"不可重试，如下例的参数校验失败"| R["交给 Recoverer"]
    B -->|可重试异常| C{"重试次数用完？"}
    C -->|否| D["退避并重新投递失败的记录<br/>该分区后续记录等待"]
    D --> A
    C -->|是| R
    R --> E["DeadLetterPublishingRecoverer<br/>发送到死信 Topic"]
    E -->|"发送确认成功"| F["按容器确认模式推进位点"]
    E -->|"发送失败并抛出异常"| G["恢复失败，保留重投机会"]
```

配置示例（Spring Boot 会把容器中的 `CommonErrorHandler` Bean 自动设置到默认的监听容器工厂上）：

```java
@Configuration
public class KafkaErrorHandlingConfig {

    /** 重试间隔（毫秒） */
    private static final long RETRY_INTERVAL_MS = 1_000L;
    /** 重试次数，不含第一次投递 */
    private static final long MAX_RETRIES = 3L;

    @Bean
    public DefaultErrorHandler kafkaErrorHandler(KafkaTemplate<Object, Object> kafkaTemplate) {
        // 重试耗尽后发送到死信 Topic，默认发到与原消息相同编号的分区
        DeadLetterPublishingRecoverer recoverer = new DeadLetterPublishingRecoverer(kafkaTemplate);
        // 发布失败时让恢复流程报错，避免直接跳过原消息
        recoverer.setFailIfSendResultIsError(true);
        DefaultErrorHandler handler =
                new DefaultErrorHandler(recoverer, new FixedBackOff(RETRY_INTERVAL_MS, MAX_RETRIES));
        // 参数校验类异常重试也不会成功，直接进入死信
        handler.addNotRetryableExceptions(IllegalArgumentException.class);
        return handler;
    }
}
```

**追问链**

1. **消息反序列化失败会怎样？** 如果直接用普通的反序列化器，异常发生在 poll 阶段，监听方法根本拿不到这条消息，容器会反复失败（俗称"毒丸消息"）。用 `ErrorHandlingDeserializer` 包装实际反序列化器后，单条记录监听容器可以把失败交给错误处理器。按上例转入死信时，生产端还要能序列化原始 `byte[]`。批量监听器要检查异常头，定位失败项并抛出 `BatchListenerFailedException`。
2. **重试间隔能不能配得很长？** 阻塞式重试期间这个分区停止前进，要控制相邻两次 `poll` 的间隔，单次阻塞退避加处理耗时过长就可能触发再平衡。需要长时间延迟的重试，用 `@RetryableTopic`。
3. **怎么保证数据库操作和发消息的一致性？** `@Transactional` 同时包含数据库操作和 `KafkaTemplate.send`，并不能让两者原子提交，两个事务中的一个仍可能失败。可靠的做法是本地消息表（Outbox），见[《20 MQ 通用与选型》](20-MQ通用与选型.md)。
4. **`KafkaTemplate.send` 的返回值怎么处理？** 3.0 起返回 `CompletableFuture`。调用处先处理同步异常，例如 [Spring Kafka 4.0.4](https://github.com/spring-projects/spring-kafka/blob/v4.0.4/spring-kafka/src/main/java/org/springframework/kafka/core/KafkaTemplate.java#L846-L875) 检查到底层 Future 已经失败时，会直接抛出异常。拿到返回值后再用 `whenComplete` 等观察异步结果。回调只做轻量处理，重要消息的持久化与补偿见 21-04。

**生产实践 / 踩坑**

- **死信 Topic 的分区数**　尽量为每个源分区保留同编号的死信分区。[Spring Kafka 3.3.10](https://github.com/spring-projects/spring-kafka/blob/v3.3.10/spring-kafka/src/main/java/org/springframework/kafka/listener/DeadLetterPublishingRecoverer.java#L600-L628) 默认校验分区。拿到元数据并确认目标分区不存在时，会交给生产者重新选分区。关闭校验或获取元数据失败时，保留的无效分区号可能导致发送失败。
- 普通消费者组按分区分配。若实例数乘以 `concurrency` 超过可分配的分区数，就会有消费线程空闲。再平衡后空闲的未必都是新实例。

---

### 21-17 Kafka 4.x 有哪些重要变化？

> ★★ ｜ 架构师 ｜ 中频

**考察意图**：是否了解近期版本演进，能否评估升级影响。

**30 秒版回答**

| 版本 | 时间 | 重要变化 |
| --- | --- | --- |
| 4.0 | 2025 年 3 月 | 只支持 KRaft，移除 ZooKeeper；新的消费者组协议（KIP-848）正式发布，客户端需设置 `group.protocol=consumer` 启用；共享组抢先体验；客户端和 Kafka Streams 要求 Java 11，Broker、Connect 和工具要求 Java 17；移除 v0 / v1 消息格式（KIP-724）；移除旧的协议版本（KIP-896），**2.1 以前的客户端无法连接**；生产者 `linger.ms` 默认值从 0 改为 5 毫秒（KIP-1030） |
| 4.1 | 2025 年 9 月 | 共享组进入预览；ELR 在新建的集群上默认开启（KIP-966，见 21-03）；Kafka Streams 的新再平衡协议抢先体验（KIP-1071） |
| 4.2 | 2026 年 2 月 | 共享组生产可用，新增 `RENEW` 确认类型和共享分区的积压指标；Kafka Streams 的新再平衡协议核心功能生产可用 |
| 4.3 | 2026 年 5 月 | 共享组的投递次数上限等可以按组配置（KIP-1240）；`group.coordinator.rebalance.protocols` 弃用，5.0 移除（KIP-1237） |
| 4.4 | 2026 年 10 月 | 共享组支持**死信主题**（KIP-1191，需要把 `share.version` 升到 2） |

消费者再平衡协议的时间线（[官方文档](https://kafka.apache.org/44/operations/consumer-rebalance-protocol/)写的是预期）：4.x 的客户端默认仍是旧协议；5.0 起 `KafkaConsumer` 默认用新协议；6.0 起 `KafkaConsumer` 只支持新协议。

来源：[Kafka 4.0.0 发布公告](https://kafka.apache.org/blog/2025/03/18/apache-kafka-4.0.0-release-announcement/)、[Kafka 4.0.0 Release Notes](https://mirrors.huaweicloud.com/repository/apache/kafka/4.0.0/RELEASE_NOTES.html)、[Kafka 4.2.0 发布公告](https://kafka.apache.org/blog/2026/02/17/apache-kafka-4.2.0-release-announcement/)。

**深入剖析**

从 3.x 升级到 4.x 的检查清单：

```mermaid
flowchart TD
    A["是否还在用 ZooKeeper 模式？"] -->|是| B["先在 3.x 完成 KRaft 迁移<br/>推荐 3.9"]
    A -->|否| C["检查客户端版本"]
    B --> C
    C --> D["所有客户端至少 2.1<br/>包括非 Java 客户端"]
    D --> E["检查运行环境<br/>Broker 需要 Java 17"]
    E --> F["检查默认值变化<br/>例如 linger.ms 变为 5 毫秒"]
    F --> G["检查依赖 ZooKeeper 的<br/>外围工具和脚本"]
    G --> H["在演练环境升级并压测"]
```

**追问链**

1. **升级到 4.0 后消费者组会自动使用新的再平衡协议吗？** 不会。Broker 端默认支持，但客户端默认仍是旧协议，需要逐个应用设置 `group.protocol=consumer`。同一个组可以从旧协议在线切换到新协议。
2. **`linger.ms` 改成 5 毫秒有什么影响？** 生产者会多等最多 5 毫秒来攒批，吞吐和压缩效果通常更好，但对延迟极其敏感的场景，要评估是否显式改回 0。

**架构师加分点**

- 4.0 是一次"清理技术债"的大版本，最大的风险不在 Broker 本身，而在**周边**：老旧客户端（尤其是其他语言的客户端和第三方组件中内嵌的客户端）、依赖 ZooKeeper 的工具、Java 运行环境。升级前先盘点这些依赖，比研究新特性更重要。
