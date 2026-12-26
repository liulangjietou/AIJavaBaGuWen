# 12 · Spring Cloud

> 适用岗位：Java 资深开发 / 架构师
> 版本基线：Spring Cloud 2025.1（对应 Spring Boot 4.0 / 4.1，已核对本机仓库中 `spring-cloud-dependencies` 2025.1.2 管理的 Commons、Gateway、OpenFeign 等组件均为 5.0.2），最新的 2026.0 对应 Boot 4.2；Spring Cloud Alibaba + Nacos 2.x / 3.x
> 事实核对：标「已核对」的结论来自本机 Maven 仓库中的 Spring Cloud 依赖管理文件、Spring Cloud LoadBalancer 4.1.4 和 Nacos 客户端 3.0.2（`javap` 与实际运行）；Nacos 3.x 的版本信息查阅了官方发布记录，附有链接；12-08 的限流数据是把 Gateway 5.0.2 自带的 Lua 脚本放到 Redis 7.2.5 上实测的
> 相关分类：[《05 Spring》](../02-框架与容器/05-Spring.md)、[《09 分布式理论》](09-分布式理论.md)、[《11 微服务》](11-微服务.md)、[《13 配置中心》](13-配置中心.md)、[《26 高可用》](../06-三高与架构/26-高可用.md)、[《32 日志与可观测性》](../07-工程实践与稳定性/32-日志与可观测性.md)

## 题目索引

| 编号 | 题目 | 难度 | 层级 |
| --- | --- | --- | --- |
| [12-01](#12-01-spring-cloud-有哪些组件近几年有什么变化) | Spring Cloud 有哪些组件？近几年有什么变化？ | ★★ | 资深 |
| [12-02](#12-02-nacos-注册中心的原理) | Nacos 注册中心的原理 | ★★★ | 资深 |
| [12-03](#12-03-nacoseurekaconsulzookeeper-做注册中心怎么选) | Nacos、Eureka、Consul、ZooKeeper 做注册中心怎么选？ | ★★ | 资深 / 架构师 |
| [12-16](#12-16-eureka-心跳大面积中断为什么还能查到实例怎么判断地址旧在哪一层) | Eureka 心跳大面积中断，为什么还能查到实例？怎么判断地址旧在哪一层？ | ★★★ | 资深 / 架构师 |
| [12-04](#12-04-spring-cloud-loadbalancer-的原理) | Spring Cloud LoadBalancer 的原理 | ★★ | 资深 |
| [12-05](#12-05-服务下线后为什么调用方还会调到它) | 服务下线后，为什么调用方还会调到它？ | ★★★ | 资深 |
| [12-06](#12-06-openfeign-的原理与常见问题) | OpenFeign 的原理与常见问题 | ★★★ | 资深 |
| [12-07](#12-07-spring-cloud-gateway-的工作原理) | Spring Cloud Gateway 的工作原理 | ★★★ | 资深 |
| [12-08](#12-08-网关的常见问题与限流实现) | 网关的常见问题与限流实现 | ★★★ | 资深 / 架构师 |
| [12-09](#12-09-熔断器的原理状态机与滑动窗口) | 熔断器的原理（状态机与滑动窗口） | ★★★ | 资深 |
| [12-10](#12-10-sentinel-的工作原理) | Sentinel 的工作原理 | ★★★ | 资深 |
| [12-11](#12-11-配置动态刷新的原理refreshscope-有什么坑) | 配置动态刷新的原理；@RefreshScope 有什么坑？ | ★★★ | 资深 |
| [12-12](#12-12-spring-boot-调用下游后-traceid-变了怎么定位断点) | Spring Boot 调用下游后 traceId 变了，怎么定位断点？ | ★★ | 资深 |
| [12-13](#12-13-微服务调用中如何传递上下文) | 微服务调用中如何传递上下文？ | ★★ | 资深 |
| [12-14](#12-14-spring-cloud-中如何集成-seata) | Spring Cloud 中如何集成 Seata？ | ★★ | 资深 |
| [12-15](#12-15-在-kubernetes-上还需要-spring-cloud-吗) | 在 Kubernetes 上，还需要 Spring Cloud 吗？ | ★★★ | 架构师 |

## 知识地图

```mermaid
flowchart LR
    ROOT["Spring Cloud"] --> REG["注册与发现<br/>Nacos · 选型"]
    ROOT --> CALL["服务调用<br/>LoadBalancer · OpenFeign · HTTP 接口客户端"]
    ROOT --> GW["网关<br/>Spring Cloud Gateway"]
    ROOT --> RES["容错<br/>熔断器状态机 · Sentinel · Resilience4j"]
    ROOT --> CFG["配置<br/>动态刷新"]
    ROOT --> OBS["可观测与上下文<br/>链路追踪 · 上下文透传 · Seata"]
    ROOT --> K8S["与 Kubernetes 的关系"]
```

---

## 一、全景

### 12-01 Spring Cloud 有哪些组件？近几年有什么变化？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：知识是否停留在 Netflix 全家桶时代。

**30 秒版回答**

- Spring Cloud 是一套**抽象 + 多种实现**：Spring Cloud Commons 定义了服务发现、负载均衡、熔断等接口，不同的子项目提供具体实现。
- 主流组件（2026 年）：

| 能力 | 当前主流 | 已退场（Netflix 时代） |
| --- | --- | --- |
| 注册与发现 | Nacos、Consul、Eureka、Kubernetes | — |
| 负载均衡 | **Spring Cloud LoadBalancer** | Ribbon |
| 声明式调用 | OpenFeign、Spring 的 HTTP 接口客户端（`@HttpExchange`） | — |
| 网关 | **Spring Cloud Gateway** | Zuul 1 |
| 熔断与限流 | Spring Cloud CircuitBreaker（Resilience4j）、Sentinel | Hystrix |
| 配置 | Nacos Config、Spring Cloud Config、Apollo | Archaius |
| 链路追踪 | **Micrometer Tracing + OpenTelemetry** | Sleuth、Zipkin 客户端 |

- 几个值得关注的变化：
  - Hystrix、Ribbon、Zuul 等 Netflix 组件在 Spring Cloud 2020.0 中被移除；
  - Spring Boot 3 起，Sleuth 被 Micrometer Tracing 取代；
  - Spring Cloud OpenFeign 已进入"功能完成"状态，只做维护，官方建议新代码考虑 Spring Framework 自带的 HTTP 接口客户端；
  - Spring Cloud Gateway 拆分为基于 WebFlux 和基于 Web MVC 的两种实现，Starter 也改了名（已核对本机仓库中 2025.1 对应的是 `spring-cloud-starter-gateway-server-webflux` 5.0.2）。
- 版本对应：Spring Cloud 2026.0（2026 年 11 月发布，[发布说明](https://github.com/spring-cloud/spring-cloud-release/wiki/Spring-Cloud-2026.0-Release-Notes)）对应 Spring Boot 4.2；2025.1 对应 Boot 4.0，2025.1.2 起也支持 4.1；2025.0 对应 Boot 3.5，2024.0 对应 Boot 3.4。**版本不匹配是启动失败最常见的原因之一**，应当通过 `spring-cloud-dependencies` BOM 统一管理。

**追问　Spring Cloud、Dubbo、Zuul 和 Nginx 应该放在同一层比较吗？**

Spring Cloud 组合了发现、配置、调用和网关等能力。Dubbo 的核心是服务调用与治理，Java 接口契约、协议和跨语言要求可参照 <a href="10-RPC与Dubbo.md#10-17-dubbogrpcopenfeign-怎么选">10-17</a>。旧 Zuul 1 主要用 Servlet 过滤器做应用网关，Spring Cloud Gateway 提供路由、断言与过滤器，选型还要区分 WebFlux 和 MVC 变体。Nginx 常在入口做反向代理和负载均衡，可以与应用网关串联。每多一层都要解释它承担的职责，并统一超时预算。

**追问　升级到 Spring Framework 6，哪些组件一定要换？Eureka 也被移除了吗？**

从实际的 Boot 版本和 Cloud 发布列车查起。以 [Spring Cloud 2022.0.0 的升级公告](https://spring.io/blog/2022/12/16/spring-cloud-2022-0-0-codename-kilburn-has-been-released/)为例，这一代基于 Framework 6、Boot 3 和 Java 17，涉及 Jakarta EE 迁移。公告同时列出 Eureka 2.0.0。对应的 [Spring Cloud Netflix 4.0.4 手册](https://docs.spring.io/spring-cloud-netflix/docs/4.0.4/reference/html/)仍提供 Eureka 客户端和服务端的 starter。因此从 Boot 3 推出必须更换注册中心，前提就不成立。

实际迁移时先检查依赖树和旧的 `javax.servlet` 引用，再分别验证注册续约、实例选址、超时降级和链路追踪。旧 Ribbon、Zuul 1、Hystrix 的 Spring Cloud 集成更早就已退出发布列车。若目标版本仍支持正在使用的注册组件，不必把业务升级和注册中心切换绑成一次发布。

---

## 二、注册与调用

### 12-02 Nacos 注册中心的原理

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否讲清临时实例与持久化实例、1.x 与 2.x 的通信模型差异，以及 AP/CP 的分工。

**30 秒版回答**

- 两类实例：
  - **临时实例**（默认，`ephemeral = true`）：数据只存在服务端内存中，健康状态由**客户端**维持；集群之间用自研的 **Distro 协议**（AP）同步，每个节点负责一部分数据，异步复制给其他节点；
  - **持久化实例**：数据持久化，健康状态由**服务端主动探测**；集群之间用 **Raft**（基于 JRaft，CP）保证一致。
- 健康检查机制在 1.x 和 2.x 中不同：
  - **Nacos 1.x**：HTTP 短连接 + 客户端定时心跳。心跳间隔 5 秒，15 秒没有心跳标记为不健康，30 秒没有心跳则删除（实测 Nacos 客户端 3.0.2 中的常量 `DEFAULT_HEART_BEAT_INTERVAL = 5000`、`DEFAULT_HEART_BEAT_TIMEOUT = 15000`、`DEFAULT_IP_DELETE_TIMEOUT = 30000`）；
  - **Nacos 2.x 起**：客户端与服务端建立 **gRPC 长连接**，临时实例**与连接绑定**，连接断开即注销实例，不再依赖定时心跳；服务端也通过长连接主动**推送**服务变更。gRPC 端口默认是 HTTP 端口加 **1000**（例如 8848 对应 9848），集群之间的通信端口是加 1001（实测客户端常量 `SDK_GRPC_PORT_DEFAULT_OFFSET = 1000`、`CLUSTER_GRPC_PORT_DEFAULT_OFFSET = 1001`）。部署时要放通这些端口。
- 客户端会把服务列表缓存在内存和本地文件中，注册中心短暂不可用时，已有的服务列表仍然可以使用。
- **Nacos 3.x**：3.0（2025 年 4 月发布）服务端要求 JDK 17，新增了 Admin API，并增加了面向 AI 场景的 MCP 注册中心能力；3.1 起又加入了 Agent（A2A）注册能力。从 2.x 升级时，官方建议先升级到较早的 3.x 版本再继续升级（来源：[Nacos 3.0.0 发布记录](https://newreleases.io/project/github/alibaba/nacos/release/3.0.0)、[Nacos 3.0.1 发布记录](https://newreleases.io/project/github/alibaba/nacos/release/3.0.1)、[Nacos 3.1.1 发布博客](https://nacos.io/blog/release-311-and-252/)、[Nacos 3.3.0 发布记录](https://newreleases.io/project/github/alibaba/nacos/release/3.3.0)）。

**深入剖析**

```mermaid
sequenceDiagram
    participant P as 服务提供者
    participant N as Nacos 节点 A
    participant N2 as Nacos 节点 B
    participant C as 服务消费者
    P->>N: 建立 gRPC 长连接，注册临时实例
    N->>N2: Distro 协议异步同步（AP）
    C->>N2: 建立长连接，订阅服务
    N2-->>C: 推送实例列表，客户端本地缓存
    Note over P,N: 提供者进程退出，连接断开
    N->>N: 连接断开，注销该实例
    N->>N2: 同步实例变更
    N2-->>C: 推送新的实例列表
```

**追问链**

1. **临时实例和持久化实例怎么选？**
   普通的微服务实例用临时实例：实例的生命周期跟随进程，进程没了就应该消失。数据库、中间件这类不会主动注册的服务，由运维登记为持久化实例，由服务端探测健康状态。

**追问　Nacos 可以同时支持 AP 和 CP，网络分区时所有请求都会成功吗？**

先看这次操作改的是哪类数据。按 [Nacos 的 Distro 设计说明](https://nacos.io/blog/article-nacos-distro-mechanism/)，临时实例可按责任节点维护并异步传播，持久化实例用基于 Raft 的机制协调更新。它们对应不同数据的处理方式，不能理解为同一次写入既保证所有分区都能成功，又能让所有节点立刻看到同一结果。

以三节点发生一对二分区为例。持久化实例的变更需要多数派，单节点一侧不能独立确认成功。临时实例的列表则可能在不同节点上短时不一致，调用方还可能使用本地旧地址。长连接异常也要经历断开检测、清理和通知传播，不能把客户端断网时刻当成所有消费者停止选它的时刻。配置内容的持久化与刷新另见 13-03。

---

### 12-03 Nacos、Eureka、Consul、ZooKeeper 做注册中心怎么选？

> ★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：能否从 CAP、功能和生态出发比较。

**30 秒版回答**

| 维度 | Nacos | Eureka | Consul | ZooKeeper |
| --- | --- | --- | --- | --- |
| 一致性 | 临时实例 AP，持久化实例 CP | AP | CP（Raft） | CP（ZAB） |
| 健康检查 | 长连接（2.x）/ 服务端探测 | 客户端心跳 | 服务端多种探测（HTTP、TCP、脚本） | 会话 + 临时节点 |
| 变更通知 | 服务端推送 | 客户端定时拉取（有延迟） | 阻塞查询（长轮询） | Watcher |
| 配置中心 | 有 | 无 | 有（KV） | 可以做，但很原始 |
| 多数据中心 | 支持 | 有限 | 原生支持 | 弱 |
| 生态 | Spring Cloud Alibaba、Dubbo | Spring Cloud Netflix | HashiCorp 生态 | Dubbo、Kafka（旧版）、Hadoop |

- **注册中心更适合 AP**：服务发现的数据短暂不一致（多一个或少一个实例）可以通过客户端重试、熔断来容忍；但注册中心因为分区而**拒绝服务**，会导致新实例无法注册、调用方拿不到地址，影响更大。所以 ZooKeeper 这种 CP 系统做大规模服务发现并不理想。
- 国内 Java 技术栈中，Nacos 同时提供注册和配置，社区活跃，是最常见的选择。

**追问　Eureka 和 ZooKeeper 都能发现服务，断网时怎么比较？**

把故障拆开看。提供者到注册中心的链路中断，业务请求仍可能通。Eureka 的续约和过期剔除受自我保护影响，消费者还会定期更新本地列表。ZooKeeper 临时节点在会话过期后删除，短暂断连不等于会话已经结束。若多数投票节点无法互通，新的注册写入还会受到影响。

选型时分别测正常下线、客户端短时断连和服务端集群分区。记录新地址多久能被选中、故障地址最后一次被选中的时间、注册恢复后怎样完整校正列表。只比较 AP 和 CP 两个标签，看不出这三种故障下调用方实际承受的影响。参见 12-16、14-07 和 14-12。

---

### 12-16 Eureka 心跳大面积中断，为什么还能查到实例？怎么判断地址旧在哪一层？

> ★★★ ｜ 资深 / 架构师

**考察意图**　能否拆开续约、服务端响应缓存、客户端拉取和本地选址，避免把一次错误调用全归到注册中心。

**30 秒版回答**

Eureka 的租约过期要等服务端剔除，续约量显著下降时，自我保护还可能限制过期剔除，避免网络分区时成批误删健康节点。调用端通常从本地注册表选址，即使服务端已经删除实例，旧地址也可能滞留在响应缓存或客户端缓存里。

**深入剖析**

沿同一个 instanceId 和时间点排查。

| 观察点 | 要验证的证据 |
| --- | --- |
| 实例 | 是正常注销、心跳超时，还是进程活着但业务探针失败 |
| Eureka Server | 分节点看租约、续约率、保护状态和复制进度，区分主动注销与被动过期 |
| 注册表响应 | 常见实现缓存已编码的注册表响应。按配置还可能有周期刷新的只读层，比较应用列表和实际拉取结果 |
| 调用端 | 核对上次成功拉取时间、增量合并与全量校正、负载均衡器缓存以及连接复用 |

[Netflix 的自我保护说明](https://github.com/Netflix/eureka/wiki/Understanding-Eureka-Peer-to-Peer-Communication)与 [Spring Cloud Netflix](https://docs.spring.io/spring-cloud-netflix/reference/spring-cloud-netflix.html) 描述了不同层次。升级到 Boot 3 本身推不出 Eureka 已被移除，判断时要看 Spring Cloud 发布列车和实际依赖。

**追问链**

1. **保护打开时就一定调用失败吗？** 不会。网络隔离可能只影响续约，业务链路仍然可用。调用端要有超时、实例摘除和有限重试，不能通过关闭保护来掩盖分区。
2. **怎么估算旧地址存活时间？** 按实测注销或过期起点、剔除时刻、服务端响应变化、客户端刷新和最后一次选中分别打点。不同刷新周期可重叠，保护和拉取失败还可能延长窗口，不能把几个默认秒数当成固定上界。

**追问　实例已经主动注销，为什么拉取完整注册表时还在？**

自我保护影响过期剔除。已经确认注销生效时，要继续检查注册表响应的缓存。以 Netflix Eureka 的 [ResponseCacheImpl](https://github.com/Netflix/eureka/blob/master/eureka-core/src/main/java/com/netflix/eureka/registry/ResponseCacheImpl.java) 为例，`readWriteCacheMap` 缓存按查询条件生成的响应，开启只读层后，`readOnlyCacheMap` 可直接返回已缓存的内容。注册信息变化触发相关读写缓存失效时，只读层仍可能等下一轮刷新才更新。

按同一服务、同一个服务端节点，分别观察注册记录、客户端实际收到的注册表、合并后的本地实例列表和最终选址。若实际收到的列表已经没有旧实例，就不要再反复调整服务端心跳参数，继续查本地缓存和已有连接。若不同服务端节点返回不同结果，要先核实节点间复制进度。

---

### 12-04 Spring Cloud LoadBalancer 的原理

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否了解它如何获取实例列表、如何选择实例，以及实例缓存。

**30 秒版回答**

- 核心接口：
  - `ServiceInstanceListSupplier`：提供实例列表，通常从 `DiscoveryClient`（Nacos 等）获取，可以层层包装：缓存、健康检查过滤、按区域过滤、同一实例优先（会话保持）等；
  - `ReactorServiceInstanceLoadBalancer`：从列表中选出一个实例。默认是 `RoundRobinLoadBalancer`（轮询），也提供 `RandomLoadBalancer`。
- 使用方式：`@LoadBalanced` 修饰的 `RestClient.Builder` / `WebClient.Builder`，或者 OpenFeign，会在发起请求前把 `http://服务名/...` 中的服务名替换为选中的实例地址。
- **实例列表缓存**：[自动配置](https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/loadbalancer.html)在 4.1.4 中启用缓存且没有自定义管理器时，需要同时有 Caffeine 和 `spring-context-support` 里的 `CaffeineCacheManager` 才能走 Caffeine 分支。未满足该条件且有 `ConcurrentMapWithTimedEviction` 时使用默认实现。默认 TTL 是 35 秒，容量参数 256 表示初始容量。这个缓存是"服务下线后仍被调用"的原因之一，见 12-05。
- 每个服务（客户端名称）有独立的子上下文，可以为不同的下游服务配置不同的负载均衡策略。

**追问　旧项目的 Ribbon 怎么选实例？把规则搬到新客户端有哪些坑？**

在 [Spring Cloud Netflix 2.2.10](https://docs.spring.io/spring-cloud-netflix/docs/2.2.10.RELEASE/reference/html/) 中，`ServerList` 提供候选服务，`ServerListFilter` 可以先做区域等过滤，`IRule` 决定最终选哪个。该版本列出的默认规则是 `ZoneAvoidanceRule`，不能把所有旧系统都当成简单轮询。若经过 Nginx 做上游负载均衡，客户端先连代理，由代理再选后端。排查偏流时先确定是哪一层选了目标。

迁移到 Spring Cloud LoadBalancer 后，可用 `@LoadBalancerClient` 限定目标服务，在对应配置中提供 `RandomLoadBalancer`。不要让主应用把这个配置扫描成全局默认。先用固定候选集验证选址分布，再测空列表、摘除和恢复，确认其他服务仍使用原策略。还要核对下面两个问题。

1. **为什么三个实例只选中两个？** 先记录列表提供者实际交给选择器的候选集。若区域和健康过滤后只剩两个，改随机或轮询也不会选到第三个。各个调用方独立轮询，不能据此保证短时间内全局完全均匀。
2. **一个服务最多缓存 256 个实例吗？** 本机核对 4.1.4 字节码，`CaffeineBasedLoadBalancerCacheManager` 把容量参数传给 `initialCapacity`。缓存项是按服务名查找的实例列表，不能由初始容量推导出列表长度上限。发现客户端自身已缓存时，额外一层缓存还可能延迟摘除。

---

### 12-05 服务下线后，为什么调用方还会调到它？

> ★★★ ｜ 资深 ｜ 高频（发布期间报错的常见原因）

**考察意图**：能否把注册中心、客户端缓存和负载均衡缓存串起来分析。

**30 秒版回答**

一个实例下线后，调用方要经过**多层延迟**才会停止调用它：

1. 提供者进程**没有主动注销**就退出（被强杀），注册中心要等到连接断开或心跳超时才能发现；
2. 注册中心把变更推送给调用方需要时间；
3. 调用方的 **Nacos 客户端缓存**更新后，若 Spring Cloud LoadBalancer 还缓存了旧列表，可能继续选中旧地址；
4. 已经建立的连接、正在进行的请求。

解决方法：

- 提供者**优雅下线**：先主动从注册中心注销，再等待一段时间（覆盖推送和缓存刷新的时间），然后才停止 Web 服务器。在 Kubernetes 中通过 preStop 实现，见[《03 Java 并发》](../01-Java核心/03-Java并发.md)03-14；
- 调小 LoadBalancer 的缓存时间，或者在收到注册中心推送时主动刷新缓存（部分集成方案支持）；
- 调用方对**幂等**请求开启失败重试（切换到另一个实例），对连接失败快速重试；
- 新实例上线时配合就绪探针和预热，避免另一个方向的问题（实例注册了但还没准备好）。

**深入剖析**

```mermaid
flowchart TD
    A["提供者下线"] -->|"① 主动注销或连接断开"| B["Nacos 服务端"]
    B -->|"② 推送变更"| C["调用方的 Nacos 客户端缓存"]
    C -->|"③ 若启用第二层缓存<br/>等待失效或主动刷新"| D["LoadBalancer 实例列表"]
    D -->|"④ 不再选中该实例"| E["调用恢复正常"]
```

---

### 12-06 OpenFeign 的原理与常见问题

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：是否了解 Feign 的代理机制，是否踩过超时、重试、首次调用慢等问题。

**30 秒版回答**

- 原理：
  1. `@EnableFeignClients` 扫描带 `@FeignClient` 的接口，为每个接口注册一个 `FeignClientFactoryBean`；
  2. 创建 Bean 时，Feign 用 **JDK 动态代理**生成接口实现；`Contract` 解析接口方法上的 Spring MVC 注解（`@GetMapping`、`@RequestParam`），生成请求模板；
  3. 调用时按模板绑定参数、编码请求体，再由 `RequestInterceptor` 补充请求头等信息。按服务名调用且启用了 LoadBalancer 时还需要选实例，显式指定目标 URL 时可直接请求。底层 HTTP 客户端发送后，通常由 `Decoder` 解码成功响应，错误响应交给 `ErrorDecoder`。
- 常见问题：
  - **超时**：分别配置连接超时和读超时（`spring.cloud.openfeign.client.config.<服务名>.read-timeout`），不要依赖默认值；
  - **重试**：[Spring Cloud OpenFeign](https://docs.spring.io/spring-cloud-openfeign/reference/spring-cloud-openfeign.html) 默认提供 `Retryer.NEVER_RETRY`；如果自己开启了重试，非幂等的写接口同样有重复执行的风险；
  - **连接等待**：核对实际客户端、连接复用率和并发上限。若使用连接池，还要查每个目标的池容量及等待时间；
  - **第一次调用很慢**：分开测客户端初始化、LoadBalancer 子上下文首次加载和首次建连；
  - **服务端返回的错误被吞掉或包装成难以理解的异常**：自定义 ErrorDecoder，把下游的错误码转换成本地的业务异常。
- 新项目可以考虑 Spring Framework 的 **HTTP 接口客户端**（`@HttpExchange` + `RestClient`），它是 Spring 官方的声明式客户端，OpenFeign 已进入只维护的状态。

**深入剖析**

```java
// 同样的声明式写法，使用 Spring 官方的 HTTP 接口客户端（Spring 6+）
@HttpExchange("/api/stock")
public interface StockClient {
    @GetExchange("/{skuId}")
    StockDTO query(@PathVariable long skuId);
}

@Configuration
public class ClientConfig {
    @Bean
    public StockClient stockClient(RestClient.Builder loadBalancedBuilder) {
        RestClient restClient = loadBalancedBuilder.baseUrl("http://stock-service").build();
        return HttpServiceProxyFactory.builderFor(RestClientAdapter.create(restClient))
                .build()
                .createClient(StockClient.class);
    }
}
```

（`loadBalancedBuilder` 是带 `@LoadBalanced` 注解定义的 `RestClient.Builder` Bean，请求中的服务名会被 LoadBalancer 解析为实例地址。）

**追问链**

1. **Feign 接口和服务端的 Controller 共用一个接口定义好不好？**
   能减少重复代码，但会把服务端和客户端绑定在同一个 jar 包上，接口的任何改动都要求双方一起升级，还会把服务端的依赖带给客户端。较好的做法是只共享一个轻量的 API 模块（DTO 和接口），并严格遵守向后兼容的规则，见[《11 微服务》](11-微服务.md)11-14。

**追问　Feign、OpenFeign、RestTemplate 各是什么关系？**

Feign 最初来自 Netflix，OpenFeign 是后续维护的项目，Spring Cloud OpenFeign 再提供依赖注入、注解契约和负载均衡等整合。RestTemplate 由调用方显式组织 URL、方法和响应类型，Feign 则从声明式接口生成请求。当 URL 固定到主机时，不要再假设一定按服务名选址。

**追问　读超时报错，为什么错误解码器没日志？**

收到非成功 HTTP 响应时通常走 ErrorDecoder，网络异常可能根本没拿到响应。按客户端接口开启 DEBUG 并设置 Feign 日志级别，分别记录连接、响应、异常类型和实际尝试次数，避免记录令牌与正文。Spring Cloud 的默认 Retryer 与原生 Feign 不同，底层客户端和网关也可能重试。参见 [OpenFeign 参考](https://docs.spring.io/spring-cloud-openfeign/reference/spring-cloud-openfeign.html)。

**追问　怎样判断请求经过了哪一层选址和重试？**

先看 [Spring Cloud OpenFeign 的配置规则](https://docs.spring.io/spring-cloud-openfeign/reference/spring-cloud-openfeign.html)。例如库存客户端名为 `stock`，检查它的注解、实际生效的配置和客户端实现。

| 现场证据 | 怎样解释 |
| --- | --- |
| `@FeignClient` 明确指定 URL | 按注解地址调用，即使配置里另写了 URL，也不能假定会按服务名选实例 |
| 注解没写 URL，配置给了 URL | 仍以配置地址为目标。这个地址背后的代理可能还有独立的负载均衡 |
| 两处都没有 URL | 以服务名为目标，需要加载对应的 LoadBalancer 支持并提供实例列表 |
| 同一业务号出现三条下游请求 | 逐层核对 Feign 的 `Retryer`、负载均衡重试、底层传输、网关和上游重发。Spring Cloud 默认提供 `Retryer.NEVER_RETRY`，只约束 Feign 自身这一层 |

若要给只读查询开启重试，在该客户端的配置中提供受限的 `Retryer`，核对哪些异常会被判定为可重试，并限制总时长和尝试次数。普通 4xx 业务拒绝不应靠重试消除。测试时分别模拟业务拒绝、建立连接失败和响应超时，核实落到提供方的真实次数。写请求若缺少幂等保证，不因一次读超时就再次发起。

**追问　Feign 首次请求慢，加长读超时就能解决吗？**

先区分首个服务、首个实例和每个空闲周期后的首个请求。记录客户端构造、负载均衡子上下文初始化、首次获取地址、DNS、TCP 与 TLS、响应首字节及解码耗时。若耗时主要出现在请求发出之前，增加读取超时帮助不大。按服务预加载 LoadBalancer 上下文后仍要单独验证首连和业务预热。不能假设所有版本的 Feign 初始化都推迟到第一次调用。

**连接复用的边界**　按 JDK 25 的 [HttpURLConnection 文档](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/net/HttpURLConnection.html)，一次请求使用一个对象，底层网络连接可以复用。本机 OpenJDK 25 向同一回环 HTTP 服务连续发送三次请求，每次新建对象并读完、关闭响应流。默认设置下服务端只看到一个客户端源端口，关闭 `http.keepAlive` 后看到三个。这个实验只验证 JDK 客户端，具体项目还要查 Feign 实际使用的传输实现。

**追问　如何只给这个客户端开排查日志？**

对接口全限定类名设置日志级别 `DEBUG`，再按客户端设置 `spring.cloud.openfeign.client.config.stock.loggerLevel=basic`。BASIC 包含请求方法、URL、响应状态和执行时间，URL 的查询参数也可能含敏感信息。按实际需要脱敏并限时启用。连接和读超时可分别配置 `connectTimeout`、`readTimeout`，还要确认底层连接池等待和外层调用截止时间。

[项目状态说明](https://docs.spring.io/spring-cloud-openfeign/reference/index.html)把 Spring Cloud OpenFeign 定义为功能完成。评估迁移到 HTTP 接口客户端时，可以选一个读接口，逐项对比路径参数、错误映射、认证、选址、超时和日志，再决定是否替换。

---

## 三、网关

### 12-07 Spring Cloud Gateway 的工作原理

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否讲清路由、断言、过滤器三个核心概念和请求处理流程。

**30 秒版回答**

- 三个核心概念：
  - **路由**（Route）：由 ID、目标地址（`lb://服务名` 表示经过负载均衡）、一组断言和一组过滤器组成；
  - **断言**（Predicate）：判断请求是否匹配这个路由，例如 `Path=/order/**`、`Header=X-Gray, true`、`Weight=group1, 90`；
  - **过滤器**（Filter）：对请求和响应进行处理，分为只作用于某个路由的 `GatewayFilter` 和作用于所有路由的 `GlobalFilter`。
- 处理流程（WebFlux 版本）：
  1. `RoutePredicateHandlerMapping` 遍历路由，用断言找到第一个匹配的路由；
  2. `FilteringWebHandler` 把这个路由的过滤器和全局过滤器合并、按 order 排序，组成过滤器链；
  3. 过滤器的"前置"部分依次执行（鉴权、改写路径、加请求头、限流）；
  4. 负载均衡过滤器把 `lb://` 解析为具体实例，`NettyRoutingFilter` 用 Reactor Netty 的 HTTP 客户端转发请求；
  5. 响应返回后，过滤器的"后置"部分按相反顺序执行。
- 两种实现：基于 **WebFlux** 的版本（Reactor Netty，非阻塞，适合高并发的网关）；基于 **Web MVC** 的版本（Servlet，同步阻塞，配合虚拟线程使用，更容易与现有的 MVC 代码和过滤器集成）。

**深入剖析**

```mermaid
flowchart TD
    REQ["请求"] --> HM["RoutePredicateHandlerMapping<br/>用断言匹配路由"]
    HM --> FWH["FilteringWebHandler<br/>合并路由过滤器与全局过滤器，排序"]
    FWH --> PRE["前置过滤：鉴权 · 限流 · 改写路径 · 加请求头"]
    PRE --> LB["负载均衡：lb:// 解析为实例"]
    LB --> ROUTE["NettyRoutingFilter<br/>转发到后端服务"]
    ROUTE --> POST["后置过滤：修改响应 · 记录日志"]
    POST --> RESP["响应"]
```

```yaml
spring:
  cloud:
    gateway:
      server:
        webflux:
          routes:
            - id: order
              uri: lb://order-service
              predicates:
                - Path=/api/order/**
              filters:
                - StripPrefix=1
                - name: RequestRateLimiter
                  args:
                    redis-rate-limiter.replenishRate: 100     # 每秒补充 100 个令牌
                    redis-rate-limiter.burstCapacity: 200     # 桶容量，允许的突发流量
                    key-resolver: "#{@userKeyResolver}"       # 按用户维度限流
```

（配置前缀因版本而异：较早的版本是 `spring.cloud.gateway.routes`，新版本按实现分为 `spring.cloud.gateway.server.webflux` 等前缀。以使用版本的官方文档为准。）

**追问　老系统用 Zuul 1 转发订单查询，换 Spring Cloud Gateway 时只要搬路由吗？**

先按请求顺序梳理 [Zuul 1 的过滤器](https://docs.spring.io/spring-cloud-netflix/docs/2.2.10.RELEASE/reference/html/)。前置过滤器准备请求和路由信息，路由过滤器把请求送到下游，后置过滤器处理返回，出错时还有错误处理路径。若使用服务 ID，旧集成可能通过 `RibbonRoutingFilter` 选实例，写死目标 URL 时路径会不同。

迁移时把路径匹配放到 Gateway 路由断言，把鉴权、路径改写和响应处理放进相应过滤器。先用同一组请求对照实际转发的路径、身份信息、状态码及超时结果，再验证多个过滤器的执行顺序。选 WebFlux 实现时还要检查旧过滤器中的阻塞数据库查询或同步远程调用，避免占住事件循环。

若前面还有 Nginx，明确哪一层终止 TLS、处理重试和生成可信的转发信息。网关统一做入口校验，订单服务仍要核对调用者是否有权读取这笔订单。

---

### 12-08 网关的常见问题与限流实现

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：是否有网关的生产经验，是否理解响应式编程的约束。

**30 秒版回答**

网关最容易出的事，是在事件循环线程里做阻塞调用：线程只有几个，堵住一个，挂在它上面的连接全跟着等。其次是读了请求体，没有缓存、没有释放。限流常用自带的令牌桶，令牌存在 Redis，用 Lua 脚本保证原子，要配好每秒补多少、桶多大、按什么维度限。另外每条路由都要有超时，网关本身无状态、多实例部署。

**深入剖析**

- **在 WebFlux 网关的过滤器中执行阻塞操作**：例如同步调用用户服务校验令牌、同步查数据库。WebFlux 的 EventLoop 线程很少（与 CPU 核数相当），一旦被阻塞，整个网关的吞吐会断崖式下降。正确做法：使用非阻塞的客户端（`WebClient`、响应式 Redis），或者把令牌校验改为本地验签（JWT）。原理同[《08 Netty》](../02-框架与容器/08-Netty.md)08-13。
- **读取请求体导致内存泄漏或请求体丢失**：请求体是一个只能消费一次的流，读取后要缓存起来再传递；读取后的 `DataBuffer` 没有释放会导致堆外内存泄漏。
- **限流**：内置的 `RequestRateLimiter` 基于 **Redis + Lua 实现的令牌桶**，`replenishRate` 是每秒补充的令牌数，`burstCapacity` 是桶的容量；通过 `KeyResolver` 决定按什么维度限流（用户、IP、接口）。也可以集成 Sentinel 做更丰富的流控。
- **超时**：网关需要为每个路由配置连接超时和响应超时，否则后端慢时网关的连接会被耗尽。
- **网关自身的高可用**：无状态、多实例部署在负载均衡之后；配置（路由规则）放在配置中心动态下发。

限流算法的原理与对比见[《26 高可用》](../06-三高与架构/26-高可用.md)。

**自带限流器的桶容量配小了，会变成完全不限流**。把 Gateway 5.0.2 自带的 Lua 脚本放到 Redis 7.2.5 上，同一秒内连续请求：

| `replenishRate`（每秒补多少） | `burstCapacity`（桶多大） | 连续请求 | 放行 |
| --- | --- | --- | --- |
| 100 | 200 | 800 | 200 |
| 100 | 100 | 400 | 100 |
| 100 | 50 | 200 | 50 |
| 100 | **49** | 196 | **196** |
| 10 | **4** | 16 | **16** |

最后两行等于没有限流。原因在脚本里：令牌数写进 Redis 时带过期时间，算法是"桶容量 ÷ 补充速率 × 2"再向下取整。桶容量小于补充速率的一半，算出来是 0，脚本就不保存，每个请求看到的都是满桶。所以**桶容量至少配成和补充速率一样大**，想允许突发再往上加。

还有两个默认行为要知道（按 5.0.2 源码核对）：

- Redis 出错时**放行**，只打一行 error 日志；
- 取不到限流用的 key 时**拒绝**，返回 403。默认的 key 是当前登录用户，所以没登录的请求会全部 403。超过阈值返回的是 429。

**追问链**

1. **限流用的 Redis 挂了怎么办？** 自带的限流器会放行，Redis 故障不会把入口也拖垮，但保护也没了。所以后端服务自己还要有一层单机限流，并给那行 error 日志配上告警。
2. **按 IP 限流有什么问题？** 一是误伤，一个公司可能共用一个出口 IP。二是能伪造：真实 IP 放在 `X-Forwarded-For` 里，这个头客户端可以随便写，只能相信自己的代理加上去的那几段。Gateway 提供了 `XForwardedRemoteAddressResolver.maxTrustedIndex(n)`，从右往左数第 n 个。登录后的接口优先按用户限，没登录的才按 IP，阈值放宽一些。
3. **网关能不能配重试？** 只对幂等的请求配，而且整条链路只在一层重试。网关、服务、数据访问层每层都最多试 3 次，最底下一次请求就会变成 27 次，本来只是慢，这一下就压垮了。
4. **阈值怎么定？** 从压测来：单实例在响应时间还可以接受时的最大 QPS，乘以实例数，再打个七折左右（经验值）。上线先只统计不拦截，看一两周的真实峰值再打开。慢接口单独配，不和快接口共用一个阈值。

---

## 四、容错

### 12-09 熔断器的原理（状态机与滑动窗口）

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否讲清三种状态之间的转换条件。

**30 秒版回答**

- 熔断器有三种状态：
  - **关闭**（CLOSED）：正常放行请求，同时用**滑动窗口**统计失败率和慢调用比例；
  - **打开**（OPEN）：统计值超过阈值（例如最近 100 次调用中失败率超过 50%），熔断器打开，**所有请求直接快速失败**（或执行降级逻辑），不再调用下游，给下游恢复的时间；
  - **半开**（HALF_OPEN）：打开状态持续一段时间（等待时间）后，放行**少量**试探请求。试探请求成功率达标就回到关闭状态，否则重新打开。
- 滑动窗口有两种：
  - **基于次数**：统计最近 N 次调用；
  - **基于时间**：统计最近 N 秒的调用，通常用环形数组分桶实现，避免保存每一次调用。
- 还需要一个**最小请求数**：窗口中的请求太少时（比如只有 2 次，失败 1 次就是 50%）不做判断，避免误熔断。

**深入剖析**

```mermaid
stateDiagram-v2
    state "关闭 CLOSED<br/>正常放行，统计失败率" as Closed
    state "打开 OPEN<br/>快速失败，执行降级" as Open
    state "半开 HALF_OPEN<br/>放行少量试探请求" as Half
    [*] --> Closed
    Closed --> Open : 失败率或慢调用比例超过阈值，且请求数达到最小值
    Open --> Half : 等待时间结束
    Half --> Closed : 试探请求成功率达标
    Half --> Open : 试探请求仍然失败
```

```java
// Resilience4j 的熔断器配置
CircuitBreakerConfig config = CircuitBreakerConfig.custom()
        .slidingWindowType(CircuitBreakerConfig.SlidingWindowType.COUNT_BASED)
        .slidingWindowSize(100)                          // 统计最近 100 次调用
        .minimumNumberOfCalls(20)                        // 至少 20 次调用才开始计算失败率
        .failureRateThreshold(50)                        // 失败率超过 50% 打开
        .slowCallDurationThreshold(Duration.ofSeconds(1))
        .slowCallRateThreshold(80)                       // 超过 1 秒的慢调用占 80% 也打开
        .waitDurationInOpenState(Duration.ofSeconds(10)) // 打开 10 秒后进入半开
        .permittedNumberOfCallsInHalfOpenState(5)        // 半开状态放行 5 个试探请求
        .build();
```

**追问链**

1. **熔断和降级有什么区别？**
   熔断是**触发条件**（下游不健康时停止调用）；降级是**应对措施**（返回缓存数据、默认值，或者关闭非核心功能）。熔断打开时通常执行降级逻辑，但降级也可以由其他条件触发（例如大促期间主动降级）。见[《26 高可用》](../06-三高与架构/26-高可用.md)。

**追问　旧系统的 Hystrix 线程池隔离和信号量隔离怎么选？**

线程池隔离把依赖调用交给专用工作线程，能限制慢依赖占用的工作资源，但要付出排队和上下文传递成本。信号量限制同时进入的调用数，实际逻辑仍在调用线程上执行，适合本地短调用。超时返回不等于底层 I/O 已经停止。熔断看窗口内的请求量和失败比例，隔离限制当下并发，两者可以同时使用。Sentinel 另有按资源配置的流量控制和熔断规则，迁移时按行为逐项对齐，见 12-10 与 [Hystrix 执行流程](https://github.com/Netflix/Hystrix/wiki/How-it-Works)。

**追问　收到 Hystrix 的 fallback，怎么知道下游到底执行了没有？**

按 [Hystrix 的执行流程](https://github.com/Netflix/Hystrix/wiki/How-it-Works)检查事件。断路器已开会短路，专用线程池或信号量饱和会拒绝，这两种情况都可能没发出下游请求。若命令已经开始执行后才超时，下游可能已完成写入。三种情况即使返回一样的兜底结果，补偿动作也不同。

例如滚动窗口要求至少 20 次请求，错误占比阈值设为 50%。若目前只有 8 次执行，其中 6 次失败，比例虽高但还未达最小请求量。若达到 20 次、其中 12 次失败，便满足这两个开启条件。打开后等待试探窗口，再让少量请求验证恢复。以上数字用于演算，不是所有部署的固定参数。

迁移到 Sentinel 要先按资源定义受保护的范围。并发数限制本身不会建立专用线程池，若要把阻塞调用与主工作线程隔开，仍需单独规划执行资源。再按[慢调用比例、异常比例或异常数](https://sentinelguard.io/en-us/docs/circuit-breaking.html)配置熔断，分别测试超时、拒绝、异常和恢复。不能把所有 fallback 次数都写成依赖故障数。

---

### 12-10 Sentinel 的工作原理

> ★★★ ｜ 资深 ｜ 中频

**考察意图**：是否了解 Sentinel 的 Slot 链和统计结构，以及规则持久化的生产实践。

**30 秒版回答**

- 核心概念：**资源**（被保护的代码，例如一个接口、一个方法）和**规则**（流控、熔断、系统保护、热点参数、授权）。
- 每次进入资源时，请求经过一条 **Slot 责任链**：
  - 构建调用树和统计节点的 Slot（`NodeSelectorSlot`、`ClusterBuilderSlot`）；
  - **`StatisticSlot`**：用**滑动窗口**（`LeapArray`，环形数组分桶）实时统计 QPS、线程数、响应时间、异常数；
  - 规则校验的 Slot：授权、系统保护、**流控**（`FlowSlot`）、**熔断**（`DegradeSlot`）。
  - 任何一个 Slot 判定不通过，抛出 `BlockException`，由降级处理逻辑接管。
- 流控效果：直接拒绝、预热（Warm Up，冷启动时逐步放大阈值）、匀速排队（漏桶式，让请求以固定间隔通过）。
- 熔断策略：慢调用比例、异常比例、异常数。
- **规则持久化**：控制台推送的规则默认只保存在客户端内存中，应用重启就丢失。生产中要把规则存放到 Nacos 等配置中心，控制台修改配置中心中的规则，客户端监听配置中心获取规则（"推模式"）。
- 集群流控：由一个 Token Server 统一发放令牌，实现整个集群的总 QPS 控制。

**深入剖析**

```mermaid
flowchart TD
    IN["SphU.entry(资源)"] --> S1["NodeSelectorSlot<br/>ClusterBuilderSlot<br/>构建统计节点"]
    S1 --> S2["StatisticSlot<br/>滑动窗口统计"]
    S2 --> S3["AuthoritySlot<br/>SystemSlot"]
    S3 --> S4["FlowSlot<br/>流控"]
    S4 --> S5["DegradeSlot<br/>熔断"]
    S5 -->|"全部通过"| BIZ["执行业务"]
    S4 -.->|"不通过"| BLOCK["BlockException<br/>执行降级逻辑"]
    S5 -.->|"不通过"| BLOCK
```

**追问链**

1. **Sentinel 和 Resilience4j 怎么选？**
   Sentinel 功能更全（流控、热点参数、系统自适应保护、集群流控），有可视化控制台，规则可以动态调整，国内使用广泛；Resilience4j 更轻量，以代码配置为主，与 Spring Cloud CircuitBreaker、Micrometer 集成好。需要运营人员实时调整规则时选 Sentinel；只需要熔断和重试时 Resilience4j 足够。

---

## 五、配置、上下文与可观测

### 12-11 配置动态刷新的原理；@RefreshScope 有什么坑？

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解动态刷新的两种机制及其副作用。

**30 秒版回答**

- 配置中心客户端（Nacos Config 等）监听到配置变化后，更新 Spring 的 `Environment`，并发布 `EnvironmentChangeEvent` 和 `RefreshScopeRefreshedEvent`。之后有两种刷新机制：
  1. **`@ConfigurationProperties` 的 Bean**：会被**重新绑定**属性，Bean 实例不变，字段被更新。这是推荐的方式；
  2. **`@RefreshScope` 的 Bean**：它是一个作用域代理。刷新时，作用域中缓存的 Bean 实例被**销毁**，下一次方法调用时**重新创建**一个新实例，`@Value` 等注入的值因此变成新值。
- `@RefreshScope` 的坑：
  - 刷新后第一次调用要**重新创建 Bean**，如果 Bean 的初始化很重（建立连接池），会造成一次卡顿；
  - Bean 被销毁时，如果它持有线程池、定时任务、连接，处理不当会造成资源泄漏或任务中断；
  - 其他 Bean 持有的是代理，不受影响；但如果某处缓存了它的某个返回值，缓存不会自动更新；
  - 加在 `@Configuration` 类上时，其中定义的所有 Bean 都会受影响，行为难以预期。
- 结论：优先使用 `@ConfigurationProperties`；需要在配置变化时做额外处理（例如调整线程池大小）时，监听 `EnvironmentChangeEvent` 自己处理。

**追问链**

1. **哪些配置不适合动态刷新？**
   数据源地址、端口、线程池的基础结构等需要重建资源的配置，动态刷新风险大，应该通过发布来变更。适合动态刷新的是开关、阈值、限流值、文案等"参数型"配置。见[《13 配置中心》](13-配置中心.md)。

---

<a id="12-12-链路追踪是怎么实现的"></a>
### 12-12 Spring Boot 调用下游后 traceId 变了，怎么定位断点？

> ★★ ｜ 资深 ｜ 高频

**考察意图**　区分请求头传播、日志关联和链路采集。Trace、Span 和 `traceparent` 格式见 <a href="../07-工程实践与稳定性/32-日志与可观测性.md#32-10-分布式链路追踪的原理是什么">32-10</a>。

**30 秒版回答**

先在两个服务核对同一次请求。正常的父子调用共享 traceId，各自有独立的 spanId。上游日志有 traceId，只能证明打日志时拿到了上下文。按出站请求头、下游接收、日志和追踪后端四个位置逐步缩小范围。

**深入剖析**

| 观察到的现象 | 优先验证什么 |
| --- | --- |
| 出站没有 `traceparent` | 先确认传播格式。启用 W3C 传播时，检查客户端是否接入观测，以及发起请求的线程能否取得当前上下文 |
| 出站有，入站没有 | 对照经过网关前后的头部，核对代理是否过滤了追踪头 |
| 入站有，服务却创建了新链路 | 核对头部格式、接收端解析器和信任边界。网关可能有意重新建立链路 |
| 两端 traceId 一致，日志或后台缺一段 | 日志查 MDC 与输出格式，后台查采样、导出和采集失败，分别验证 |

**追问链**

1. **项目已经接入 Micrometer Tracing，为什么只有一条调用断了？** 以 Spring Boot 的自动配置为例，比较注入的 `RestClient.Builder` 和手工创建的客户端。后者可能绕过观测配置。用测试服务记录实际收到的追踪头，别只比较业务响应。见 [Spring Boot 的上下文传播说明](https://docs.spring.io/spring-boot/reference/actuator/tracing.html)。
2. **同步正常，切到线程池后断了怎么办？** 在提交任务、开始执行与发出请求三个位置观察当前 Trace。通过适配当前框架的上下文传播机制恢复上下文，任务结束后还原工作线程原来的状态。只复制 MDC 可能让日志看似连续，实际没有建立父子 Span。

---

### 12-13 微服务调用中如何传递上下文？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否处理过用户身份、租户、灰度标签在调用链中丢失的问题。

**30 秒版回答**

- 需要传递的上下文：用户身份、租户 ID、灰度标签、traceId、请求来源等。
- 传递的几个"接力点"：
  1. **进入服务**：在 Filter 或拦截器中从请求头读取，放入当前线程的上下文（ThreadLocal 或 ScopedValue）；
  2. **同步调用下游**：在 Feign 的 `RequestInterceptor`、RestClient 的拦截器、Dubbo 的 Filter 中，从当前上下文取出写入请求头；
  3. **切换线程**：线程池、`@Async`、CompletableFuture 中会丢失，需要用 `TaskDecorator`、TTL 或 Micrometer 的 context-propagation 传递，见[《03 Java 并发》](../01-Java核心/03-Java并发.md)03-19；
  4. **异步消息**：发送时写入消息属性，消费时恢复；
  5. **请求结束**：在 finally 中清理，避免线程池复用导致串号。
- 安全原则：**来自外部的上下文请求头不可信**。网关要清除客户端传入的同名请求头，再写入自己校验过的值；内部服务只信任来自网关或其他内部服务的请求头。

---

### 12-14 Spring Cloud 中如何集成 Seata？

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否清楚全局事务 ID 在服务之间的传递方式。

**30 秒版回答**

- 发起方的方法加 `@GlobalTransactional`，Seata 向 TC 注册全局事务，得到 **XID**，放入 `RootContext`（线程上下文）。
- 调用下游时，Seata 提供的集成会把 XID 放在请求头中（Feign、RestTemplate 拦截器，Dubbo Filter）；下游的拦截器读取 XID 并绑定到自己的线程上下文中，此后下游的数据库操作就会作为这个全局事务的分支，被 Seata 的数据源代理记录。
- 需要注意：
  - 下游必须使用 Seata 代理的数据源，并建好 `undo_log` 表（AT 模式）；
  - 上下文透传的链路中任何一环断开（例如中间经过了没有集成 Seata 的 HTTP 客户端、或者切换了线程），下游的操作就不在全局事务中；
  - 下游的异常要传递回发起方（不能被吞掉），发起方才会触发全局回滚。
- AT 模式的原理和适用范围见[《09 分布式理论》](09-分布式理论.md)09-12。

**追问　同一个下单请求里有订单、库存和外部物流，Seata 的四种事务模式如何选择？**

先分清参与者。事务管理器 TM 负责发起全局事务并提出提交或回滚，事务协调器 TC 维护全局及分支状态并协调执行，资源管理器 RM 管理参与分支。XID 关联同一次全局事务。请求携带 XID 只能证明传递了标识，还要检查资源是否接入和分支是否注册成功。

| 模式 | 一个适用例子 | 要验证的代价 |
| --- | --- | --- |
| AT | 订单与库存都在支持的数据源中，短事务执行可解析、可补偿的 SQL | 本地已提交，回滚需要前后镜像及冲突检查。核对数据源代理和实际 SQL 支持情况 |
| XA | 参与的数据库和驱动都支持 XA，事务很短，能接受准备阶段等待 | 分支准备后等待协调结果，可能继续占用锁和连接。检查超时和悬挂分支恢复 |
| TCC | 库存已经有预留、确认和释放接口 | 业务自己维护预留状态，处理重复确认、空回滚和取消后迟到的预留 |
| Saga | 物流预约跨多个长期步骤，各步能独立提交，有明确撤销或补救动作 | 中间状态可见，取消预约可能失败。要能重试补偿、人工接管并保留审计 |

选择依据见 [Seata 的事务模式](https://seata.apache.org/docs/overview/what-is-seata/)和 [XA 分支的准备与恢复](https://seata.apache.org/docs/user/mode/xa/)。普通第三方 HTTP 请求不会因为调用方加了注解就能回滚。对已发出的物流单，先约定能否查询、取消及取消截止时间，无法撤销时单独设计补救流程。

---

## 六、云原生

### 12-15 在 Kubernetes 上，还需要 Spring Cloud 吗？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：能否分清 Kubernetes 已经提供了哪些能力、哪些仍需要应用层解决。

**30 秒版回答**

| 能力 | Kubernetes 原生方案 | 是否还需要 Spring Cloud |
| --- | --- | --- |
| 服务发现 | Service + DNS | 单集群内通常不需要；跨集群、虚拟机与容器混部时仍需要注册中心 |
| 负载均衡 | kube-proxy（四层，基于连接） | HTTP/1.1 长连接或 gRPC 下，四层负载均衡分布不均，需要客户端负载均衡或服务网格 |
| 配置 | ConfigMap、Secret | 需要动态刷新、灰度推送、版本回滚、权限审计时，配置中心更完善 |
| 健康检查与自愈 | 存活探针、就绪探针、自动重启 | 不需要额外组件 |
| 熔断、限流、重试 | 需要服务网格（Istio） | 没有服务网格时仍需要 Resilience4j / Sentinel |
| 网关 | Ingress / Gateway API | 需要复杂的业务路由、鉴权、协议转换时仍需要业务网关 |
| 链路追踪 | 服务网格可以采集网络层的 Span | 应用内部的 Span（数据库、方法级）仍需要应用侧埋点 |

- 结论：**基础设施层能解决的，交给基础设施**（服务发现、健康检查、自愈）；**与业务语义相关的，仍在应用层**（细粒度的熔断降级、业务路由、上下文传递）。随着 Kubernetes 和服务网格的成熟，Spring Cloud 中真正必须的组件越来越少。
- Spring Cloud Kubernetes 项目可以让 Spring Cloud 的抽象（DiscoveryClient、配置）直接使用 Kubernetes 的 Service 和 ConfigMap，是一种过渡方案。

**架构师加分点**

避免**同一种能力在两层重复实现**：例如服务网格和 SDK 都做重试，叠加之后重试次数被放大；两层都做超时，以较短的那个为准，另一层的配置形同虚设。每种治理能力应当明确由哪一层负责，并写进架构规范。
