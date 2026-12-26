# 03 · Java 并发

> 适用岗位：Java 资深开发 / 架构师
> 版本基线：JDK 21 / JDK 25（LTS）。JDK 8 时代已过时的说法会单独标注；JDK 26 及以后的内容来自官方发行说明和 JEP，本机没有这些版本，未实测
> 事实核对：涉及源码、默认参数和运行行为的结论，已用本机 OpenJDK 21 / 24 / 25 的 `src.zip`、`-XX:+PrintFlagsFinal` 和实际运行核对，文中标「已核对」或「实测」
> 相关分类：[《02 集合类》](02-集合类.md)（HashMap）、[《04 JVM》](04-JVM.md)（对象头、GC）、[《33 线上问题排查》](../07-工程实践与稳定性/33-线上问题排查.md)（jstack、JFR）

## 题目索引

| 编号 | 题目 | 难度 | 层级 |
| --- | --- | --- | --- |
| [03-01](#03-01-并发问题的三个根源是什么jmm-如何解决) | 并发问题的三个根源是什么？JMM 如何解决？ | ★★ | 资深 |
| [03-38](#03-38-怎样判断一段业务代码是否线程安全juc-工具怎么选) | 怎样判断一段业务代码是否线程安全？JUC 工具怎么选？ | ★★ | 资深 |
| [03-33](#03-33-一次写入是原子的为什么转账失败仍会丢钱) | 一次写入是原子的，为什么转账失败仍会丢钱？ | ★★ | 资深 |
| [03-02](#03-02-happens-before-是什么如何用它判断代码是否线程安全) | happens-before 是什么？如何用它判断代码是否线程安全？ | ★★★ | 架构师 |
| [03-03](#03-03-volatile-的底层原理为什么-dcl-单例必须加-volatile) | volatile 的底层原理？为什么 DCL 单例必须加 volatile？ | ★★ | 资深 |
| [03-04](#03-04-线程有哪些状态blocked-和-waiting-的区别如何正确停止线程) | 线程有哪些状态？BLOCKED 和 WAITING 的区别？如何正确停止线程？ | ★ | 资深 |
| [03-34](#03-34-调-run-和调-start-差在哪main-返回后后台任务还能跑吗) | 调 run 和调 start 差在哪？main 返回后后台任务还能跑吗？ | ★★ | 资深 |
| [03-25](#03-25-wait--notify-的原理是什么为什么必须写在-synchronized-里必须用-while-判断) | wait / notify 的原理是什么？为什么必须写在 synchronized 里、必须用 while 判断？ | ★★ | 资深 |
| [03-28](#03-28-synchronized-锁的到底是什么锁对象怎么选) | synchronized 锁的到底是什么？锁对象怎么选？ | ★★ | 资深 |
| [03-29](#03-29-synchronized-如何保证原子性可见性和有序性它能禁止重排序吗) | synchronized 如何保证原子性、可见性和有序性？它能禁止重排序吗？ | ★★ | 资深 |
| [03-05](#03-05-synchronized-的底层实现与锁状态演进jdk-25-视角) | synchronized 的底层实现与锁状态演进（JDK 25 视角） | ★★★ | 资深 / 架构师 |
| [03-30](#03-30-线程抢-synchronized-失败后发生了什么唤醒顺序是怎样的) | 线程抢 synchronized 失败后发生了什么？唤醒顺序是怎样的？ | ★★★ | 资深 / 架构师 |
| [03-06](#03-06-cas-的原理与问题atomiclong-和-longadder-怎么选) | CAS 的原理与问题；AtomicLong 和 LongAdder 怎么选？ | ★★ | 资深 |
| [03-35](#03-35-cas-失败一定要自旋吗只允许一个请求抢到名额怎么写) | CAS 失败一定要自旋吗？只允许一个请求抢到名额怎么写？ | ★★★ | 资深 |
| [03-07](#03-07-aqs-的核心设计以-reentrantlock-讲一遍加锁解锁) | AQS 的核心设计，以 ReentrantLock 讲一遍加锁解锁 | ★★★ | 资深 |
| [03-08](#03-08-condition-的-await--signal-在-aqs-中如何流转) | Condition 的 await / signal 在 AQS 中如何流转？ | ★★★ | 资深 |
| [03-09](#03-09-reentrantlock-和-synchronized-怎么选) | ReentrantLock 和 synchronized 怎么选？ | ★★ | 资深 |
| [03-31](#03-31-方法上同时加-transactional-和-synchronized为什么还会超卖) | 方法上同时加 @Transactional 和 synchronized，为什么还会超卖？ | ★★★ | 资深 |
| [03-32](#03-32-线上-synchronized-竞争严重怎么定位和优化) | 线上 synchronized 竞争严重，怎么定位和优化？ | ★★★ | 资深 / 架构师 |
| [03-10](#03-10-reentrantreadwritelock-和-stampedlock-的区别与选型) | ReentrantReadWriteLock 和 StampedLock 的区别与选型 | ★★ | 资深 |
| [03-11](#03-11-死锁如何产生线上如何排查与预防) | 死锁如何产生？线上如何排查与预防？ | ★★ | 资深 |
| [03-36](#03-36-线程一直在跑业务却没有完成是死锁活锁还是饥饿) | 线程一直在跑，业务却没有完成，是死锁、活锁还是饥饿？ | ★★ | 资深 |
| [03-26](#03-26-locksupport-的-park--unpark-是怎么工作的和-wait--notify-有什么区别) | LockSupport 的 park / unpark 是怎么工作的？和 wait / notify 有什么区别？ | ★★ | 资深 |
| [03-12](#03-12-threadpoolexecutor-的执行流程与状态) | ThreadPoolExecutor 的执行流程与状态 | ★★ | 资深 |
| [03-37](#03-37-线程池的队列是-fifo为什么第三个任务会先于第二个执行) | 线程池的队列是 FIFO，为什么第三个任务会先于第二个执行？ | ★★ | 资深 / 架构师 |
| [03-13](#03-13-线程池参数怎么定如何动态调整与可观测) | 线程池参数怎么定？如何动态调整与可观测？ | ★★★ | 架构师 |
| [03-14](#03-14-线程池中任务的异常为什么消失了如何优雅关闭) | 线程池中任务的异常为什么"消失"了？如何优雅关闭？ | ★★ | 资深 |
| [03-15](#03-15-线程池有哪些典型的生产事故) | 线程池有哪些典型的生产事故？ | ★★★ | 资深 / 架构师 |
| [03-16](#03-16-concurrenthashmap-如何实现线程安全与协作扩容) | ConcurrentHashMap 如何实现线程安全与协作扩容？ | ★★★ | 资深 |
| [03-17](#03-17-countdownlatchcyclicbarriersemaphore-的区别) | CountDownLatch、CyclicBarrier、Semaphore 的区别 | ★★ | 资深 |
| [03-18](#03-18-blockingqueue-有哪些实现线程池里怎么选) | BlockingQueue 有哪些实现？线程池里怎么选？ | ★★ | 资深 |
| [03-19](#03-19-threadlocal-原理内存泄漏与线程池上下文传递) | ThreadLocal 原理、内存泄漏与线程池上下文传递 | ★★★ | 资深 |
| [03-20](#03-20-completablefuture-怎么用生产中有哪些坑) | CompletableFuture 怎么用？生产中有哪些坑？ | ★★★ | 资深 / 架构师 |
| [03-21](#03-21-forkjoinpool-的工作窃取parallelstream-为什么要慎用) | ForkJoinPool 的工作窃取；parallelStream 为什么要慎用？ | ★★ | 资深 |
| [03-27](#03-27-futuretask-的原理是什么get-为什么会阻塞cancel-真的能停掉任务吗) | FutureTask 的原理是什么？get 为什么会阻塞，cancel 真的能停掉任务吗？ | ★★ | 资深 |
| [03-22](#03-22-虚拟线程的原理是什么和平台线程有什么区别) | 虚拟线程的原理是什么？和平台线程有什么区别？ | ★★★ | 资深 / 架构师 |
| [03-23](#03-23-把服务迁移到虚拟线程需要注意什么) | 把服务迁移到虚拟线程，需要注意什么？ | ★★★ | 架构师 |
| [03-24](#03-24-结构化并发和-scopedvalue-解决了什么问题) | 结构化并发和 ScopedValue 解决了什么问题？ | ★★★ | 架构师 |

## 知识地图

```mermaid
flowchart LR
    ROOT["Java 并发"] --> JMM["内存模型<br/>可见性 · 有序性 · happens-before"]
    ROOT --> LOCK["锁与线程协作<br/>synchronized · CAS · AQS · 读写锁<br/>wait/notify · park/unpark"]
    ROOT --> POOL["线程池<br/>执行流程 · 参数 · 异常 · 事故"]
    ROOT --> TOOLS["并发容器与工具<br/>ConcurrentHashMap · 同步器 · 阻塞队列 · ThreadLocal"]
    ROOT --> ASYNC["异步编排<br/>FutureTask · CompletableFuture · ForkJoinPool"]
    ROOT --> MODERN["现代并发 JDK 21+<br/>虚拟线程 · 结构化并发 · ScopedValue"]
    JMM -->|"是锁和容器正确性的基础"| LOCK
    LOCK -->|"AQS 支撑同步器与阻塞队列"| TOOLS
    POOL -->|"阻塞 IO 场景逐步被替代"| MODERN
    ASYNC -->|"取消传播与上下文问题由其解决"| MODERN
```

---

## 一、内存模型与可见性

### 03-01 并发问题的三个根源是什么？JMM 如何解决？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：看你是否理解并发 bug 的物理来源，而不是只会背"可见性、原子性、有序性"三个词。

**30 秒版回答**

- **可见性**问题来自缓存与编译优化：每个 CPU 核有自己的缓存和 store buffer，JIT 还可能把变量缓存到寄存器里。一个线程写的值，另一个线程不一定马上看得到。
- **原子性**问题来自多个线程的指令交错执行：`count++` 是"读-改-写"三步。单核上可能在中间被切走；多核上两个核可以同时读到同一个旧值，**没有发生线程切换也会出错**。
- **有序性**问题来自重排序：只要单线程语义不变，编译器和 CPU 都可以调整指令顺序。
- JMM（Java 内存模型）不是一块真实的内存，而是一份**规范**。它用 happens-before 规则定义"什么情况下一个写对另一个读可见"。程序员用 `volatile`、`synchronized`、`final` 和 `java.util.concurrent` 声明哪里需要约束，JVM 再按 CPU 平台插入合适的内存屏障。

**深入剖析**

左边是真实硬件，右边是 JMM 给程序员的抽象。JMM 的作用是屏蔽 x86、ARM 等平台内存模型的差异：

```mermaid
flowchart LR
    subgraph HW["硬件视角"]
        direction TB
        C1["Core 1<br/>寄存器 + Store Buffer"] --> L1A["Core 1 的 L1/L2 Cache"]
        C2["Core 2<br/>寄存器 + Store Buffer"] --> L1B["Core 2 的 L1/L2 Cache"]
        L1A <--> L3["L3 共享缓存<br/>缓存一致性协议"]
        L1B <--> L3
        L3 <--> MEM["主内存"]
    end
    subgraph JMM["JMM 抽象视角"]
        direction TB
        T1["线程 A 的工作内存<br/>共享变量副本"] <--> MM["主内存<br/>共享变量"]
        T2["线程 B 的工作内存<br/>共享变量副本"] <--> MM
    end
    HW -. "JMM 屏蔽平台差异" .-> JMM
```

三个问题各举一个最小例子：

| 问题 | 例子 | 根因 | 解决手段 |
| --- | --- | --- | --- |
| 可见性 | 线程 A 改了 `stop = true`，线程 B 的 `while (!stop)` 一直不退出 | JIT 把 `stop` 的读取提到循环外；或写入停留在 store buffer | `volatile`、锁 |
| 原子性 | 两个线程各执行 1 万次 `count++`，结果小于 2 万 | 读-改-写之间插入了其他线程的写入 | 锁、`AtomicInteger`、`LongAdder` |
| 有序性 | DCL 单例拿到"半初始化"对象（见 03-03） | 对象初始化和引用赋值被重排 | `volatile`、`final` 语义 |

**实测**：下面这段代码在 JDK 21 和 JDK 25 上，主线程设置 `stop = true` 后，工作线程 3 秒后仍然存活。

```java
public class Visibility {
    static boolean stop = false;   // 没有 volatile

    public static void main(String[] args) throws Exception {
        Thread worker = new Thread(() -> {
            long n = 0;
            while (!stop) {        // 缺少同步，JIT 可能把读取提到循环外
                n++;
            }
        });
        worker.start();
        Thread.sleep(1000);
        stop = true;
        worker.join(3000);
        System.out.println("worker alive after 3s = " + worker.isAlive());   // 实测输出 true
        System.exit(0);
    }
}
```

这里存在数据竞争。JIT 可以把对 `stop` 的读取提到循环外，线程也可能每次都读到新值并正常退出。仅凭 3 秒后仍存活的输出，不能断定这次编译具体做了哪种优化。把 `stop` 声明为 `volatile` 可建立所需的可见性保证。

**追问链**

1. **既然 CPU 有 MESI 这类缓存一致性协议，为什么还有可见性问题？**
   缓存一致性约束各核对同一地址写入顺序的观察，不能保证编译器每轮都重新读取变量，也不能保证不同地址间的发布顺序。即使两个核读取计数器时都拿到最新的 1，随后各自算出 2 并写回，仍会少加一次。内存屏障约束哪些访问不能重排，具体实现依赖处理器，见 03-03。
2. **x86 上 volatile 需要哪些屏障？**
   x86 是 TSO（全存储排序）模型，只允许"写-读"重排，所以 volatile 写之后需要一个 StoreLoad 屏障，HotSpot 用一条 `lock` 前缀指令（如 `lock addl $0x0,(%rsp)`）实现。其他三种屏障在 x86 上不需要生成指令，只需禁止编译器重排。ARM（如 Apple M 系列、AWS Graviton）是弱内存模型，HotSpot 在 AArch64 上用 `ldar` / `stlr` 这类带获取-释放语义的指令实现 volatile。
3. **as-if-serial 和 happens-before 是什么关系？**
   as-if-serial 约束单线程：不管怎么重排，单线程的执行结果不变。happens-before 约束多线程：只要满足规则，跨线程的写对读可见。前者是后者中"程序次序规则"的基础。

**生产实践 / 踩坑**

- 线上"开关改了不生效"的问题，先检查开关字段有没有 `volatile`，再检查是否被局部变量缓存了。
- 同一份代码在开发机上正常、在服务器上出问题，常见原因是 JIT 编译时机不同（循环跑了足够多次才会触发 C2 编译）以及 CPU 架构不同（x86 与 ARM）。不能用"我本地测过没问题"来证明线程安全。

---

### 03-38 怎样判断一段业务代码是否线程安全？JUC 工具怎么选？

> ★★ ｜ 资深

**考察意图**　从业务约束出发确定共享状态、需要一起完成的操作，以及用什么方式让其他线程看到结果。

**30 秒版回答**

先把正确性写成可检查的条件。例如，同一用户最多订阅一次，订阅成功后新开始的查询要能看到它。找到所有读写入口，把检查和更新放在同一个原子操作里。能让数据只属于一个线程就不共享，能使用容器现成的原子方法就不用自己拼几次调用。涉及多个字段时统一加锁或发布不可变快照。

**深入剖析**

一个事件源用 `CopyOnWriteArrayList` 保存订阅者。两个线程都先调用 `contains(id)`，都没找到，再分别 `add(id)`。每次调用都线程安全，用户却会收到两份通知。本机 OpenJDK 25 用 `CyclicBarrier` 把两个线程都停在检查之后再同时放行，列表长度为 2。改用 [addIfAbsent](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CopyOnWriteArrayList.html) 后只有一个调用返回 true，长度为 1。

| 业务要求 | 可选工具 | 还要确认什么 |
| --- | --- | --- |
| 回调列表很小，读多写少 | 写时复制列表，按稳定标识去重 | 旧迭代器持有旧快照，退订后可能还有在途通知 |
| 按键独立更新 | `ConcurrentHashMap.compute` | 回调应短小，跨键总量约束另行保护 |
| 多个字段必须一起变化 | 同一把锁，或原子替换不可变快照 | 读者也要遵守同一访问规则 |
| 限制同时调用的下游数 | `Semaphore` | 只归还拿到的许可，另设等待期限 |
| 等一批任务结束并收集失败 | `Future` 或 `CompletableFuture` | 仅用锁存器等到计数归零，无法知道各任务是否成功 |

[JUC 工具](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/package-summary.html) 的作用范围各不相同。线程安全还要检查对象发布、异常退出和取消路径。单次压测没有撞出重复，不能替代对并发时序的分析。

**追问链**

1. **订阅还要求整组最多 100 人呢？** 先读 size 再 addIfAbsent 仍有窗口。把容量判断和新增放进同一临界区，让退订也按同一规则修改状态。
2. **给每个线程放一个 ThreadLocal 列表行不行？** 各线程只看到自己的副本，无法保证全局唯一。若是临时解析缓冲区之类无需共享的状态，才适合按线程隔离。

**追问　每次调用都有自己的局部变量，为什么两个请求还能改到同一份数据？**

[JLS 17.4.1](https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html#jls-17.4.1) 区分变量和它指向的对象。局部变量、方法形参随各自调用的栈帧而存在，引用的值可以指向同一个堆对象。两次调用分别收到同一个数组时，给形参重新赋值只改本次调用的引用，执行 `items[0]++` 却会竞争同一个数组元素。实例字段、静态字段、数组元素都可能被共享。判断时看其他线程能否访问同一份可变状态，不能靠变量写在方法里还是类里来推断。

---

### 03-33 一次写入是原子的，为什么转账失败仍会丢钱？

> ★★ ｜ 资深

**考察意图**　能否准确划分并发原子性、可见性和事务回滚的边界。

**30 秒版回答**

对共享 int 的一次赋值不会撕裂。另一个线程能否及时看到它，要看同步关系。两个账户各自做一次原子加减，也可能在第一步后就失败。事务里的原子性要求一组操作一起提交或回滚，锁和 CAS 都不会自动撤销已经改过的值。

**深入剖析**

假设 A 有 100，B 有 0，要转 30。

| 实现 | 在扣完 A 后失败会怎样 |
| --- | --- |
| 两个 AtomicInteger | A 已变成 70，B 仍为 0，每次更新都合法 |
| 同一把锁保护两次赋值 | 遵守这把锁的读者看不到临界区中间过程，异常释放锁后却能读到半成品 |
| 在一个数据库本地事务中更新两行 | 验证扣款条件和两次更新的影响行数，失败回滚，成功才提交 |

单进程内也可把两个余额放在一个不可变状态里，计算好新状态后一次 CAS 发布，但这依然没有提供崩溃后的持久性。数据库事务见 <a href="../04-数据存储/15-MySQL.md#15-07-事务的-acid-分别是靠什么保证的">15-07</a>。

**追问链**

1. **赋值 `int a = 1` 也要加锁吗？** 局部变量在当前栈帧内。共享 int 的单次读写本身原子，若写的是 `a = a + 1`，要额外保护读、算、写。
2. **原子性等于隔离性吗？** 一次事务最终整体提交或回滚，不代表它的并发读写等同于串行执行。防止余额透支可以使用带余额条件的更新，再检查影响行数。

---

### 03-02 happens-before 是什么？如何用它判断代码是否线程安全？

> ★★★ ｜ 架构师 ｜ 中频，区分度高

**考察意图**：能否用规则推理并发正确性，而不是凭感觉加锁。

**30 秒版回答**

- happens-before（下文简称 HB）是 JMM 给程序员的承诺：如果操作 A HB 操作 B，那么 A 的结果对 B 可见，并且从可见效果上看，A 排在 B 之前。
- HB 不要求 A 在时间上真的先执行，JVM 可以重排，只要结果和 HB 关系一致。反过来，时间上先执行的写，如果和读之间没有 HB 关系，另一个线程照样可能看不到。
- 检查同一共享变量的每一对冲突访问，既包括读写，也包括写写。若两者没有 HB 顺序，就构成[数据竞争](https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html#jls-17.4.5)。消除数据竞争后，还要检查多步操作能否保持业务约束，见 03-33。

**深入剖析**

JLS 第 17.4 节定义的规则：

| 规则 | 内容 |
| --- | --- |
| 程序次序规则 | 同一线程内，前面的操作 HB 后面的操作 |
| 监视器锁规则 | 对一把锁的 unlock HB 之后对同一把锁的 lock |
| volatile 规则 | 对 volatile 变量的写 HB 之后对同一变量的读 |
| 线程启动规则 | `Thread.start()` HB 新线程中的任何操作 |
| 线程终止规则 | 线程中的任何操作 HB 其他线程确认它已终止，例如对已启动线程的无参 `join()` 正常返回。限时等待超时不算 |
| 中断规则 | 调用 `interrupt()` HB 任一线程检测到这次中断 |
| 终结器规则 | 构造函数结束 HB `finalize()` 开始（`finalize` 已在 JDK 18 被标记为待移除） |
| 传递性 | A HB B 且 B HB C，则 A HB C |

`java.util.concurrent` 包还给出了一些常用的 HB 关系。

- 对象放入并发容器之前的操作 HB 另一线程从容器访问或移除该对象之后的操作。
- 向 Executor 提交任务之前的操作 HB 任务中的操作，异步任务中的操作 HB 另一线程通过 `Future.get()` 取得结果之后的操作。
- 对 `CountDownLatch`，在计数尚未归零时，线程调用 `countDown()` 之前的操作 HB 其他线程成功 `await()` 之后的操作。限时 `await` 返回 false 时不能套用这条规则。

用 HB 推理一个最常见的"安全发布"例子：

```mermaid
sequenceDiagram
    participant A as 线程 A
    participant M as 共享内存
    participant B as 线程 B
    A->>A: ① data = 42（普通写）
    A->>M: ② ready = true（volatile 写）
    M->>B: ③ 读到 ready == true（volatile 读）
    B->>B: ④ 读取 data
    Note over A,B: ①→② 程序次序规则，②→③ volatile 规则，③→④ 程序次序规则<br/>由传递性得到 ① HB ④，所以 B 一定读到 42
```

```java
class Publisher {
    private int data;                  // 普通字段
    private volatile boolean ready;    // 只需要这一个 volatile

    void write() {                     // 线程 A
        data = 42;
        ready = true;
    }

    void read() {                      // 线程 B
        if (ready) {
            System.out.println(data);  // 一定输出 42
        }
    }
}
```

如果 `ready` 不是 volatile，②→③ 这条边就断了：B 可能永远看不到 `ready == true`，也可能看到 `ready == true` 但 `data == 0`。

**追问链**

1. **只用 final 字段能保证安全发布吗？**
   JMM 对 final 字段有专门语义：只要构造过程中 `this` 没有逃逸，其他线程拿到对象引用时，一定能看到 final 字段在构造函数里赋的值（以及通过 final 字段可达的对象在构造结束时的状态）。非 final 字段没有这个保证。所以不可变对象天然线程安全，前提是构造期间 `this` 没有逃逸（例如没有在构造函数里注册监听器、启动线程）。
2. **线程池执行的任务，能看到提交之前的写吗？**
   能。`ExecutorService` 保证提交任务之前的操作 HB 任务开始执行。
3. **什么是 DRF-SC 保证？**
   如果程序没有数据竞争（Data-Race-Free），那么它的所有执行结果都等价于顺序一致（Sequentially Consistent）的执行。可以按各个线程内部的程序顺序，推演它们的操作如何交错。即使所有读写都用 volatile，两个线程仍能先后读到同一个旧值，各自加一再写回。

**架构师加分点**

- 设计无锁组件或 Review 并发代码时，把共享变量的冲突访问画成 HB 图，比"感觉这里该加锁"可靠得多。
- 很多"偶现"的并发 bug 只在特定 JIT 编译状态或特定 CPU 上出现，靠测试很难稳定复现。可以先用 HB 检查可见性，再分析允许的操作交错能否破坏业务约束。

---

### 03-03 volatile 的底层原理？为什么 DCL 单例必须加 volatile？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解 volatile 的能力边界和内存屏障，能否讲清 DCL 的重排序问题。

**30 秒版回答**

- volatile 保证**可见性**和**有序性**（禁止特定的重排序），**不保证复合操作的原子性**。`volatile int i; i++` 仍然线程不安全。
- JIT 用编译器约束和目标平台的指令共同实现 volatile 语义。x86 上常见的实现是在写之后用带 `lock` 前缀的指令提供 StoreLoad 约束，不能由此推断所有平台都发出同样数量的屏障指令。
- DCL 中 `instance = new Singleton()` 分三步：分配内存、初始化对象、把引用赋给 `instance`。后两步可能被重排，另一个线程在第一次判空时看到非 null、但字段尚未初始化的对象。volatile 写保证"写之前的所有操作"HB"之后读到这个引用的线程"，从而避免这一问题。

**深入剖析**

按 [JSR-133 Cookbook](https://gee.cs.oswego.edu/dl/jmm/cookbook.html) 的访问组合理解一种保守屏障策略，写前的释放语义同时约束之前的读和写：

| 操作 | 之前插入 | 之后插入 |
| --- | --- | --- |
| volatile 写 | LoadStore + StoreStore | StoreLoad（约束后续 volatile 读） |
| volatile 读 | 无 | LoadLoad + LoadStore |

DCL 在没有 volatile 时的出错时序：

```mermaid
sequenceDiagram
    participant A as 线程 A
    participant H as 堆
    participant B as 线程 B
    A->>H: 1. 分配内存
    A->>A: 3. instance 指向这块内存（被重排到初始化之前）
    B->>B: 第一次判空：instance != null
    B->>H: 直接使用 instance，读到默认值字段
    A->>H: 2. 执行构造函数，初始化字段
    Note over A,B: 加 volatile 后，赋值不能重排到初始化之前，<br/>B 读到引用时一定能看到构造完成后的状态
```

正确写法：

```java
public final class ConfigHolder {
    private static volatile ConfigHolder instance;

    private final Map<String, String> config;
    private long loadedAt;                       // 非 final 字段：没有 volatile 就可能被看到默认值

    private ConfigHolder() {
        this.config = loadConfig();
        this.loadedAt = System.currentTimeMillis();
    }

    public static ConfigHolder getInstance() {
        ConfigHolder local = instance;           // 只读一次 volatile 字段，减少屏障开销
        if (local == null) {
            synchronized (ConfigHolder.class) {
                local = instance;
                if (local == null) {
                    instance = local = new ConfigHolder();
                }
            }
        }
        return local;
    }

    private static Map<String, String> loadConfig() {
        return Map.of("env", "prod");
    }
}
```

更简单、同样线程安全的替代方案：

- **静态内部类（Holder）**：利用类初始化锁保证只初始化一次，且天然延迟加载。
- **枚举单例**：还能防止反射和反序列化破坏单例。

**追问链**

1. **volatile 能保证 `i++` 的原子性吗？** 不能。要用 `AtomicInteger`、`LongAdder` 或锁。
2. **volatile 适合哪些场景？**
   - 状态标志位（一写多读）。
   - 一写多读的配置引用替换：构建一个新的不可变配置对象，再用一次 volatile 写替换引用（copy-on-write 发布）。
   - DCL。
3. **VarHandle 提供了哪些比 volatile 更细的内存语义？**
   JDK 9 引入的 `VarHandle` 提供四档访问模式：Plain（普通读写）、Opaque（保证单变量的一致顺序，不建立跨变量的发布关系）、Acquire/Release（`getAcquire` / `setRelease`，不要求所有此类读写形成一个全局全序）、Volatile。已核对 JDK 25 的 `ConcurrentHashMap.tabAt` 使用 `U.getReferenceAcquire`。

**追问　缓存一致性协议解决不了什么？**

多个核对同一缓存行频繁争夺写权限会带来大量失效和一致性通信。总线嗅探是实现一致性的一种方式，多核系统也可以用目录等机制，不能假设每次写都锁住整条总线。更关键的是，单地址的一致性不能替代多个地址间的发布顺序。Java 程序依据 [JLS 第 17 章](https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html) 推理。内存屏障约束特定的重排与可见性，实现可能是编译器约束、带顺序语义的指令或硬件屏障，不要求把所有缓存刷回主存。不同计数器落在同一缓存行的实验见 <a href="../08-计算机基础/40-数据结构.md#40-04-伪共享是什么怎么避免">40-04</a>。

**追问　不手写 synchronized 和 Lock，怎样保证懒加载单例只构造一次？**

让静态内部类持有 `static final` 实例，访问器首次读取该字段时触发持有类初始化。依靠 [JLS 12.4.2](https://docs.oracle.com/javase/specs/jls/se25/html/jls-12.html#jls-12.4.2) 的初始化协议，在同一个定义类加载器内正常构造并安全发布。无需延迟时可在外部类直接初始化静态字段。初始化失败会使该类进入错误状态，不适合需要重试的临时远程操作。

换成 `compareAndSet(null, new Instance())`，竞争者可能各自先执行构造函数，最后只发布一个引用。本机 OpenJDK 25 用屏障让两个线程各构造一个候选对象再竞争，两者最终读取同一引用，但构造已执行两次。构造中会启动线程、注册回调或占用外部资源时，不能把唯一发布当成唯一构造。

**追问　LoadLoad、LoadStore、StoreStore 和 StoreLoad 分别约束什么？**

前半段指屏障前的访问，后半段指屏障后的访问。四种组合依次约束读后读、读后写、写后写和写后读的重排。以发布配置为例，发布者先填数据再写就绪标志，读者先确认标志再读数据。使用匹配的 [VarHandle](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/invoke/VarHandle.html) 释放写和获取读，获取读观察到那次释放写时，前面的数据写入才有对应的发布保证。上表是推理用的保守策略，不能直接拿它统计某段机器码的屏障条数。

**追问　普通字段只赋一次 `ref = new User()`，引用赋值原子就够了吗？**

单次引用读写不会读出半个指针，却不能保证另一线程及时看见新引用，也不能据此推断它能看见构造期间对普通字段的全部写入。可以通过 volatile 写和读、同一把锁或并发容器安全发布。发布后的多次可变操作仍要单独同步。

---

## 二、线程基础

### 03-04 线程有哪些状态？BLOCKED 和 WAITING 的区别？如何正确停止线程？

> ★ ｜ 资深 ｜ 高频

**考察意图**：基础是否扎实，能否看懂 jstack 输出里的线程状态，是否了解中断协作机制。

**30 秒版回答**

- `Thread.State` 共 6 种：NEW、RUNNABLE、BLOCKED、WAITING、TIMED_WAITING、TERMINATED。
- RUNNABLE 同时包含操作系统层面的"就绪"和"运行"。**阻塞在传统 socket 读上的平台线程，在 Java 里也显示为 RUNNABLE**，这是看 jstack 时最常见的误判。
- BLOCKED **只**表示在等待进入 synchronized（等 monitor）。WAITING 是主动等待：`Object.wait()`、`Thread.join()`、`LockSupport.park()`。使用 `ReentrantLock` 抢锁失败后，线程可能仍在尝试获取，也可能停在 `park`。无期限停放时常见 WAITING，等待有时间上限时常见 TIMED_WAITING。
- 停止线程要用**中断协作**：调用 `interrupt()` 设置中断标志，由线程自己检查并退出。`Thread.stop()` 会在任意位置释放所有锁，可能破坏对象状态，从 JDK 20 起直接抛 `UnsupportedOperationException`（已核对 JDK 20 源码），JDK 26 起连方法本身都删除了，仍在调用它的旧 class 会抛 `NoSuchMethodError`（官方发行说明）。

**深入剖析**

```mermaid
stateDiagram-v2
    [*] --> NEW
    NEW --> RUNNABLE : start()
    RUNNABLE --> BLOCKED : synchronized<br/>争锁失败
    BLOCKED --> RUNNABLE : 获得 monitor
    RUNNABLE --> WAITING : wait()<br/>join()<br/>park()
    WAITING --> RUNNABLE : unpark() 或<br/>join 的目标<br/>线程结束
    WAITING --> BLOCKED : 被 notify()<br/>重新争锁
    RUNNABLE --> TIMED_WAITING : sleep(n)<br/>wait(n)<br/>parkNanos()
    TIMED_WAITING --> RUNNABLE : sleep 结束或<br/>定时 park 返回
    TIMED_WAITING --> BLOCKED : 定时 wait 结束<br/>重新争锁
    RUNNABLE --> TERMINATED : run() 返回<br/>或抛出异常
    TERMINATED --> [*]
```

**等待超时就能继续执行业务代码吗？** `wait(0)` 没有期限，`wait(n)` 在 n 大于 0 时设置了超时时间。两者都只释放接收对象的监视器，结束等待后都要先重新取得它。本机 JDK 25 在持有外层锁时等待内层锁，分别观察到 WAITING 和 TIMED_WAITING，竞争外层锁的另一个线程仍是 BLOCKED。通知方调用 `notifyAll()` 后继续持有内层锁，两组等待者都转为 BLOCKED。即使超时也可能继续等锁，因此超时时间不能当成方法返回的硬期限。见 [Object.wait](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Object.html#wait(long))。

正确响应中断的写法：

```java
@Slf4j
public final class PollingWorker implements Runnable {
    private final BlockingQueue<Runnable> queue;

    public PollingWorker(BlockingQueue<Runnable> queue) {
        this.queue = queue;
    }

    @Override
    public void run() {
        while (!Thread.currentThread().isInterrupted()) {
            try {
                Runnable task = queue.poll(1, TimeUnit.SECONDS);
                if (task != null) {
                    task.run();
                }
            } catch (InterruptedException e) {
                // 阻塞方法抛出 InterruptedException 时会清除中断标志，必须恢复，否则 while 条件感知不到
                Thread.currentThread().interrupt();
            }
        }
        log.info("polling worker stopped, thread={}", Thread.currentThread().getName());
    }
}
```

**追问链**

1. **catch 到 InterruptedException 后为什么要再调用一次 `interrupt()`？**
   这里的 `poll` 因中断抛异常时会清除标志。方法允许时可向上抛出异常。这里 `Runnable.run()` 不能直接抛出该受检异常，恢复标志后，下一次循环检查就会退出。只记录日志后继续阻塞，会漏掉这次停止请求。
2. **`interrupt()` 能打断一个正在读 socket 的线程吗？**
   - 平台线程上的传统 `java.net.Socket` 读写不响应中断。
   - NIO 的 `InterruptibleChannel` 会被关闭并抛出 `ClosedByInterruptException`。
   - 虚拟线程上，阻塞在 `Socket` / `ServerSocket` / `DatagramSocket` 操作中时，中断会唤醒线程并关闭 socket（JEP 444 的规定）。
3. **sleep 和 wait 的区别？**
   调用 `obj.wait()` 时必须持有 obj 的监视器，等待期间释放的也只有这把锁。`sleep()` 不释放任何锁。`wait()` 可能被虚假唤醒，必须放在 while 循环里判断条件。

---

### 03-34 调 run 和调 start 差在哪？main 返回后后台任务还能跑吗？

> ★★ ｜ 资深

**考察意图**　能否判断线程的启动、异常边界和进程退出条件。

**30 秒版回答**

对普通平台线程，直接调 run 是在当前调用栈执行。调用 start 才安排新线程独立执行，同一线程对象只能启动一次。最后一个存活的非守护线程结束后，JVM 可以开始正常关闭。虚拟线程始终是守护线程，主流程要显式等重要任务完成。

**深入剖析**

```java
class ThreadBoundary {
    public static void main(String[] args) throws InterruptedException {
        Thread owner = Thread.currentThread();
        Thread worker = Thread.ofPlatform().unstarted(
                () -> System.out.println(Thread.currentThread() == owner));
        System.out.println(worker.isAlive());
        worker.run();
        worker.start();
        worker.join();
        System.out.println(worker.isAlive());
        System.out.println(Thread.ofVirtual().unstarted(() -> {}).isDaemon());
    }
}
```

本机 OpenJDK 25 编译运行输出

```text
false
true
false
false
true
```

`isAlive()` 只描述已启动且尚未终止的区间。启动前和结束后都是 false。平台线程与虚拟线程还存在一个容易忽略的区别，直接调用虚拟线程的 `run()` 不执行任务。参见 [Thread API](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.html)。

**追问链**

1. **主线程 try 包住 start 就能捕获子线程异常吗？** 只能捕获启动调用自身的失败。工作线程有独立调用栈，未捕获异常通常终止该线程。要向提交者传递失败，用 Future.get 并检查 ExecutionException 的 cause。join 等结束但不转交异常。
2. **sleep(0) 能保证另一个线程先跑吗？** 不能。`Thread.yield()` 也只提供调度提示。两者都不释放持有的监视器，也不建立发布关系。等一个确定事件用 join、锁存器或 Future。需要释放监视器并等待条件时用 `wait`，`notify` 和 `notifyAll` 的选取规则见 03-25。
3. **并发一定并行吗？** 单核也能交替推进多个任务。并行需要多个任务在同一时刻真正执行。平台线程与内核调度见 <a href="../08-计算机基础/38-操作系统.md#38-01-进程和线程有什么区别java-线程和操作系统的线程是什么关系">38-01</a>、<a href="../08-计算机基础/38-操作系统.md#38-05-linux-是怎么调度进程的cfs-和-eevdf-是什么">38-05</a>，虚拟线程见 03-22。
4. **把刷日志的线程设为守护线程，退出前能写完吗？** 没有保证。`new Thread(task)` 默认继承创建者的守护属性，平台线程要在 `start()` 前调用 `setDaemon`，运行中修改会抛 `IllegalThreadStateException`。虚拟线程始终是守护线程。需要保证的写入应由主流程等待完成并检查结果。

**追问　构造 Runnable、Callable、Thread 和真正启动线程有什么区别？**

继承 `Thread` 并重写 `run()` 会把任务和线程绑在一起。要启动新线程需调用 `start()`，直接调用重写的 `run()` 只在当前线程执行。若重写后没有调用 `super.run()`，构造时传入的 `Runnable` 不会自动执行。

`Runnable` 描述一段工作，`Callable` 还能返回结果和抛出受检异常。`FutureTask` 可把后者包装成可执行且能取结果的任务。提交给执行器后可能复用已有工作线程，不能按任务数推算新建的系统线程数。

以 Linux 上的 OpenJDK 25 平台线程为例，`new Thread(task)` 先构造 Java 对象。`start()` 经 `start0` 进入 [JVM_StartThread](https://github.com/openjdk/jdk/blob/jdk-25%2B36/src/hotspot/share/prims/jvm.cpp#L2543)，HotSpot 创建原生线程结构，经 [pthread_create](https://github.com/openjdk/jdk/blob/jdk-25%2B36/src/hotspot/os/linux/os_linux.cpp#L989) 建立系统线程，完成初始化和关联后让它进入 Java 执行路径。何时获得 CPU 由调度决定。虚拟线程由调度器挂载到载体线程，不需要每次都创建一个系统线程。

**追问　怎么区分线程存活、任务完成和任务成功？**

OpenJDK 25 的平台线程实现用 `eetop != 0` 判断存活，虚拟线程按自身状态判断。两者都不代表此刻占着 CPU。本机用锁存器让线程停在任务中间，启动前、等待中、`join` 后依次读到 `false、true、false`。本机 JDK 21、25 上预置中断后调用 `Thread.yield()`，标志仍在，接着调用 `Thread.sleep(0)` 则抛出 `InterruptedException` 并清除标志。

**验证多个线程对 volatile 变量做 `i++` 时，能用 `Thread.activeCount()` 判断大家都算完了吗？** 它只估计当前线程组及子组中存活的平台线程数，可能含有无关线程，也不含虚拟线程。应对每个已启动的线程执行无参 `join()`，或检查每个任务的 `Future.get()`，再比较计数。限时 `join(1L)` 也可能因超时返回，本机让任务等待锁存器，返回后目标线程仍然存活。

**任务已经执行到最后一行，为什么线程仍存活？** 本机 JDK 21 和 25 上，主线程持有目标平台线程对象的监视器，再启动目标线程。目标任务只做一次 `countDown()`。主线程收到信号后仍持锁，观察到目标线程为 `BLOCKED` 且 `isAlive()` 为 true。退出同步块并 `join()` 后为 false。平台线程的终止通知需要取得自身监视器，可能卡在收尾阶段。`isAlive()` 本身只读取存活标记。业务同步请选独立锁对象。

独立线程的未捕获异常可以交给 `UncaughtExceptionHandler` 记录。对 `submit` 提交的任务，异常通常被包装进 `Future`，提交者要检查结果。本机让两种任务各抛一次异常，前者进入处理器，后者通过 `get()` 的 `ExecutionException.getCause()` 取得原异常。其他非守护线程仍存活时，一条工作线程失败不会自动让整个 JVM 退出。工作线程自己打开的文件或连接应在任务内用 `try-with-resources` 关闭。提交者超时或取消后任务可能仍在使用资源，不能只靠提交者的 finally 清理。

---

### 03-25 wait / notify 的原理是什么？为什么必须写在 synchronized 里、必须用 while 判断？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：现在业务代码很少直接写 wait / notify，但它是理解 Condition、阻塞队列和"丢失唤醒"的基础。面试官想确认你讲得出三条规则背后的原因，而不是只背规则。

**30 秒版回答**

- 每个对象的 monitor 除了"谁持有锁"之外，还维护两个集合：**入口队列**（抢不到锁的线程，状态 BLOCKED）和**等待集合**（无期限等待为 WAITING，有期限等待为 TIMED_WAITING，见 03-04）。
- `wait()` 做三件事：把当前线程放进等待集合、**释放 monitor**、挂起。被唤醒后要**重新抢到 monitor** 才能从 `wait()` 返回。
- `notify()` 只是把等待集合里的一个线程挪到入口队列。调用 `notify()` 的线程不会立刻让出锁，要等它退出 synchronized，被唤醒的线程才有机会运行。
- **必须在 synchronized 里**：判断条件和调用 `wait()` 必须是原子的，否则会丢失唤醒。调用者必须持有接收对象的监视器，否则抛 `IllegalMonitorStateException`。JVM 不会检查业务条件是否也在同一把锁内判断。
- **必须用 while**：线程从 `wait()` 返回时，条件不一定成立。原因有三个：被 `notifyAll()` 一起唤醒的其他线程先把条件消费掉了；`notify()` 唤醒的是等另一个条件的线程；操作系统层面允许虚假唤醒。
- **优先用 notifyAll**：一个 monitor 只有一个等待集合，生产者和消费者混在一起，`notify()` 可能叫醒同类，造成所有线程都在等。需要精确唤醒时用 `Condition`，见 03-08。

**深入剖析**

```mermaid
flowchart TD
    A["入口队列<br/>抢不到 monitor 的线程，BLOCKED"] -->|"抢到 monitor"| B["持有者<br/>正在 synchronized 里执行"]
    B -->|"wait()：释放 monitor 并挂起"| C["等待集合<br/>WAITING / TIMED_WAITING"]
    C -->|"notify / notifyAll / 中断 / 超时"| A
    B -->|"退出 synchronized"| D["释放 monitor<br/>入口队列里的线程开始竞争"]
```

**不加锁为什么会丢失唤醒**。假设允许这样写：

```java
// 错误示意：判断和等待之间没有锁保护
if (queue.isEmpty()) {
    // ← 此时生产者放入元素并调用 notify()，但还没有线程在等，这次通知白发了
    lock.wait(); // 消费者开始等待，再也没有人来唤醒它
}
```

消费者"看到队列为空"和"开始等待"之间有一个窗口，生产者的通知如果落在这个窗口里就丢了。把判断、等待、修改条件、通知全部放进同一把锁里，这个窗口才会消失。

用 wait / notifyAll 写的有界缓冲区，本机 JDK 25 运行过：3 个生产者各放入 1000 个数、2 个消费者取出，结果 `消费条数=3000，期望=3000；数值之和=1501500，期望=1501500`。

```java
/** 用 wait / notifyAll 实现的有界缓冲区 */
static final class BoundedBuffer<T> {
    private final Queue<T> queue = new ArrayDeque<>();
    private final int capacity;

    BoundedBuffer(int capacity) { this.capacity = capacity; }

    synchronized void put(T item) throws InterruptedException {
        while (queue.size() == capacity) {   // 必须是 while：被唤醒后条件可能又不成立
            wait();                          // 释放 monitor，进入等待集合
        }
        queue.add(item);
        notifyAll();                         // 生产者和消费者等在同一个集合里，只能全部唤醒
    }

    synchronized T take() throws InterruptedException {
        while (queue.isEmpty()) {
            wait();
        }
        T item = queue.remove();
        notifyAll();
        return item;
    }
}
```

`sleep`、`wait`、`park` 三者经常放在一起问：

| 维度 | `Thread.sleep` | `Object.wait` | `LockSupport.park` |
| --- | --- | --- | --- |
| 是否需要持有锁 | 不需要 | 必须持有该对象的 monitor | 不需要 |
| 是否释放锁 | 不释放任何锁 | 释放这个对象的 monitor | 不释放任何锁 |
| 怎么唤醒 | 超时、中断 | notify、notifyAll、超时、中断 | unpark、超时、中断 |
| 能否指定唤醒谁 | 不涉及 | 不能，由 JVM 选 | 能，`unpark(thread)` |
| 对中断的反应 | 抛 `InterruptedException` | 抛 `InterruptedException` | 直接返回，不抛异常 |
| 先唤醒后等待 | 不涉及 | 通知丢失 | 不丢，许可会留着，见 03-26 |

**追问链**

1. **`notify()` 之后，被唤醒的线程马上就运行吗？**
   不会。它只是从等待集合进了入口队列，还要等通知方退出 synchronized，再和其他线程竞争 monitor。所以 `notify()` 写在同步块的开头还是结尾，对被唤醒线程的运行时机没有区别。
2. **只用 `notify()` 会出什么问题？**
   缓冲区容量为 1，两个生产者、两个消费者。某一时刻两个消费者和一个生产者都在等待集合里，另一个生产者放入元素后 `notify()` 恰好唤醒了那个生产者，它发现缓冲区已满又去等待。此时没有任何线程会再发通知，四个线程全部永久等待。这种问题没有死锁的环路，jstack 也不会提示，只能看到所有线程都是 WAITING。
3. **`wait(timeout)` 返回后，怎么知道是超时还是被唤醒？**
   区分不了，返回值是 void。要自己记录截止时间，在 while 循环里重新计算剩余等待时间。`Condition.awaitNanos` 会返回剩余时间，这是它比 `wait` 好用的地方之一。
4. **虚拟线程里用 synchronized 加 wait 有问题吗？**
   JDK 21 到 23，虚拟线程在 synchronized 块里阻塞（包括 `wait()`）会把载体线程一起占住。JDK 24 的 JEP 491 解决了这个问题，阻塞时虚拟线程可以正常卸载。迁移注意事项见 03-23。

**生产实践 / 踩坑**

- 新代码不要再手写 wait / notify。生产者消费者用 `BlockingQueue`，等一组任务完成用 `CountDownLatch` 或 `CompletableFuture`，自定义条件等待用 `ReentrantLock` 加 `Condition`。手写版本最常见的错误就是上面三条规则漏了一条。
- **不要在公开的对象上 wait**，比如 `this` 或者一个对外暴露的字段。外部代码可以对同一个对象调用 `notifyAll()` 或者长时间持有它的锁，干扰你的等待逻辑。用一个私有的 `final Object lock`。
- 排查时看到大量线程 `WAITING (on object monitor)`，先在 jstack 里找它们等的是哪个对象，再找谁应该调用 `notify`。常见原因是通知方因为异常提前退出，没有走到通知那一行。通知要放在 finally 能覆盖的位置。

---

## 三、锁

### 03-28 synchronized 锁的到底是什么？锁对象怎么选？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：能否准确判断两段代码是否互斥。线上"加了锁还是不安全"的问题，多数是锁错了对象。

**30 秒版回答**

- synchronized 锁的是**对象**，不是代码。两段代码是否互斥，只看它们锁的是不是同一个对象。
- 实例同步方法锁 `this`，静态同步方法锁当前类的 `Class` 对象，同步代码块锁括号里的对象。
- 锁只约束同样去抢这把锁的线程。没加锁的方法照样能读写同一份数据，所以**读和写都要加锁**。
- 锁对象的首选写法是 `private final Object lock = new Object()`：`final` 保证不会被换掉，`private` 保证外部代码抢不到。
- 不要锁 `Integer`、字符串常量这类会被共享的对象，也不要锁会被重新赋值的字段。

**深入剖析**

下面的程序让线程 A 持锁不放，再看线程 B 能不能进入（JDK 25 实测）：

```java
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/** 验证两段同步代码是否互斥：先让 A 持锁不放，再看 B 能不能进去 */
public class LockTargetDemo {
    static class Service {
        synchronized void instanceMethod(Runnable body) { body.run(); }

        static synchronized void staticMethod(Runnable body) { body.run(); }

        void thisBlock(Runnable body) { synchronized (this) { body.run(); } }

        void classBlock(Runnable body) { synchronized (Service.class) { body.run(); } }

        void plainMethod(Runnable body) { body.run(); }
    }

    interface Call { void run(Runnable body); }

    public static void main(String[] args) throws Exception {
        Service a = new Service();
        Service b = new Service();
        check("同一实例：同步方法 vs synchronized(this)", a::instanceMethod, a::thisBlock);
        check("不同实例：同步方法 vs 同步方法", a::instanceMethod, b::instanceMethod);
        check("静态同步方法 vs synchronized(Service.class)", Service::staticMethod, a::classBlock);
        check("静态同步方法 vs 实例同步方法", Service::staticMethod, a::instanceMethod);
        check("同步方法 vs 普通方法", a::instanceMethod, a::plainMethod);

        Integer small1 = 100;
        Integer small2 = 100;
        check("两个 Integer 变量，值都是 100", r -> { synchronized (small1) { r.run(); } },
                r -> { synchronized (small2) { r.run(); } });
        String key1 = new String("order-1");
        String key2 = new String("order-1");
        check("两个内容相同的 String 对象", r -> { synchronized (key1) { r.run(); } },
                r -> { synchronized (key2) { r.run(); } });
    }

    private static void check(String name, Call first, Call second) throws InterruptedException {
        CountDownLatch holding = new CountDownLatch(1);
        CountDownLatch release = new CountDownLatch(1);
        CountDownLatch entered = new CountDownLatch(1);
        Thread holder = new Thread(() -> first.run(() -> {
            holding.countDown();
            awaitQuietly(release);
        }));
        holder.start();
        holding.await();
        Thread visitor = new Thread(() -> second.run(entered::countDown));
        visitor.start();
        boolean gotIn = entered.await(300, TimeUnit.MILLISECONDS);
        System.out.println(name + " -> " + (gotIn ? "不互斥" : "互斥"));
        release.countDown();
        holder.join();
        visitor.join();
    }

    private static void awaitQuietly(CountDownLatch latch) {
        try {
            latch.await();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
```

```text
同一实例：同步方法 vs synchronized(this) -> 互斥
不同实例：同步方法 vs 同步方法 -> 不互斥
静态同步方法 vs synchronized(Service.class) -> 互斥
静态同步方法 vs 实例同步方法 -> 不互斥
同步方法 vs 普通方法 -> 不互斥
两个 Integer 变量，值都是 100 -> 互斥
两个内容相同的 String 对象 -> 不互斥
```

最后两行说明了为什么不能拿包装类型和字符串当锁：

- `Integer` 在 -128 到 127 之间有缓存，两个毫不相干的业务只要值相同，就会抢同一把锁。
- 两个内容相同的 `String` 可能是不同的对象，按订单号加锁时根本锁不住。

常见的锁对象错误：

| 写法 | 问题 | 改法 |
| --- | --- | --- |
| `synchronized (count) { count++; }`，`count` 是 `Integer` | `count++` 会让字段指向另一个对象，锁也跟着换了。8 个线程各加 20 万次，实测结果不等于 160 万 | 锁一个 `private final` 对象 |
| `synchronized ("LOCK")` | 字符串常量在整个 JVM 里共享，可能和第三方库抢同一把锁 | 同上 |
| `synchronized (orderId)` | 内容相同的字符串不一定是同一个对象 | 用按键分段的锁，见 03-32 |
| 用实例锁保护静态变量 | 每个实例一把锁，互相不排斥 | 锁 `Class` 对象或静态的 `final` 锁 |
| `synchronized (this)`，且对象会暴露给外部 | 外部代码也能锁这个对象，长期不放就会卡住内部逻辑 | 用私有锁对象 |

`Integer`、`Optional`、`LocalDate` 等属于基于值的类（value-based class）。JDK 16 起（JEP 390），`javac` 会对锁它们的代码给出警告。运行期可以用 `-XX:+UnlockDiagnosticVMOptions -XX:DiagnoseSyncOnValueBasedClasses=2` 打印出具体的加锁位置（JDK 25 实测）。

**追问链**

1. **两个线程能同时执行同一个对象的两个 synchronized 方法吗？**
   两个都是实例方法时不能，它们锁的都是 `this`。一个静态、一个实例时可以，锁的是两个不同的对象。
2. **子类重写了父类的 synchronized 方法，还有锁吗？**
   没有。`synchronized` 不属于方法签名，不会被继承，子类要自己加。如果子类方法里调用 `super.xxx()`，执行父类方法期间会加锁，锁的还是同一个 `this`。
3. **同步块里抛了异常，锁会释放吗？**
   会，见 03-05 的异常路径 `monitorexit`。但要注意数据：锁释放时，修改可能只做了一半，其他线程会看到不一致的状态。应该先算好结果，最后再一次性赋值。
4. **锁对象是 null 会怎样？**
   执行到同步块时抛 `NullPointerException`。
5. **构造方法能加 synchronized 吗？**
   不能，编译报错。构造期间对象还没有发布，正常情况下没有其他线程能访问它；真正要防的是构造期间 `this` 逃逸，见 03-02。

---

### 03-29 synchronized 如何保证原子性、可见性和有序性？它能禁止重排序吗？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解"有序性"的准确含义。很多人能背出 synchronized 保证三大特性，却解释不了 DCL 为什么还要加 volatile。

**30 秒版回答**

- **原子性**：持锁线程可以被调度器暂停，但仍持有监视器。只要持续持锁，遵守同一把锁的其他线程就进不来。对锁对象调用 `wait()` 会暂时释放它，等待前要先恢复共享状态的约束。异常退出同步块也不会回滚已写的数据。
- **可见性**：解锁 happens-before 之后对**同一把锁**的加锁。前一个线程在解锁前的所有写入，后一个线程加锁后都能看到。
- **有序性**：抢同一把锁的临界区之间是串行的，所以从持锁线程的角度看，结果和按顺序执行一样。
- 但它**不禁止同步块内部的重排序**。没有加锁就去读的线程，可能看到重排后的中间状态，这正是 DCL 需要 volatile 的原因。

**深入剖析**

| 问题 | synchronized | volatile |
| --- | --- | --- |
| 复合操作（如 `i++`）的原子性 | 保证 | 不保证 |
| 可见性 | 保证，前提是读写双方用同一把锁 | 保证，针对该变量的读写 |
| 块内普通读写能否重排 | 能，只要单线程语义不变 | 不适用 |
| 块内的写能否重排到解锁之后 | 不能 | 不适用 |
| 会不会阻塞线程 | 会 | 不会 |

用 DCL 说明有序性的边界：

```java
if (instance == null) {                 // ① 没有加锁的读
    synchronized (Singleton.class) {
        if (instance == null) {
            instance = new Singleton(); // ② 分配内存、执行构造、引用赋值
        }
    }
}
return instance;
```

②里的"执行构造"和"引用赋值"可以重排。对同样持锁的线程没有影响，因为它们要等解锁后才能进来。但①处的读没有加锁，和②之间不存在 happens-before 关系，可能拿到一个还没构造完的对象。给 `instance` 加上 `volatile` 就补上了这条关系，详见 03-03。

**追问链**

1. **只在写方法上加锁，读方法不加，可以吗？**
   不可以。读线程没有加锁，和写线程之间就没有 happens-before 关系，可能一直读到旧值。`long` 和 `double` 的普通读写在规范上还允许拆成两次 32 位操作。要么读也加锁，要么把字段声明为 `volatile`。
2. **加锁时会清空工作内存、从主内存重新读吗？**
   这是旧版内存模型的描述方式。JSR-133（JDK 5）之后的规范只定义 happens-before，不要求"刷新全部缓存"。硬件上靠缓存一致性协议和内存屏障实现。
3. **锁一个别人都不用的新对象，能保证可见性吗？**
   不能。`synchronized (new Object()) {}` 没有其他线程和它配对，不产生任何跨线程的 happens-before 关系，JIT 还可以把它整个消除。
4. **已经用了 synchronized，里面的字段还要加 volatile 吗？**
   所有访问都在同一把锁里就不需要。只要存在一处锁外的读，就需要。

---

### 03-05 synchronized 的底层实现与锁状态演进（JDK 25 视角）

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：能否讲清 synchronized 从字节码到对象头再到 ObjectMonitor 的实现；知识是否停留在 JDK 8。

**30 秒版回答**

- 字节码层：同步代码块编译为 `monitorenter` / `monitorexit`，异常路径上还有一条 `monitorexit`，保证锁一定释放；同步方法靠方法访问标志 `ACC_SYNCHRONIZED`。
- 以使用传统对象头且未启用独立监视器表的 HotSpot 为例，Mark Word 的低 2 位标记状态：`01` 无锁，`00` 轻量级锁，`10` 重量级锁（指向 ObjectMonitor），`11` GC 标记。
- **偏向锁已经不存在了**：JDK 15 默认关闭并废弃（JEP 374），JDK 18 移除。在 JDK 18 上加 `-XX:+UseBiasedLocking` 会提示"support was removed in 18.0"（已核对）。所以"无锁 → 偏向锁 → 轻量级锁 → 重量级锁"是 JDK 8 时代的答案。
- JDK 21 / 25 的实际路径：**无锁 → 轻量级锁 → 重量级锁**。轻量级锁的实现也换了：JDK 21 默认 `LockingMode=1`（传统栈上锁记录），JDK 24 / 25 默认 `LockingMode=2`（基于线程私有 lock-stack 的新实现，切换发生在 JDK 23）（已核对 `-XX:+PrintFlagsFinal`）。JDK 26 起这个参数不再允许用户设置（JDK-8359437）。
- 单次竞争失败未必马上膨胀。快速路径未能获得锁时，虚拟机可能先重试。竞争持续或持锁线程调用 `wait()` 时可能膨胀为 ObjectMonitor，争用线程仍拿不到锁时可能挂起。

**深入剖析**

64 位 HotSpot 使用传统对象头且未启用独立监视器表时的 Mark Word：

| 状态 | 高位内容 | 低 2 位 |
| --- | --- | --- |
| 无锁 | identity hashCode（31 位）、分代年龄（4 位） | 01 |
| 轻量级锁 | JDK 21：指向栈上锁记录的指针；JDK 23+：保留原内容，只改锁标志位 | 00 |
| 重量级锁 | 指向 ObjectMonitor 的指针 | 10 |
| GC 标记 | GC 使用 | 11 |

JDK 25 的紧凑对象头（JEP 519，需 `-XX:+UseCompactObjectHeaders` 显式开启，默认关闭，已核对；JDK 27 起默认开启，JEP 534）把对象头压缩到 8 字节，锁标志位仍在 Mark Word 低位，但具体布局有变化。

**为什么旧实现要在栈上保存 Mark Word？** [JDK 21 的传统栈锁路径](https://github.com/openjdk/jdk/blob/jdk-21%2B35/src/hotspot/share/runtime/synchronizer.cpp#L493)把原标记保存在栈上的锁记录里，尝试用指向该记录的指针替换对象头。这样不会丢失已经写入的哈希值、分代年龄等信息。正常解锁且未膨胀时，再把原标记换回。新轻量级锁在对象头只更新锁标志，用线程的锁栈记录持有关系。

锁状态流转（以下用新轻量级锁示意，省略重入和重试）：

```mermaid
stateDiagram-v2
    state "无锁 01" as Unlocked
    state "轻量级锁 00" as Light
    state "重量级锁 10" as Heavy
    [*] --> Unlocked
    Unlocked --> Light : CAS 修改锁标志位成功
    Light --> Unlocked : 解锁时 CAS 还原
    Light --> Heavy : 其他线程竞争 / 调用 wait()
    Heavy --> Unlocked : 空闲后被异步回收 deflation
```

重量级锁（ObjectMonitor）的三元模型：

```mermaid
flowchart TD
    T(["竞争线程"]) -->|"自旋失败后入队<br/>重试仍失败才 park"| EQ["入口队列<br/>JDK 25 的 _entry_list"]
    EQ -->|"抢到锁后出队"| OWNER["_owner<br/>当前持锁线程<br/>_recursions 记录重入次数"]
    OWNER -->|"调用 wait()：释放锁"| WS["_WaitSet<br/>等待集"]
    WS -->|"notify() / notifyAll()"| EQ
    OWNER -.->|"完全释放后按需唤醒候选者"| EQ
```

`cxq` / `EntryList` 是 JDK 24 及以前的结构。JDK 25 把两者合并成一个 `_entry_list`（JDK-8343840，已核对源码），唤醒顺序也随之改变，但"入口队列 + owner + WaitSet"这个模型没有变。抢锁失败后的完整过程和各版本实测见 03-30。

JIT 层面还有两项优化：

- **锁消除**：JIT 能证明锁对象不会被其他线程访问时，有机会去掉同步操作。例如只在方法内拼接、最后返回字符串的 `StringBuffer`。仅看见局部变量就断定能消除并不可靠，调用方可能把对象传给了会保存引用的回调。
- **锁粗化**：JIT 可能合并对同一对象的相邻加锁区间，减少反复进出监视器的开销。不能据此假定循环只加一次锁。手动把锁提到循环外还会延长连续持锁时间，改变其他线程可插入操作的时机。

**追问链**

1. **为什么要移除偏向锁？**
   JEP 374 的理由：偏向锁的收益来自"无竞争的同步"，这在早期使用 `Vector`、`Hashtable` 的代码里很常见，而现代代码大多改用无同步的集合或 `java.util.concurrent`；同时撤销偏向需要等到安全点，实现复杂，维护成本超过了收益。
2. **锁会降级吗？**
   使用过程中不会从重量级锁退回轻量级锁。但空闲的 ObjectMonitor 会被回收（deflation），对象回到无锁状态，JDK 15 起这项工作由专门的 MonitorDeflationThread 异步完成。
3. **synchronized 的可重入是怎么实现的？**
   重量级锁用 ObjectMonitor 的 `_recursions` 计数。轻量级锁在传统实现里多压一条锁记录，在新实现里往 lock-stack 里重复压入同一个对象。
4. **synchronized 等锁时能响应中断吗？**
   不能，线程处于 BLOCKED 状态。需要可中断的等待，请用 `ReentrantLock.lockInterruptibly()`。
5. **wait / notify 为什么必须在 synchronized 里调用？**
   它们操作的是 monitor 的 WaitSet，必须先持有 monitor，否则抛 `IllegalMonitorStateException`。这也避免了"检查条件"和"进入等待"之间被插入 notify 而造成的丢失唤醒（lost wake-up）。

**架构师加分点**

- 在 JDK 21 到 23 上，虚拟线程在 synchronized 块内阻塞会钉住（pin）载体线程；JDK 24 起（JEP 491）这个问题已解决。迁移虚拟线程时必须先确认 JDK 版本，见 03-23。
- 面试中如果面试官仍按"偏向锁"提问，可以先按 JDK 8 回答，再补一句"JDK 18 之后已移除"，并说明移除原因。这比只会背 JDK 8 的答案更有区分度。

---

### 03-30 线程抢 synchronized 失败后发生了什么？唤醒顺序是怎样的？

> ★★★ ｜ 资深 / 架构师 ｜ 中频，区分度高

**考察意图**：对 ObjectMonitor 的理解能不能落到"入队、阻塞、唤醒、重新竞争"的完整过程，是否分得清不同版本的行为。

**30 秒版回答**

- 以 JDK 25 默认配置下的平台线程为例。快速路径失败后，运行时还能重试轻量级加锁。遇到持续竞争时，线程会在膨胀后的 ObjectMonitor 上尝试加锁和**自适应自旋**。入队后还要再试，仍抢不到才 park。
- 持锁线程解锁时，先释放锁，再唤醒一个候选线程。候选线程醒来后要**重新竞争**，锁不是直接交给它的，所以可能被刚到的线程抢先。这就是 synchronized 非公平的来源。
- 唤醒候选线程的顺序和版本有关：在"依次排队、一次性释放"的实验里，JDK 8 到 24 是**后来的先拿到**，JDK 25 改为**先来的先拿到**。规范从未承诺顺序，代码不能依赖它。
- 除了竞争，调用 `wait()` 也会膨胀。JDK 21 及以前，持锁期间第一次计算 `identityHashCode` 同样会膨胀，JDK 24 / 25 不会。

**深入剖析**

JDK 25 默认配置下两个平台线程竞争同一把锁的主要路径，省略重入和监视器回收。

```mermaid
flowchart TD
    A["monitorenter"] --> B{"轻量级加锁成功？<br/>包括慢路径重试"}
    B -->|"是"| OWN["持有锁，执行同步块"]
    B -->|"否"| C["膨胀或使用已有 ObjectMonitor"]
    C --> D{"尝试加锁、按需自旋<br/>是否成功？"}
    D -->|"是"| OWN
    D -->|"否"| E["加入 _entry_list"]
    E --> G{"再次尝试加锁"}
    G -->|"失败"| F["park，等待唤醒"]
    F -->|"返回后重试，必要时自旋"| G
    G -->|"成功，移出队列"| OWN
    OWN --> H["完全释放锁后<br/>按需唤醒候选线程"]
    H -.->|"unpark"| F
```

核对 OpenJDK 25 的 `LightweightSynchronizer::enter`，慢路径会调用 `fast_lock_try_enter`。只有启用 `UseObjectMonitorTable` 才会继续尝试 `fast_lock_spin_enter`，本机该开关默认为 false。因此要区分轻量级加锁的重试与膨胀后的自适应自旋。

**为什么入队后还要再试？** 持锁者可能在竞争线程入队期间已经解锁，没看到需要唤醒的节点。`ObjectMonitor::enter_internal` 在 park 前再次调用 `try_lock`，避免锁已空闲却一直等通知。被唤醒后若抢锁失败，还可以再自旋，然后回到检查循环。

直接读取 Mark Word，可以看到每一步的锁状态：

```java
import java.lang.reflect.Field;
import java.util.concurrent.CountDownLatch;
import sun.misc.Unsafe;

/** 直接读对象头的 Mark Word，观察加锁前后低位的变化 */
public class MarkWordDemo {
    private static final Unsafe UNSAFE = loadUnsafe();

    public static void main(String[] args) throws Exception {
        Object lock = new Object();
        print("刚创建", lock);
        synchronized (lock) {
            print("单线程加锁", lock);
            synchronized (lock) {
                print("同线程重入", lock);
            }
        }
        print("释放后", lock);

        Object hashed = new Object();
        int hash = System.identityHashCode(hashed);
        synchronized (hashed) {
            print("算过哈希再加锁", hashed);
        }
        System.out.println("哈希值不变: " + (hash == System.identityHashCode(hashed)));

        Object hashInside = new Object();
        synchronized (hashInside) {
            System.identityHashCode(hashInside);
            print("持锁时首次算哈希", hashInside);
        }

        Object waited = new Object();
        synchronized (waited) {
            waited.wait(10);
            print("调用过 wait()", waited);
        }

        Object contended = new Object();
        CountDownLatch started = new CountDownLatch(1);
        Thread rival = new Thread(() -> {
            started.countDown();
            synchronized (contended) {
                // 只为制造竞争
            }
        });
        synchronized (contended) {
            rival.start();
            started.await();
            while (rival.getState() != Thread.State.BLOCKED) {
                Thread.sleep(1);
            }
            print("有线程在等锁", contended);
        }
        rival.join();
    }

    private static void print(String stage, Object target) {
        long mark = UNSAFE.getLong(target, 0L);
        String low3 = Long.toBinaryString((mark & 0b111) | 0b1000).substring(1);
        System.out.println(stage + " -> 低 3 位 " + low3 + "，" + describe(low3));
    }

    private static String describe(String low3) {
        if ("101".equals(low3)) {
            return "可偏向 / 已偏向";
        }
        switch (low3.substring(1)) {
            case "01": return "无锁";
            case "00": return "轻量级锁";
            case "10": return "重量级锁";
            default: return "GC 标记";
        }
    }

    private static Unsafe loadUnsafe() {
        try {
            Field field = Unsafe.class.getDeclaredField("theUnsafe");
            field.setAccessible(true);
            return (Unsafe) field.get(null);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(e);
        }
    }
}
```

JDK 25 实测输出（JDK 24 起使用 `Unsafe` 会额外打印弃用警告，这里省略）：

```text
刚创建 -> 低 3 位 001，无锁
单线程加锁 -> 低 3 位 000，轻量级锁
同线程重入 -> 低 3 位 000，轻量级锁
释放后 -> 低 3 位 001，无锁
算过哈希再加锁 -> 低 3 位 000，轻量级锁
哈希值不变: true
持锁时首次算哈希 -> 低 3 位 000，轻量级锁
调用过 wait() -> 低 3 位 010，重量级锁
有线程在等锁 -> 低 3 位 010，重量级锁
```

同一段代码在不同版本上的差异：

| 场景 | JDK 8（关闭偏向延迟） | JDK 17 / 21 | JDK 24 / 25 |
| --- | --- | --- | --- |
| 刚创建 | `101` 可偏向 | `001` 无锁 | `001` 无锁 |
| 单线程加锁 | `101` 偏向锁 | `000` 轻量级锁 | `000` 轻量级锁 |
| 算过哈希再加锁 | `000`，不能再偏向 | `000` | `000` |
| 持锁时首次算哈希 | `010` 重量级锁 | `010` 重量级锁 | `000` 仍是轻量级锁 |
| `wait()` 或有线程在等锁 | `010` | `010` | `010` |

JDK 8 一列加了 `-XX:BiasedLockingStartupDelay=0`。JDK 8 默认在 JVM 启动约 4 秒后才启用偏向锁，不加这个参数时，刚创建的对象是 `001`。

"持锁时首次算哈希"的差异来自轻量级锁实现的变化。旧实现把 Mark Word 换成了指向栈上锁记录的指针，对象头里没有地方写哈希，只能膨胀。新实现只改锁标志位，哈希可以直接写进对象头。

再看唤醒顺序，让 6 个线程依次排队等同一把锁：

```java
import java.util.ArrayList;
import java.util.List;

/** 让 6 个线程依次排队等同一把锁，观察释放后的获得顺序 */
public class WakeOrderDemo {
    public static void main(String[] args) throws Exception {
        Object lock = new Object();
        List<Integer> order = new ArrayList<>();
        List<Thread> threads = new ArrayList<>();
        synchronized (lock) {
            for (int i = 1; i <= 6; i++) {
                int id = i;
                Thread t = new Thread(() -> {
                    synchronized (lock) {
                        order.add(id);
                    }
                });
                t.start();
                threads.add(t);
                while (t.getState() != Thread.State.BLOCKED) {
                    Thread.sleep(1);
                }
                Thread.sleep(50);   // 等它自旋结束，真正进入队列
            }
        }
        for (Thread t : threads) {
            t.join();
        }
        System.out.println("排队顺序: [1, 2, 3, 4, 5, 6]");
        System.out.println("获得顺序: " + order);
    }
}
```

JDK 25 的输出：

```text
排队顺序: [1, 2, 3, 4, 5, 6]
获得顺序: [1, 2, 3, 4, 5, 6]
```

JDK 8、17、21、24 上的获得顺序都是 `[6, 5, 4, 3, 2, 1]`（每个版本各跑 3 次，结果一致）。原因在队列结构：

- **JDK 24 及以前**：新线程压到 `cxq` 的头部（后进先出）。解锁时如果 `EntryList` 为空，就把 `cxq` 整体转过去，从头部开始唤醒，所以后来的先醒。
- **JDK 25**：JDK-8343840 重写了队列，合并成一个 `_entry_list`，从尾部挑选候选线程，也就是先进先出。

**追问链**

1. **JDK 25 改成先进先出，synchronized 就是公平锁了吗？**
   不是。改的只是"唤醒谁"。被唤醒的线程仍要重新竞争，正在运行的新线程可以插队。需要公平就用 `new ReentrantLock(true)`。
2. **为什么不直接把锁交给被唤醒的线程？**
   唤醒一个线程要经过操作系统调度，这段时间锁会空着。允许正在运行的线程先抢，吞吐更高，代价是等待时间不均匀，个别线程可能等很久。
3. **为什么要先自旋再 park？**
   park 和 unpark 涉及系统调用和线程切换，开销通常远大于很短的临界区。临界区很短时，自旋一会儿就能拿到锁；临界区很长时自旋只会浪费 CPU，所以要根据历史结果自适应。
4. **没有竞争，轻量级锁也会膨胀吗？**
   会。除了 `wait()`，JDK 25 的 lock-stack 每个线程只有 8 个槽位，嵌套持有第 9 把锁时，最早加的那把会膨胀，腾出槽位。交错重入（先锁 A，再锁 B，再锁 A）时 A 也会膨胀，因为只有栈顶的对象能走快速重入（JDK 25 实测，JDK 21 默认模式下不膨胀）。

**架构师加分点**

- 说到锁的内部行为要带上版本。这道题里有两处行为在 JDK 21 到 25 之间发生了变化，升级后如果测试用例依赖线程执行顺序，就可能突然失败。
- 膨胀本身不是问题。重量级锁在没有竞争时同样是一次 CAS，真正的开销来自线程反复阻塞和唤醒。优化方向是减少竞争，不是想办法避免膨胀，见 03-32。

**追问　既然阻塞和唤醒有成本，为什么不一直自旋？**

看持锁者还要多久才能退出。临界区只剩几条指令，自旋可能省掉一次阻塞。若持锁者正在等 I/O 或已被调度出去，多个竞争线程继续空转会消耗 CPU 配额，还可能拖慢持锁者。膨胀后的监视器能管理竞争者、阻塞和唤醒，也能支持 `wait` 等待集。观察竞争时把等待次数、等待总时长和持锁路径放在一起，单看膨胀次数不能判断开销。

---

### 03-06 CAS 的原理与问题；AtomicLong 和 LongAdder 怎么选？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解 CAS 的硬件基础和局限，能否基于竞争程度做选型。

**30 秒版回答**

- CAS（Compare-And-Swap，比较并交换）由 CPU 原子指令实现：x86 上是 `lock cmpxchg`，ARMv8 上是 LL/SC 指令对（`ldaxr` / `stlxr`）或 ARMv8.1 的 LSE 原子指令。Java 通过 `Unsafe` 和 `VarHandle` 暴露。
- CAS 有三个问题：
  - **ABA**：值从 A 变 B 又变回 A，CAS 察觉不到。解决办法是加版本号（`AtomicStampedReference`）。
  - **高竞争下自旋浪费 CPU**。
  - **只能保证单个变量原子**。多个变量需要加锁，或封装成一个不可变对象后对引用做 CAS。
- AtomicLong 让所有线程争抢同一个变量；LongAdder 把热点分散到 `base + Cell[]`，各线程按自己的 probe 选择 Cell，碰撞时可能重新选槽或触发扩容，`sum()` 时再汇总。
  - 写多读少的统计计数：用 LongAdder。
  - 需要精确实时值或 CAS 语义（发号器、额度扣减）：用 AtomicLong。

**深入剖析**

```mermaid
flowchart TB
    subgraph LA["LongAdder（继承 Striped64）"]
        BASE["base<br/>无竞争时直接 CAS 这里"]
        subgraph CELLS["Cell[] cells：长度为 2 的幂，最多扩到不小于 CPU 核数"]
            C0["Cell 0<br/>@Contended 填充"]
            C1["Cell 1<br/>@Contended 填充"]
            C2["Cell 2<br/>@Contended 填充"]
            C3["Cell 3<br/>@Contended 填充"]
        end
    end
    T1["线程 1"] -->|"probe 与 n-1 取与 = 0"| C0
    T2["线程 2"] -->|"probe 与 n-1 取与 = 2"| C2
    T3["线程 3（尚无竞争）"] --> BASE
    BASE --> SUM["sum() = base + 所有 Cell 的 value<br/>不是原子快照"]
    CELLS --> SUM
```

一个常被忽略的事实：在 x86 上，`AtomicLong.incrementAndGet()` 被 JIT 内建为一条 `lock xadd` 指令，**不存在 CAS 失败后的重试循环**。它在高并发下变慢，是因为同一条缓存行在多个核之间被反复失效、来回传递（cache line bouncing）。LongAdder 把写入分散到不同缓存行上的 Cell，解决的正是这个问题。

**追问链**

1. **LongAdder 的 `sum()` 为什么不精确？**
   遍历 Cell 的过程中其他线程还在累加，它返回的不是某一时刻的快照。所以 LongAdder 适合监控统计，不适合做判断依据。
2. **`@Contended` 是做什么的？**
   用于避免伪共享（false sharing）：两个被不同线程频繁写的变量落在同一条缓存行里，会互相导致对方的缓存行失效。`@Contended` 让 JVM 在字段前后填充空白（`-XX:ContendedPaddingWidth` 默认 128 字节，可以覆盖 128 字节缓存行的 CPU）。业务类上使用需要加 `-XX:-RestrictContended`。
3. **能用 LongAdder 做限流计数吗？**
   不能。限流需要"判断是否超限并扣减"这一步是原子的，LongAdder 不能按全局当前值做条件更新，`sum()` 在并发写入时也不保证得到原子快照。

**追问　有了版本戳，怎么读出可用于一次 CAS 的旧值？**

用 `AtomicStampedReference.get(stampHolder)` 一次取得引用和版本，分两次读可能拼出从未共同出现过的值。更新比较引用身份和版本号，每次有意义的修改都要推进版本。本机 JDK 25 将同一引用从 A 到 B 再换回 A，版本从 0 变到 2，持有 A 和旧版本 0 的更新返回 false。用内容相等但身份不同的字符串替代 A，即使版本相同也失败。若版本被复用或回绕，保护仍可能失效。只要求单例构造一次时，直接用 03-03 的静态内部类。先创建对象再竞争 CAS，只能选出一个发布结果，可能构造多个实例。

---

### 03-35 CAS 失败一定要自旋吗？只允许一个请求抢到名额怎么写？

> ★★★ ｜ 资深

**考察意图**　能否根据失败语义选择一次尝试或重试，并说清楚 CAS 的内存效果。

**30 秒版回答**

CAS 是一次有条件的原子更新，自旋由调用方决定。争抢唯一执行权时失败可以直接返回，累加时才通常按最新值重算重试。CAS 的作用范围是目标变量，重试体内的外部副作用不会自动回滚。

**深入剖析**

```java
import java.util.concurrent.atomic.AtomicReference;

class Claim {
    enum State { READY, RUNNING, FINISHED }
    public static void main(String[] args) {
        AtomicReference<State> state = new AtomicReference<>(State.READY);
        System.out.println(state.compareAndSet(State.READY, State.RUNNING));
        System.out.println(state.compareAndSet(State.READY, State.RUNNING));
        System.out.println(state.get());
    }
}
```

本机 OpenJDK 25 编译运行输出

```text
true
false
RUNNING
```

这里第二次失败就是业务结果。若对同样的期望值一直重试，而状态只会向前走，线程就永远等不到成功。若改为 CAS 更新计数器，失败后要重读并重新检查额度。`updateAndGet` 里的函数可能执行多次，发通知、记账等操作不能放进去。

**追问链**

1. **底层需要系统调用吗？** 主流 HotSpot 对常见原子操作可生成硬件原子指令，例如 x86 上的锁定比较交换，AArch64 上可用独占访问循环或 LSE 指令。硬件可能内部重试，不等于 Java 调用一定要循环。旧实现常用内部低层接口 Unsafe，应用优先用原子类或 VarHandle。
2. **有 CAS 还用 volatile 吗？** `compareAndSet` 已有规定的 volatile 读写语义，失败没有成功的写。仅仅读取状态时仍要走有相应语义的读取，如 `get()`。这不意味着其他独立字段的普通读写自动安全，见 [AtomicReference](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/atomic/AtomicReference.html)。
3. **无锁就是每个线程都能在有限步内完成吗？** lock-free 保证系统整体有进展，单个线程可能长期失败。wait-free 才要求每个操作在有限自身步数内完成。一次 CAS 加一个可能阻塞的远程调用，不能称整个方法无锁。

**追问　不用 synchronized 或 Lock，怎么让剩余名额和已领取数始终对得上？**

能按活动分区且每个分区只有一个写者时，可把领取请求串行处理，对读者安全发布不可变快照。必须多线程直接竞争时，把两个数放进同一个不可变对象，用 `AtomicReference` 指向它。每次读一份快照，检查余量，构造一减一增的新对象，CAS 失败就重读重算。读者也只取一次引用，否则两次读取可能跨越一次更新。两个独立原子计数器无法给出这个保证。

本机 OpenJDK 25 用 8 个线程争抢 1000 份名额，成功次数合计 1000，最终快照是 `(0, 1000)`。这个试验只覆盖单进程并发。同一用户重复请求还需按用户去重，跨实例要在共同的存储边界做条件更新。

---

### 03-07 AQS 的核心设计，以 ReentrantLock 讲一遍加锁解锁

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：是否真正读过 AQS 源码，能否讲清"状态 + 队列 + 模板方法"的设计。

**30 秒版回答**

- AQS（AbstractQueuedSynchronizer）= **一个 volatile int state + 一个 FIFO 等待队列（CLH 变体，双向链表）+ 模板方法**。
- 子类只需要定义"怎么抢"：独占模式实现 `tryAcquire` / `tryRelease`，共享模式实现 `tryAcquireShared` / `tryReleaseShared`。"抢不到之后怎么办"（入队、park、唤醒、取消、中断、超时）由 AQS 统一处理。
- state 的含义由子类定义：ReentrantLock 是重入次数，Semaphore 是剩余许可数，CountDownLatch 是剩余计数。ReentrantReadWriteLock 在 JDK 25 改用长整型同步器，版本对比见 03-10。
- 以 ReentrantLock 为例，竞争失败时尝试排队，前驱是 head 的节点可以重试获取。准备挂起时先标记 WAITING，再回到循环检查。完全释放时才清空持有者、将 state 归零并尝试唤醒后继。

**版本说明**：JDK 14 起 AQS 被 Doug Lea 重写（JDK-8229442）。节点状态从 JDK 8 的 SIGNAL(-1) / CANCELLED(1) / CONDITION(-2) / PROPAGATE(-3) 简化为 WAITING(1) / CANCELLED(负数) / COND(2)，入队、自旋、park 的逻辑统一到一个 `acquire(node, arg, shared, interruptible, timed, time)` 方法里（已核对 JDK 25 源码）。面试官用 JDK 8 的术语提问时，你要能对应上。

**深入剖析**

AQS 的数据结构：

```mermaid
flowchart LR
    subgraph SYNC["AQS 同步器"]
        STATE["volatile int state"]
        OWNER["exclusiveOwnerThread"]
    end
    HEAD["head<br/>哨兵节点"] <--> N1["Node：T2<br/>status = WAITING"]
    N1 <--> N2["Node：T3<br/>status = WAITING"]
    N2 <--> N3["Node：T4<br/>刚入队"]
    TAILP["tail 指针"] -.-> N3
    SYNC -.-> HEAD
```

ReentrantLock（非公平）的加锁流程：

```mermaid
flowchart TD
    A["lock()"] --> B{"initialTryLock()<br/>CAS state 0→1，或者是重入"}
    B -->|"成功"| Z["获得锁，返回"]
    B -->|"失败"| C["acquire(1)"]
    C --> D{"tryAcquire 成功?"}
    D -->|"是"| Z
    D -->|"否"| E["创建 Node，CAS 挂到队尾"]
    E --> F{"前驱是 head?"}
    F -->|"是"| G{"再试一次 tryAcquire"}
    G -->|"成功"| H["自己成为新的 head，返回"]
    G -->|"失败"| I["status 设为 WAITING"]
    F -->|"否"| I
    I --> J["循环复查后仍需等待<br/>且仍标记 WAITING 才 park"]
    J -->|"重试或 park 返回"| F
```

以 JDK 25 的 `ReentrantLock` 为例，`unlock()` 调用 `release(1)`。`tryRelease` 先算出扣减后的计数并检查当前线程是否持有锁，非持有者会抛出 `IllegalMonitorStateException`。重入计数仍大于 0 时只写回计数并返回 `false`。减到 0 时先清空持有者，再写回 `state = 0` 并返回 `true`。只有完全释放后才调用 `signalNext(head)`，尝试唤醒等待的后继。

已核对 JDK 25 的 `ReentrantLock.FairSync`。公平锁首次抢空闲锁时用 `hasQueuedThreads()` 检查是否有人排队。进入 AQS 的 `tryAcquire` 后改查 `hasQueuedPredecessors()`，自己已排在最前时可以竞争。非公平锁省去这两次排队检查。普通 `lock()` 没有超时参数，被中断后仍继续等待，成功后恢复中断标志。

**追问链**

1. **为什么默认是非公平锁？**
   被唤醒的线程从 unpark 到真正运行有一段延迟。这段时间里，如果新来的线程正好拿到锁并很快释放，整体吞吐更高。代价是排队的线程可能饥饿。
2. **AQS 为什么用 park / unpark，而不是 wait / notify？**
   可给指定的已启动线程预留一个许可，无需先持有 monitor。即使它还没进入 `park`，下一次 `park` 也能消费这个许可，见 03-26。
3. **JDK 8 的 AQS 唤醒后继时，为什么要从 tail 往前找？**
   入队时先 CAS 设置 tail，再设置旧尾节点的 `next`，两步不是原子的，所以 `next` 可能暂时为 null，而 `prev` 一定已经设置好。从 tail 沿 `prev` 往前找，才不会漏掉刚入队的节点。
4. **共享模式里的"传播"是什么？**
   共享锁释放后，被唤醒的节点获取成功时，如果还有剩余资源，要继续唤醒后面的节点。JDK 8 的 PROPAGATE 状态就是为修复这一场景下 Semaphore 可能卡住的缺陷而引入的。

**追问　AQS 的等待队列为什么保留前后两个方向？**

已核对 OpenJDK 25 的 `acquire`、`signalNext` 和 `cleanQueue`。入队先记录前驱，CAS 成功更新 tail 后才补前驱的 next，因此存在从尾部能找到新节点、向后链接还没接好的窗口。前驱引用用于判断是否排到头部之后，也便于从尾部向前清理被取消的节点。next 让正常释放路径能直接找到后继。取消时还要协助修补相邻链接，不能把它当成一条始终双向一致的普通链表。

**追问　共享模式就是所有排队线程一起通过吗？**

独占模式下，普通互斥锁同一时刻只有一个持有者，持有者重入会增加计数。独占获取的 `tryAcquire` 返回 `true` 表示成功。共享模式判断的是当前请求还能否获得资源。按 [AQS 契约](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/AbstractQueuedSynchronizer.html)，`tryAcquireShared` 返回负数表示失败，零表示本次成功但后续共享获取不能再成功，正数表示后续还有成功可能。

例如剩两张许可，队首取走两张，后继即使被唤醒也要重新检查。OpenJDK 25 的 `acquire` 在排队的共享节点成功成为头节点后会尝试 `signalNextIfShared`，唤醒与授予许可是两件事。公平锁也要看调用路径，`ReentrantLock` 不带超时的 `tryLock()` 允许绕开公平排队。

**`Semaphore.tryAcquire()` 返回布尔值，走的是 AQS 独占模式吗？** 看它调用的内部方法。OpenJDK 25 的无参版本检查 `nonfairTryAcquireShared(1) >= 0`，用的是共享模式，且允许插队。本机 JDK 21、25 用一个公平信号量，剩一张许可，队首等待两张。此时另一线程调用 `tryAcquire(0, TimeUnit.NANOSECONDS)` 遵守公平顺序，返回 false，随后调用无参版本却拿到了这一张。

---

### 03-08 Condition 的 await / signal 在 AQS 中如何流转？

> ★★★ ｜ 资深 ｜ 中频

**考察意图**：是否理解"条件队列"和"同步队列"两条队列之间的节点转移。

**30 秒版回答**

- 每个 Condition（`ConditionObject`）有自己的**条件队列**（单向链表），它和 AQS 的**同步队列**是两条不同的队列。
- `await()`：必须先持有锁 → 把当前线程包装成节点加入条件队列 → **完全释放锁**（记下重入次数）→ park → 被 signal 后，节点被**转移到同步队列**排队抢锁 → 抢到后恢复原来的重入次数 → 从 `await()` 返回。
- `signal()`：把条件队列的头节点转移到同步队列尾部，而不是让它立刻执行。被转移的线程仍然要重新抢锁。
- 相比 `Object.wait/notify`，一把锁可以有多个 Condition，从而精确唤醒，例如生产者等 notFull、消费者等 notEmpty。

**深入剖析**

```mermaid
sequenceDiagram
    participant C as 消费者线程
    participant CQ as 条件队列 notEmpty
    participant SQ as AQS 同步队列
    participant P as 生产者线程
    C->>C: lock.lock() 持有锁
    C->>CQ: await()：加入条件队列
    C->>C: 完全释放锁（记下重入次数）
    C->>C: park 挂起
    P->>P: lock.lock() 获得锁
    P->>P: 放入元素
    P->>CQ: notEmpty.signal()
    CQ->>SQ: 节点从条件队列转移到同步队列尾部
    P->>P: lock.unlock()
    SQ->>C: 排到它时被唤醒，重新抢锁
    C->>C: 拿到锁，恢复重入次数，从 await() 返回
```

用两个 Condition 实现有界缓冲区（`ArrayBlockingQueue` 就是这个结构）：

```java
public final class BoundedBuffer<E> {
    private final Object[] items;
    private int putIndex;
    private int takeIndex;
    private int count;
    private final ReentrantLock lock = new ReentrantLock();
    private final Condition notFull = lock.newCondition();
    private final Condition notEmpty = lock.newCondition();

    public BoundedBuffer(int capacity) {
        if (capacity <= 0) {
            throw new IllegalArgumentException("capacity must be positive");
        }
        this.items = new Object[capacity];
    }

    public void put(E e) throws InterruptedException {
        lock.lock();
        try {
            // 必须用 while：被唤醒后条件可能已被其他线程改变，也可能是虚假唤醒
            while (count == items.length) {
                notFull.await();
            }
            items[putIndex] = e;
            putIndex = (putIndex + 1) % items.length;
            count++;
            notEmpty.signal();
        } finally {
            lock.unlock();
        }
    }

    @SuppressWarnings("unchecked")
    public E take() throws InterruptedException {
        lock.lock();
        try {
            while (count == 0) {
                notEmpty.await();
            }
            E e = (E) items[takeIndex];
            items[takeIndex] = null;
            takeIndex = (takeIndex + 1) % items.length;
            count--;
            notFull.signal();
            return e;
        } finally {
            lock.unlock();
        }
    }
}
```

**追问链**

1. **signal 和 signalAll 怎么选？**
   所有等待者等的是同一个条件、且一次只有一个能继续时，用 signal；等待者条件不同，或一次状态变化能让多个等待者继续时，用 signalAll。拿不准就用 signalAll，代价是多几次无效唤醒，但不会漏掉唤醒。
2. **await 期间被中断会怎样？**
   以 ReentrantLock 为例，调用前已有中断标志时，`await()` 清除标志并直接抛出 `InterruptedException`。已释放锁进入等待后，看取消与通知哪一方先取得该节点的处理权。中断取消成功时，线程重新获得锁后才抛异常。若通知已完成转移，随后在等锁期间发生中断，则恢复中断标志并正常返回。本机 JDK 21 和 25 上先重入两次，分别验证这两条路径，退出等待时持锁计数都恢复为 2。

---

### 03-09 ReentrantLock 和 synchronized 怎么选？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：能否基于功能需求和运行环境做选型，而不是背"谁性能更好"。

**30 秒版回答**

- 默认先用 synchronized：写法简单，不会忘记解锁，JVM 持续优化，JDK 24 起在虚拟线程下也不再 pin。
- 需要以下能力时用 ReentrantLock：可中断地等待锁、带超时地获取锁、公平锁、多个 Condition、查询锁状态（如 `getQueueLength()` 用于监控）。
- 常见场景下两者性能接近，选择依据是功能，不是性能。

**深入剖析**

| 维度 | synchronized | ReentrantLock |
| --- | --- | --- |
| 实现层 | JVM（对象头 + ObjectMonitor） | JDK 类库（AQS） |
| 释放锁 | 自动，包括异常路径 | 必须在 finally 中 unlock |
| 可中断 | 否 | `lockInterruptibly()` |
| 超时获取 | 否 | `tryLock(timeout, unit)` |
| 公平性 | 非公平 | 可选 |
| 条件队列 | 1 个（wait / notify） | 多个 Condition |
| 虚拟线程 JDK 21~23 | 阻塞时钉住载体线程 | 不会 |
| 虚拟线程 JDK 24+ | 不再钉住（JEP 491） | 不会 |
| jstack 中的表现 | BLOCKED，`waiting to lock <0x...>` | WAITING (parking)，`parking to wait for <0x...>` |

带超时的获取，失败时快速返回而不是无限等待：

```java
public boolean tryUpdate(Runnable criticalSection) throws InterruptedException {
    if (!lock.tryLock(200, TimeUnit.MILLISECONDS)) {
        return false;             // 获取失败：交给调用方快速失败或降级
    }
    try {
        criticalSection.run();
        return true;
    } finally {
        lock.unlock();
    }
}
```

**追问链**

1. **`lock()` 应该写在 try 外面还是里面？**
   写在 try 外面。如果写在 try 里而 `lock()` 本身抛了异常，finally 会去 unlock 一把没有持有的锁，抛出 `IllegalMonitorStateException`，掩盖原始异常。
2. **公平锁一定公平吗？**
   不一定。无参的 `tryLock()` 会无视公平策略，只要锁空闲就直接拿走，JDK 文档对此有明确说明。需要公平就用 `tryLock(0, TimeUnit.SECONDS)`。

---

### 03-31 方法上同时加 @Transactional 和 synchronized，为什么还会超卖？

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否把锁的范围和事务的范围放在一起分析，这是业务代码里最常见的加锁失效场景。

**30 秒版回答**

- 根因是**锁的范围比事务小**。`@Transactional` 靠代理实现：代理先开启事务，再调用目标方法，方法返回后才提交。synchronized 加在目标方法上，方法一返回锁就释放了，这时**事务还没提交**。
- 另一个线程在这个窗口里拿到锁，读到的仍是旧库存，于是超卖。
- 改法：让锁包住整个事务，先加锁、再开事务、提交后才解锁。
- 但 JVM 锁只在单个进程内有效，多实例部署时照样超卖。库存这类数据应该由数据库的条件更新兜底。

**深入剖析**

出错的写法：

```java
@Transactional
public synchronized void deduct(Long skuId) {   // 示意代码，未编译
    Stock stock = stockMapper.selectById(skuId);
    if (stock.getAvailable() <= 0) {
        throw new BizException(ErrorCode.STOCK_NOT_ENOUGH);
    }
    stockMapper.updateAvailable(skuId, stock.getAvailable() - 1);
}
```

时序如下，库存初始为 1：

```mermaid
sequenceDiagram
    participant A as 线程 A
    participant L as 对象锁
    participant DB as 数据库
    participant B as 线程 B
    A->>DB: 代理开启事务
    A->>L: 进入方法，加锁
    A->>DB: 读到 1，更新为 0（未提交）
    A->>L: 方法返回，解锁
    B->>L: 加锁成功
    B->>DB: 读到的仍是 1
    A->>DB: 代理提交事务
    Note over B,DB: B 按旧值继续扣减，超卖
```

用纯 JDK 模拟这个窗口：`committed` 代表已提交的数据，未提交的修改对其他线程不可见（JDK 25 实测）：

```java
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/** 用"已提交库存 + 事务私有修改"模拟读已提交，对比锁在事务里面和外面的结果 */
public class TxLockOrderDemo {
    static class StockTable {
        private volatile int committed = 1;

        int read() { return committed; }

        void commit(int newValue) { committed = newValue; }
    }

    private static final Object LOCK = new Object();

    public static void main(String[] args) throws Exception {
        System.out.println("锁在事务里面（@Transactional 加在同步方法上），卖出: " + run(true));
        System.out.println("锁在事务外面，卖出: " + run(false));
    }

    private static int run(boolean lockInsideTx) throws InterruptedException {
        StockTable table = new StockTable();
        CountDownLatch firstUnlocked = new CountDownLatch(1);
        CountDownLatch secondRead = new CountDownLatch(1);
        int[] sold = new int[2];

        Thread first = new Thread(() -> {
            if (lockInsideTx) {
                int pending;
                synchronized (LOCK) {
                    pending = table.read() - 1;     // 业务方法体，修改还没提交
                }
                firstUnlocked.countDown();
                awaitQuietly(secondRead);           // 固定住"解锁后、提交前"的窗口
                table.commit(pending);              // 代理在方法返回后才提交
            } else {
                synchronized (LOCK) {
                    table.commit(table.read() - 1); // 提交之后才释放锁
                }
                firstUnlocked.countDown();
            }
            sold[0] = 1;
        });
        Thread second = new Thread(() -> {
            awaitQuietly(firstUnlocked);
            synchronized (LOCK) {
                int stock = table.read();
                secondRead.countDown();
                if (stock > 0) {
                    sold[1] = 1;
                }
            }
        });
        first.start();
        second.start();
        first.join();
        second.join();
        return sold[0] + sold[1];
    }

    private static void awaitQuietly(CountDownLatch latch) {
        try {
            if (!latch.await(5, TimeUnit.SECONDS)) {
                throw new IllegalStateException("await timeout");
            }
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
```

```text
锁在事务里面（@Transactional 加在同步方法上），卖出: 2
锁在事务外面，卖出: 1
```

几种改法：

| 方案 | 做法 | 适用范围 |
| --- | --- | --- |
| 锁放到事务外层 | 外层 Bean 加锁，再调用另一个 Bean 的事务方法；或在同步块里使用 `TransactionTemplate` | 只有单实例，或只想减少本机竞争 |
| 条件更新 | `UPDATE stock SET available = available - 1 WHERE sku_id = ? AND available >= 1`，根据影响行数判断是否成功 | 首选，多实例也正确 |
| 悲观锁 | 事务内 `SELECT ... FOR UPDATE`，行锁到提交时才释放 | 读和写之间有复杂计算 |
| 分布式锁 | 锁同样要包住整个事务 | 要保护的资源不只是一行数据，见 [《09 分布式理论》](../03-分布式与微服务/09-分布式理论.md) 09-13 |

**追问链**

1. **把锁挪到同一个类的外层方法里，再调用本类的事务方法，行吗？**
   不行。这是自调用，不经过代理，事务直接失效，见 [《05 Spring》](../02-框架与容器/05-Spring.md) 05-12。要拆成两个 Bean，或者用 `TransactionTemplate`。
2. **锁已经包住了事务，外面还有一层事务呢？**
   仍然有问题。默认传播行为是 `REQUIRED`，内层会加入外层事务，真正的提交发生在最外层方法返回时，又跑到了解锁之后。所以加锁的位置必须在**最外层事务**之外。
3. **隔离级别调成可重复读能解决吗？**
   不能，还可能更糟。MySQL 的可重复读在事务里第一次快照读时生成快照。如果加锁之前已经在同一个事务里查过数据，拿到锁以后的普通查询读到的仍是旧快照。
4. **Redisson 分布式锁有同样的问题吗？**
   有。只要解锁发生在提交之前，窗口就存在，和锁是用什么实现的无关。

**生产实践 / 踩坑**

- 锁包住事务后，持锁时间等于整个事务的时间，里面不要放远程调用。
- 代码评审时看到 `@Transactional` 和加锁同时出现，先问两个问题：谁先结束？部署几个实例？

**追问　分布式锁已经包住 TransactionTemplate，为什么仍能在提交前解锁？**

先沿调用链找最外层物理事务。若上层已经开了事务，默认 [REQUIRED 传播](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/tx-propagation.html) 会加入它，内层模板返回时可能还没提交。把拿锁入口移到事务外，让持锁范围覆盖真正的提交或回滚。直接改成独立新事务会改变外层回滚时的业务结果。

本机用 Spring 7.0.6 和 H2 2.4.240，在临界区入口、出口和提交后监听器记录顺序。无外层事务时是 `进入 → 提交后回调 → 退出`，再包一层默认事务后变成 `进入 → 退出 → 提交后回调`。这里验证的是数据库事务边界。真实分布式锁还要考虑租约先到期、旧持有者恢复执行，写入端仍需条件更新或校验单调递增的令牌。

---

### 03-32 线上 synchronized 竞争严重，怎么定位和优化？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：有没有真正处理过锁竞争，能不能先拿证据再动手，而不是直接回答"换成 ReentrantLock"。

**30 秒版回答**

- **典型现象**：接口变慢、吞吐上不去，CPU 却不高，线程栈里大量 BLOCKED。
- **定位**：连续抓几次 `jstack`，找出很多线程都在 `waiting to lock` 的同一个地址，再找 `locked` 这个地址的线程，看它持锁时在做什么。需要量化等待时间时用 JFR 的 `jdk.JavaMonitorEnter` 事件。
- **优化顺序**：先缩短持锁时间（把 IO 移到锁外），再减小锁粒度（按键拆分），再减少共享（`LongAdder`、不可变对象、线程本地累加），最后才考虑更换锁的类型。
- 换成 ReentrantLock 通常解决不了竞争，它解决的是超时、可中断这类功能需求，见 03-09。

**深入剖析**

```mermaid
flowchart TD
    A["线程栈里大量 BLOCKED"] --> B["找到等待最多的锁<br/>和持有它的线程"]
    B --> C{"持锁线程在做什么?"}
    C -->|"远程调用、查库、写文件"| D["把 IO 移到锁外"]
    C -->|"纯内存计算，但调用很频繁"| E{"不同请求<br/>必须互斥吗?"}
    C -->|"它也在等另一把锁"| F["检查加锁顺序<br/>排查死锁 03-11"]
    E -->|"否，只是共用了一把锁"| G["按业务键分段加锁"]
    E -->|"是"| H["减少共享<br/>LongAdder<br/>不可变快照<br/>批量合并"]
```

JFR 可以直接给出等锁的位置、时长和锁对象的类型：

```bash
jcmd <pid> JFR.start name=lock settings=profile duration=60s filename=/tmp/lock.jfr
jfr print --events jdk.JavaMonitorEnter /tmp/lock.jfr
```

`jdk.JavaMonitorEnter` 有记录阈值：`default` 配置是 20 ms，`profile` 配置是 10 ms（JDK 21 和 25 的 `.jfc` 文件，已核对）。如果是大量几毫秒的短等待，默认配置下一条都看不到，需要调低阈值。

缩小锁范围的效果。8 个线程各执行 5 次，每次包含一个 20 ms 的模拟远程调用：

```java
void wideLock() {
    synchronized (lock) {
        remoteCall();      // 20ms，所有线程排队执行
        total++;
    }
}

void narrowLock() {
    remoteCall();          // 各线程并行执行
    synchronized (lock) {
        total++;           // 只保护共享变量
    }
}
```

JDK 25 上运行一次，前者总耗时 969 ms，后者 123 ms。用 10 ms 阈值录制，`wideLock` 有等锁事件，`narrowLock` 没有。

按业务键加锁，让不同的键互不影响：

```java
/** 固定数量的分段锁：同一个键总是落到同一把锁，内存占用有上限 */
public final class StripedLock {
    private static final int STRIPES = 64;                // 必须是 2 的幂
    private final Object[] locks = new Object[STRIPES];

    public StripedLock() {
        for (int i = 0; i < STRIPES; i++) {
            locks[i] = new Object();
        }
    }

    public Object lockFor(Object key) {
        int h = key.hashCode();
        return locks[(h ^ (h >>> 16)) & (STRIPES - 1)];   // 扰动高位，减少碰撞
    }
}

// 使用：synchronized (striped.lockFor(orderId)) { ... }
```

**追问链**

1. **为什么不用 `ConcurrentHashMap` 给每个键存一个锁对象？**
   可以，但要解决清理问题。只加不删会内存泄漏；用完就删，又可能出现一个线程还拿着旧锁、另一个线程已经创建了新锁的情况，两者不再互斥。固定分段没有这个问题，代价是不同的键偶尔会落到同一把锁上。
2. **用 `synchronized (orderId.intern())` 行不行？**
   能保证内容相同就是同一个对象，但不推荐。字符串常量池全局共享，可能和其他代码抢同一把锁，大量不同的键还会增加常量池和 GC 的压力。
3. **一个线程要同时锁两个键怎么办？**
   按分段的下标从小到大依次加锁，避免循环等待，见 03-11。两个键可能落在同一段，synchronized 可重入，所以不会锁死自己。
4. **锁的范围越小越好吗？**
   不是。拆得太碎会破坏原子性，例如"检查库存"和"扣减"必须在同一个同步块里。在循环里反复加解锁，也可能不如合并成一次。
5. **CPU 很高，和锁有关系吗？**
   可能有。临界区很短、竞争又很激烈时，自旋以及频繁的阻塞唤醒都会消耗 CPU。用 async-profiler 分别采集 CPU 和 lock 两种火焰图来确认。

**生产实践 / 踩坑**

- 日志框架的同步输出、同步的单例工具类、`Collections.synchronizedMap` 这类隐蔽的全局锁，在业务代码里搜不到 `synchronized`，只能从线程栈里发现。
- 只抓一次 `jstack` 说明不了问题。间隔几秒抓 3 次以上，同一把锁一直有很多线程在等，才说明竞争是持续的。
- Arthas 的 `thread -b` 可以直接找出阻塞其他线程最多的那个线程，它只支持 synchronized，不支持 `java.util.concurrent` 的锁。

**架构师加分点**

单机锁竞争激烈，往往说明热点数据设计有问题。先问"为什么这么多请求要改同一份数据"，再考虑分段、合并写入或者改成异步队列串行处理，这比在锁的实现上做文章更有效。

---

### 03-10 ReentrantReadWriteLock 和 StampedLock 的区别与选型

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否了解读写锁的状态设计、锁降级，以及乐观读的使用方式和限制。

**30 秒版回答**

- ReentrantReadWriteLock（以下简称 RRWL）：读读共享、读写互斥、写写互斥。状态的高位保存读计数，低位保存写重入数。支持重入、支持 Condition（仅写锁）、支持**锁降级**（持有写锁 → 获取读锁 → 释放写锁）。只持有读锁的线程不能直接升级，阻塞式获取写锁会等到自己放开读锁。先释放读锁，再获取写锁时必须重新检查条件。
- StampedLock（JDK 8）：在读写锁之外提供**乐观读**。`tryOptimisticRead()` 不加锁，只拿一个戳（stamp），读完用 `validate(stamp)` 检查期间是否发生过写入，失败再退化为悲观读锁。读多写少、读操作很短时吞吐更高。
- StampedLock 的代价：**不可重入**（重入会死锁），不支持 Condition，乐观读期间读到的多个字段可能彼此不一致，必须先拷贝到局部变量再 validate。

**深入剖析**

| 本机核对版本 | 内部同步器 | 读计数和写重入数 | 各自上限 |
| --- | --- | --- | --- |
| JDK 21、[JDK 24](https://docs.oracle.com/en/java/javase/24/docs/api/java.base/java/util/concurrent/locks/ReentrantReadWriteLock.html) | AbstractQueuedSynchronizer | 高 16 位和低 16 位 | 65,535 |
| [JDK 25](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/ReentrantReadWriteLock.html) | AbstractQueuedLongSynchronizer | 高 32 位和低 32 位 | `Integer.MAX_VALUE` |

**追问　读锁计数等于读线程数吗？** 一个线程重入三次也会贡献三次。用同一线程分别连续获取读锁、写锁，每组结束后逐次释放。本机 JDK 21、24 在第 65,536 次都抛出 `Error`，JDK 25 两组都成功到第 65,536 次。新版上限依据 API 与源码，实验只验证了跨过旧上限。

StampedLock 乐观读的标准写法（来自 JDK 文档示例）：

```java
public final class Point {
    private double x;
    private double y;
    private final StampedLock sl = new StampedLock();

    public void move(double dx, double dy) {
        long stamp = sl.writeLock();
        try {
            x += dx;
            y += dy;
        } finally {
            sl.unlockWrite(stamp);
        }
    }

    public double distanceFromOrigin() {
        long stamp = sl.tryOptimisticRead();
        // 先把共享字段拷贝到局部变量，再校验戳
        double curX = x;
        double curY = y;
        if (!sl.validate(stamp)) {
            // 乐观读期间发生过写入，退化为悲观读锁
            stamp = sl.readLock();
            try {
                curX = x;
                curY = y;
            } finally {
                sl.unlockRead(stamp);
            }
        }
        return Math.hypot(curX, curY);
    }
}
```

**追问链**

1. **RRWL 会出现写饥饿吗？**
   非公平模式下，如果队列中第一个等待者是写线程，新来的读线程会主动排队（`readerShouldBlock` 判断 `apparentlyFirstQueuedIsExclusive`），以此缓解写饥饿。
2. **为什么不支持锁升级？**
   两个都持有读锁的线程同时想升级为写锁，都在等对方释放读锁，形成死锁。
3. **JDK 8 上用 StampedLock 有什么必须知道的坑？**
   线程在 `readLock()` 或 `writeLock()` 上排队时如果被中断，会从 `park` 中立刻返回、发现没抢到锁、再次 `park` 又立刻返回，变成**空转把 CPU 打满**。让一个等锁的线程被中断，观察 2 秒内它消耗的 CPU 时间（实测）：

   | JDK | CPU 时间 | 线程状态 |
   | --- | --- | --- |
   | 8u111、8u341 | 1.7~1.9 秒 | RUNNABLE |
   | 11、17、21、25 | 0 | WAITING |

   线程池 `shutdownNow()`、`Future.cancel(true)` 都会发中断，所以很容易碰到。JDK 8 上要用 `readLockInterruptibly()` / `writeLockInterruptibly()`，由调用方处理中断。

**架构师加分点**

读多写少的配置表、路由表，更好的方案往往不是读写锁，而是 **copy-on-write + volatile 引用替换**：写时复制一份新的不可变对象，再用一次 volatile 写替换引用，读完全无锁。读写锁更适合"写不频繁、但写必须与读互斥，而且数据大到不适合整体复制"的场景。

---

### 03-11 死锁如何产生？线上如何排查与预防？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：能否从四个必要条件出发给出可落地的预防手段，以及有没有真实排查经验。

**30 秒版回答**

- 四个必要条件：互斥、占有且等待、不可抢占、循环等待。破坏任意一个就不会死锁。
- 工程上最有效的两种做法：
  - **破坏循环等待**：全局固定加锁顺序。
  - **限制等待时间**　用 `tryLock` 限时获取第二把锁。超时或中断时在 `finally` 里释放自己已拿到的锁。由持有者主动释放，其他线程不能强行解锁。重试要退避并有上限，避免活锁。
- 排查平台线程时可用 `jstack -l <pid>` 或 `jcmd <pid> Thread.print`。若检测到 Java 层死锁，检查报告里的等待对象和持有者。没有自动报告也不能排除资源互等。

**深入剖析**

```mermaid
flowchart LR
    T1(("线程 T1")) -->|"持有"| A["锁 A"]
    T2(("线程 T2")) -->|"持有"| B["锁 B"]
    T1 -.->|"等待"| B
    T2 -.->|"等待"| A
```

转账时，全进程必须为同一账户使用同一个锁对象，所有路径都遵守同一顺序。下面只演示按唯一账户 ID 加锁，省略同账户校验和记账失败的原子回滚。

```java
public void transfer(Account from, Account to, long amount) {
    // 无论谁转给谁，都先锁 ID 小的账户，破坏循环等待
    Account first = from.getId() < to.getId() ? from : to;
    Account second = first == from ? to : from;
    synchronized (first) {
        synchronized (second) {
            from.debit(amount);
            to.credit(amount);
        }
    }
}
```

**追问链**

1. **`findDeadlockedThreads()` 返回 `null` 就能排除死锁吗？**

   [JDK 25 的 ThreadMXBean](https://docs.oracle.com/en/java/javase/25/docs/api/java.management/java/lang/management/ThreadMXBean.html#findDeadlockedThreads%28%29) 检查平台线程之间因对象监视器或可拥有的同步器形成的等待环，包含虚拟线程的环不在检测范围内。本机用两个线程分别持有一把监视器锁，在屏障后互取对方的锁。两组线程都进入 `BLOCKED`，平台线程组返回两个 ID，单独检测虚拟线程组时返回 `null`。遇到虚拟线程，可用 `jcmd <pid> Thread.dump_to_file -format=json <文件>` 查看调用栈，再结合锁的获取顺序和业务日志核对依赖。

2. **数据库死锁和 Java 死锁有什么不同？**
   InnoDB 有死锁检测（基于等待图），发现后会主动回滚代价较小的事务。JVM 不会自动解除死锁，只能靠重启或人工处理。
3. **除了锁，还有哪些"资源死锁"？**
   - 线程池饥饿死锁：父任务占满线程，同步等待排在队列里的子任务，见 03-15。
   - 连接池死锁：一个请求内嵌套获取两个数据库连接，并发量一大，所有线程都持有一个、等待第二个。
   - 分布式锁之间互相等待。
   这些情况 jstack 不会报 deadlock，只能从"线程全部在等待某种资源"的特征去判断。

---

### 03-36 线程一直在跑，业务却没有完成，是死锁、活锁还是饥饿？

> ★★ ｜ 资深

**考察意图**　能否用可观测的进度辨别并发故障，避免只看一次线程栈。

**30 秒版回答**

死锁是几方互相等对方持有的资源，活锁是参与者不断行动却互相干扰，饥饿是系统有进展但某个参与者长期得不到机会。先对齐完成数、重试次数和最长等待时间，再连续采样线程栈。

**深入剖析**

两个转账线程分别先拿 A 和 B，再尝试另一把锁。

| 行为 | 现象 | 修复方向 |
| --- | --- | --- |
| 拿着第一把锁无限等第二把 | 等待成环 | 按不可变账户编号统一加锁顺序 |
| 都拿不到第二把，同时释放又立即重来 | 重试不断，提交数不动 | 统一顺序优先，必要时加随机退避、重试上限与截止时间 |
| 新请求总能插队，同一笔旧请求一直抢不到 | 总吞吐正常，最老任务等待持续增加 | 查队列年龄、优先级和锁持有时长，评估公平策略 |

**追问链**

1. **CPU 高就能断定活锁吗？** 忙轮询、序列化、GC 都可能消耗 CPU。要看到重复的冲突路径与未增长的完成计数，才能支持活锁判断。
2. **死锁检测没有报警就安全吗？** 线程池中的所有工作线程都在等排到同一池里的子任务也会失去进展。未必存在可被 JVM 检测的监视器环，见 03-15。

---

### 03-26 LockSupport 的 park / unpark 是怎么工作的？和 wait / notify 有什么区别？

> ★★ ｜ 资深 ｜ 中频

**考察意图**：AQS、线程池、`FutureTask`、`CompletableFuture` 的阻塞最终都落在 `LockSupport.park` 上。讲清它的"许可"模型，才算真正理解这些工具为什么不会丢失唤醒。

**30 秒版回答**

- 每个线程关联一个**许可**，只有"有"和"没有"两种状态，**不会累加**（已核对 JDK 25 的 `LockSupport` 文档注释：at most one）。
- `park()`：有许可就消耗掉并立即返回；没有就挂起当前线程。
- `unpark(thread)`：把目标线程的许可置为"有"；如果它正挂起就唤醒它。
- 和 wait / notify 的三个关键区别：
  1. **不需要持有任何锁**；
  2. **可以指定唤醒哪个线程**，AQS 的 FIFO 队列正是靠这一点按顺序唤醒后继节点；
  3. 对已启动线程，`unpark` 可以先于 `park`。启动前调用没有效果保证，中间若有别的 `park`，它也可能消耗掉这份许可。
- `park()` 在三种情况下返回：被 `unpark`、被中断、**无原因的虚假返回**。它不抛 `InterruptedException`，也不告诉你是哪种原因，所以调用方必须在循环里重新检查条件。

**深入剖析**

下面的代码在本机 JDK 25 上运行过：

```java
// 1. 先 unpark 再 park：许可已经存在，park 立即返回
LockSupport.unpark(Thread.currentThread());
long t0 = System.nanoTime();
LockSupport.park();
System.out.println("先 unpark 再 park，耗时(ms)=" + (System.nanoTime() - t0) / 1_000_000);

// 2. 许可不累加：连续 unpark 两次，只够一次 park 用
LockSupport.unpark(Thread.currentThread());
LockSupport.unpark(Thread.currentThread());
LockSupport.park();
t0 = System.nanoTime();
LockSupport.parkNanos(200_000_000L);
System.out.println("unpark 两次后第二次 park，耗时(ms)=" + (System.nanoTime() - t0) / 1_000_000);

// 3. 中断会让 park 返回，不抛异常，也不清除中断标志
Thread t = new Thread(() -> {
    LockSupport.park(ParkDemo.class);
    System.out.println("park 被中断唤醒，中断标志=" + Thread.currentThread().isInterrupted());
    long s = System.nanoTime();
    LockSupport.park();
    System.out.println("中断标志未清除时再次 park，耗时(ms)=" + (System.nanoTime() - s) / 1_000_000);
}, "park-demo");
t.start();
Thread.sleep(100);
System.out.println("阻塞中的线程状态=" + t.getState() + "，blocker=" + LockSupport.getBlocker(t));
t.interrupt();
t.join();
```

```text
先 unpark 再 park，耗时(ms)=0
unpark 两次后第二次 park，耗时(ms)=205
阻塞中的线程状态=WAITING，blocker=class ParkDemo
park 被中断唤醒，中断标志=true
中断标志未清除时再次 park，耗时(ms)=0
```

最后一行值得注意：**中断标志没清除时，再次 park 会立即返回**。如果循环里只是反复 park 而不处理中断，线程会变成空转，CPU 占满一个核。

标准用法是"条件放在循环里，park 只负责等"：

```java
// 等待方
while (!condition()) {          // 条件由 volatile 变量或 CAS 维护
    LockSupport.park(this);      // 传入 blocker，方便 jstack 里看出在等什么
    if (Thread.interrupted()) {  // 读取并清除中断标志，按业务决定退出还是继续等
        throw new InterruptedException();
    }
}

// 通知方：先改条件，再 unpark
changeCondition();
LockSupport.unpark(waiterThread);
```

如果通知方在等待方检查条件之后、调用 `park` 之前发出 `unpark`，且中间没有别的 `park` 消耗许可，等待方的 `park` 就会立即返回，重新检查条件。

**追问链**

1. **park 在 JVM 里是怎么实现的？**
   - 平台线程：HotSpot 给每个线程配了一个 Parker 对象，里面是一个计数器加一组操作系统的互斥量和条件变量。`park` 检查计数器，为 0 就在条件变量上等待；`unpark` 把计数器置 1 并发信号。
   - 虚拟线程通常能卸载，让载体继续执行其他任务。OpenJDK 25 的 `VirtualThread.park()` 在无法卸载时仍会走 `parkOnCarrierThread`。本机把调度器并行度和最大线程数都设为 1，让第一个虚拟线程在 `synchronized` 内 `park`，第二个虚拟线程不争这把锁。给第二个任务 1.2 秒的执行窗口，再唤醒第一个。唤醒前，第二个任务在 JDK 21 上未运行，在 JDK 25 上已运行。版本差异见 03-23。
2. **AQS 为什么用 park / unpark，而不用 wait / notify？**
   AQS 自己维护等待队列，释放锁时要唤醒**队头的那一个**线程，wait / notify 做不到指定唤醒。另外 AQS 要支持可中断、带超时、不可中断三种获取方式，park 不抛异常、由调用方自己决定怎么处理中断，正好合适。
3. **`park(Object blocker)` 的参数有什么用？**
   只用于诊断。JVM 把它记在线程对象里，jstack 中显示为 `parking to wait for <0x...> (a java.util.concurrent.locks.ReentrantLock$NonfairSync)`，据此能看出线程在等哪把锁、哪个队列。自己封装同步工具时应该传 blocker。

**生产实践 / 踩坑**

- jstack 里 `WAITING (parking)` 本身不代表有问题。线程池的空闲线程停在 `LinkedBlockingQueue` 的 `ConditionObject` 上是正常状态。要看的是 blocker：大量业务线程停在同一把 `ReentrantLock` 上，才说明有锁竞争或者持锁的线程卡住了。
- 自己用 park 写等待逻辑时，漏掉循环或者漏掉中断处理是最常见的两类错误。前者在虚假返回时逻辑出错，后者在中断后空转。能用现成的同步器就不要直接用 `LockSupport`。

---

## 四、线程池

### 03-12 ThreadPoolExecutor 的执行流程与状态

> ★★ ｜ 资深 ｜ 高频

**考察意图**：能否准确讲出提交流程，包括"先排队、后扩容"这个反直觉的点，以及 ctl 的设计。

**30 秒版回答**

- 7 个参数：corePoolSize、maximumPoolSize、keepAliveTime、unit、workQueue、threadFactory、handler（拒绝策略）。
- 提交流程：
  1. 工作线程数小于 core 时，先尝试创建带首个任务的工作线程，成功就返回；
  2. 未走这条路径或创建返回 false 时，若仍在运行就尝试入队，成功后复查池状态和线程数；
  3. 未运行或入队失败时，按最大线程数和当前状态尝试增加工作线程。池已关闭时不允许带新任务启动，创建返回 false 时执行拒绝策略。
- **反直觉的一点是先排队、后扩容**。所以用无界队列时 max 形同虚设。Tomcat 11.0.18 的 `TaskQueue.offer()` 在还有空闲工作线程时仍会尝试入队。已提交任务超过现有线程数且线程数未到上限时，才返回 false 促使线程池扩容，见 07-04。
- ctl 是一个 AtomicInteger，高 3 位存运行状态、低 29 位存线程数，一次 CAS 就能同时维护两者（已核对 JDK 25 源码：`COUNT_BITS = Integer.SIZE - 3`）。

**深入剖析**

`execute()` 的完整判断流程：

```mermaid
flowchart TD
    S["execute(task)"] --> A{"工作线程数低于核心数<br/>且 addWorker(task, true)<br/>成功？"}
    A -->|是| B["新工作线程<br/>带首个任务启动"]
    A -->|否| C{"线程池 RUNNING 且<br/>workQueue.offer 成功？"}
    C -->|是| D{"复查时已停止接收<br/>且移除该任务成功？"}
    D -->|是| R["执行拒绝策略"]
    D -->|否| E{"工作线程数为 0？"}
    E -->|是| W["尝试补充工作线程<br/>addWorker(null, false)<br/>不带首个任务"]
    E -->|否| OK["不再增派<br/>工作线程"]
    C -->|否| F{"addWorker(task, false)<br/>成功？"}
    F -->|是| B
    F -->|否| R
```

线程池的五种状态：

```mermaid
stateDiagram-v2
    [*] --> RUNNING
    RUNNING --> SHUTDOWN : shutdown()
    RUNNING --> STOP : shutdownNow()
    SHUTDOWN --> STOP : shutdownNow()
    SHUTDOWN --> TIDYING : 队列为空且线程数为 0
    STOP --> TIDYING : 线程数为 0
    TIDYING --> TERMINATED : terminated() 钩子执行完毕
    TERMINATED --> [*]
```

| 状态 | 接收新任务 | 处理队列中的任务 | 中断执行中的任务 |
| --- | --- | --- | --- |
| RUNNING | 是 | 是 | 否 |
| SHUTDOWN | 否 | 是 | 否（只中断空闲线程） |
| STOP | 否 | 否（队列中的任务被返回给调用方） | 是 |

**线程工厂创建失败会怎样？** 本机 JDK 25 让 `ThreadFactory.newThread` 返回 null，核心数和最大线程数都为 1，队列容量也为 1。首次建线程失败后任务成功入队，补建空工作线程也失败。`submit` 仍返回 Future，实测工作线程数为 0、队列长度为 1、Future 未完成。若工厂直接抛异常，异常还可能传给提交者。排障时要同时看队列、工作线程和创建失败记录。

Worker 的设计：

- `Worker` 继承 AQS 并实现 Runnable，自己就是一把**不可重入**的独占锁，用来标识"正在执行任务"。`shutdown()` 只中断能 `tryLock` 成功的空闲线程，不打断正在执行的任务。
- OpenJDK 25 的 Worker 在构造时把 AQS 状态设为 -1，防止线程池把尚未进入 `runWorker` 的线程当作空闲线程中断。进入 `runWorker` 后先取出首个任务并解锁，再按任务加锁执行。没有首个任务或处理完手头任务后，循环调用 `getTask()`。当前线程数大于 core 或开启 `allowCoreThreadTimeOut` 时使用限时 `poll`，否则使用 `take`。限时等待返回空后，仍需复查线程数和队列，避免有任务却没有线程。

**追问链**

1. **线程池怎么区分"核心线程"和"非核心线程"？**
   不区分。线程本身没有身份标记，只看当前线程数和 core 的大小关系。任何一个线程都可能在 `getTask()` 超时后退出。
2. **核心线程会被回收吗？** 默认不会；调用 `allowCoreThreadTimeOut(true)` 后会。
3. **如何预热线程池？** 调用 `prestartAllCoreThreads()`，在接收流量前创建好全部核心线程。
4. **入队成功就一定会执行吗？** OpenJDK 25 的 `execute` 入队后重新读 `ctl`。若此时已停止接收且还能移除该任务，就调用拒绝策略。若任务保留在队列且工作线程数为 0，则尝试创建一个不带首个任务的工作线程。任务最终能否完成还取决于线程能否创建、任务是否被取消及关闭方式。
5. **Worker 为什么不直接用 ReentrantLock？**
   源码注释给出了原因：要求不可重入，防止任务在执行中调用 `setCorePoolSize` 这类控制方法时，重新获取到自己的锁并把自己中断。
6. **两个提交者都看到还差一个核心线程，会不会都建成功？**
   假设配置不变。OpenJDK 25 的 `addWorker` 先按本次适用的上限检查计数，再对整个 `ctl` 做 CAS，成功后才创建 Worker。另一个提交者 CAS 失败，必须重读状态和计数。若已达到核心数，便退出这次核心线程创建，交回 `execute` 尝试入队。队列满时仍可按最大线程数扩容。若已预留名额却未能启动，`finally` 中的 `addWorkerFailed` 会清理登记、减回计数并复查终止条件。

---

### 03-37 线程池的队列是 FIFO，为什么第三个任务会先于第二个执行？

> ★★ ｜ 资深 / 架构师

**考察意图**　能否用执行路径而非队列名字推断顺序，并把同一业务键的顺序约束落到实现上。

**30 秒版回答**

FIFO 只保证入队元素的取出顺序。线程池可以把新任务直接交给新增工作线程，已有任务还留在队列。即使按顺序取出，多个线程的开始和完成顺序也未必一致。要按订单串行，就让同一订单进入同一个串行执行单元。

**深入剖析**

把核心线程数设为 1，最大线程数设为 2，队列容量设为 1。用锁存器卡住任务 A，提交 B 占满队列，再提交 C。C 会成为第二个工作线程的首个任务。在 C 内观察 B 的状态，等 C 返回之后再观察就晚了，第二个工作线程可能已经取走并做完 B。这里用完成信号控制时序，避免用 sleep 碰运气。

```java
import java.util.concurrent.*;

class FifoPool {
    public static void main(String[] args) throws Exception {
        CountDownLatch gate = new CountDownLatch(1);
        try (ThreadPoolExecutor pool = new ThreadPoolExecutor(
                1, 2, 30, TimeUnit.SECONDS, new ArrayBlockingQueue<>(1))) {
            try {
                Future<Void> a = pool.submit(() -> { gate.await(); return null; });
                Future<String> b = pool.submit(() -> "B");
                Future<String> c = pool.submit(() -> "C saw B done=" + b.isDone());
                System.out.println(c.get(5, TimeUnit.SECONDS));
                gate.countDown();
                a.get();
                System.out.println(b.get());
            } finally {
                gate.countDown();
            }
        }
    }
}
```

本机 OpenJDK 25 编译运行输出

```text
C saw B done=false
B
```

**追问链**

1. **把最大线程数也设成 1 就一定够吗？** 队列满时 CallerRunsPolicy 仍会让提交者越过旧任务。严格有序要在入口确定顺序，使用单消费者、明确的拒绝反馈和有序重试。任务内部再异步提交也可能打乱副作用完成顺序。
2. **线程 T1、T2、T3 要先后执行呢？** 由协调者先 `T1.start()`，等 `T1.join()` 正常返回再启动 T2，依此类推。若反过来先启动 T3，让它在 T2 启动前调用无参 `T2.join()`，这个调用会直接返回，顺序就失效了。若要求前一步成功才继续，使用 `Future.get()` 检查结果，或用 `thenRun` 串接正常完成的阶段。
3. **三个线程轮流输出 0 到 100，为什么末尾有人退不出来？** 沿用 <a href="../10-编码与思维/42-编程题.md#42-02-三个线程按顺序循环打印-abc">42-02</a>，按 `k % 3` 分配，线程 0、1、2 应分别打印 34、34、33 次。用同一监视器时，在锁内用 `while (k <= 100 && k % 3 != me)` 等待，醒来再判断是否结束。打印 100 后将 k 更新到 101 并 `notifyAll()`。只判断是否轮到自己，其他线程可能醒来又永久等待。
4. **给 A 和 B 设置不同延迟就能保证顺序吗？** 延迟只约束任务最早何时有资格运行。本机 JDK 21、25 用两个调度线程，A 立即启动并等待锁存器，再提交延迟 1 毫秒的 B。B 已完成时 A 仍在等待。若 B 依赖 A 成功，就从 A 的正常完成阶段触发 B。

---

### 03-13 线程池参数怎么定？如何动态调整与可观测？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：能否跳出"背公式"，用容量模型、压测、监控和动态调整形成闭环。

**30 秒版回答**

- 经验公式只能给**初始值**：CPU 密集型约为 CPU 核数 + 1；IO 密集型约为 CPU 核数 × (1 + 等待时间 / 计算时间)。
- 更可靠的方法是**利特尔法则**：需要的并发线程数 = 目标 QPS × 平均耗时（秒），再留出余量。
- 真正的答案是**压测 + 监控 + 动态调整**。ThreadPoolExecutor 原生支持运行期调用 `setCorePoolSize`、`setMaximumPoolSize`、`setKeepAliveTime`；队列容量要动态可调，需要自定义可调容量的队列。
- 必须监控的指标：活跃线程数、队列长度与剩余容量、拒绝次数、任务执行耗时与排队耗时的 P99、已完成任务数。
- 隔离：不同业务、不同下游使用不同线程池（舱壁模式），避免一个慢下游拖垮整个服务。

**深入剖析**

用利特尔法则算一个例子：目标 2000 QPS，下游平均耗时 50 ms，需要的并发数 = 2000 × 0.05 = 100 个线程。如果下游耗时涨到 500 ms，需要 1000 个线程。这就是"下游一变慢，上游线程池就被打满"的数学原因。

动态线程池的整体架构：

```mermaid
flowchart LR
    CC["配置中心<br/>Nacos / Apollo"] -->|"推送新参数"| L["配置监听器"]
    L -->|"setMaximumPoolSize<br/>setCorePoolSize<br/>调整队列容量"| TP["业务线程池<br/>统一注册到线程池注册表"]
    TP -->|"活跃线程 / 队列长度<br/>拒绝次数 / 排队耗时"| M["Micrometer 指标"]
    M --> P["Prometheus"]
    P --> G["Grafana 看板"]
    P --> AL["告警规则<br/>队列使用率超过 80%<br/>拒绝次数大于 0"]
    AL -.->|"人工确认后调整"| CC
```

运行期调整大小时要注意调用顺序。JDK 9 起，`setCorePoolSize` 在新的 core 大于 max 时抛 `IllegalArgumentException`，`setMaximumPoolSize` 在新的 max 小于 core 时也会抛：

```java
/**
 * 运行期调整线程池大小：扩容先调 max，缩容先调 core，避免中间状态出现 core > max
 * 入参合法性（newCore <= newMax）由调用入口统一校验
 */
public static void resize(ThreadPoolExecutor pool, int newCore, int newMax) {
    if (newMax >= pool.getMaximumPoolSize()) {
        pool.setMaximumPoolSize(newMax);
        pool.setCorePoolSize(newCore);
    } else {
        pool.setCorePoolSize(newCore);
        pool.setMaximumPoolSize(newMax);
    }
}
```

指标采集可以直接用 Micrometer 的 `ExecutorServiceMetrics.monitor(registry, executor, "orderPool")`，它会输出线程数、活跃数、队列长度、完成数等指标。拒绝次数需要包装拒绝策略自己计数。

**追问链**

1. **队列容量设多大？**
   从"调用方能接受的最大排队时间"反推：队列长度 ≈ 线程数 × (可接受的排队时间 / 平均任务耗时)。超过这个长度，排在后面的任务就算最终被执行，调用方也早已超时，排队只是在浪费内存、拖长故障时间。
2. **拒绝策略怎么选？**
   - 默认 [AbortPolicy](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html) 在饱和或关闭后抛 `RejectedExecutionException`。能接受调用方执行时，池饱和且未关闭可用 `CallerRunsPolicy` 产生背压。但它会占住调用线程（比如 Tomcat 的请求线程），要评估影响。
   - `DiscardPolicy` 静默丢掉新任务。`DiscardOldestPolicy` 在池仍运行时移除队头后重试提交，队头由队列规则决定，在优先队列里可能正是最高优先级的任务。池已关闭时两者都丢弃新任务。
   - JDK 25 的 `DiscardOldestPolicy` 和 `SynchronousQueue` 搭配还有额外风险。队列没有缓冲，若一直没有线程接手，取不到队首又递归触发拒绝，可能耗尽调用栈。关键任务若要求可恢复，要在确认接收前持久化，单靠调用线程代跑无法承诺不丢。
   - **丢弃类策略不要和 `submit()` 一起用**：任务被悄悄丢掉后，返回的 Future 既不完成也不失败，不带超时的 `get()` 会永远阻塞（`DiscardPolicy` 和被 `DiscardOldestPolicy` 挤掉的任务都是这样，已实测）。`CallerRunsPolicy` 也有例外：线程池已经 `shutdown()` 时，它既不执行也不报错，直接丢弃任务。
3. **有了虚拟线程，还需要调线程池吗？**
   虚拟线程不应该池化，但"并发上限"这个约束并没有消失，只是转移到了 Semaphore、连接池和下游限流上，见 03-23。

**架构师加分点**

- 线程池参数本质是**容量规划**问题：先确定 SLA（目标 QPS、P99 耗时、可接受的排队时间），再推导线程数和队列长度，最后用压测验证。
- 开源实现可以参考 dynamic-tp、Hippo4j，但核心原理就是上面这张图：配置推送 + 原生 setter + 可调容量队列 + 指标告警。

**追问　读 1000 个文件，用一个线程还是十个？**

先说清任务是顺序读本地大文件、并发取远端小文件，还是读完还要解压解析。单盘顺序带宽已满时再并发可能增加寻道或排队。远端首字节等待占主导且服务端允许并发时，可以重叠等待。若解析已吃满 CPU，就限制解析并发，让读取端遇到积压时暂停提交。

本机用 OpenJDK 25 在同一目录读 1000 个各 8 KiB 的新写文件，用 [ExecutorCompletionService](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ExecutorCompletionService.html) 每完成一个再补一个，分别限制 1 和 10 个在途任务。两组各跑六次，字节累加结果每次一致，十线程在这批数据上更快。刚写过的文件可能命中页缓存，不能据此估算冷盘表现。实际选型分冷、热缓存测 1、2、4、8、10 路，检查整批耗时、吞吐、磁盘队列、打开文件数和峰值内存，取吞吐接近饱和的最小并发度。

**追问　动态扩容时为什么拒绝数降了，超时却更多？**

队列变长只会把部分拒绝变成等待。先按配置版本记录变更前后的入流量、完成速率、排队分位数和下游等待。如果完成速率没涨而排队增加，检查数据库连接和下游配额，回退本次变更。配置推送要串行校验并读回实际值，避免旧版本覆盖新值。

**追问　核心数和最大数都是 20，同时来 30 个任务，如何分清排队超时和执行慢？**

本机 OpenJDK 25 用闩锁让前 20 个任务全部停在执行中，工作队列容量为 10。再提交 10 个任务后队列长度为 10，第 31 个任务按默认策略被拒绝。这个结果依赖前一批尚未结束，不能把每秒 30 次请求等同于同时有 30 个任务。

在提交时记录单调时钟，在开始和结束时再各记一次，分别统计提交到开始、开始到结束的分位数。[线程池的执行回调](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ThreadPoolExecutor.html)拿不到从未执行的拒绝任务，拒绝和排队取消要另计。若下游只能并发处理 20 个请求，扩到 30 个线程只会把等待移到下游。先限制入口并发，按剩余时间决定要不要排队，真正执行前再检查是否已经过期。

设置线程名的 `ThreadFactory` 只负责创建工作线程，不能改变 `newFixedThreadPool` 的排队上限。要限制积压，必须明确配置有界队列和拒绝策略。任务上下文的清理则放在每次任务的退出路径，见 03-19。

---

### 03-14 线程池中任务的异常为什么"消失"了？如何优雅关闭？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否踩过"异常被吞"的坑，是否理解停机是一条端到端的链路。

**30 秒版回答**

- 普通 Runnable 通过 `execute()` 提交，执行时未捕获的异常会使 Worker 退出，线程池按状态和需要补充工作线程。异常交给线程的 UncaughtExceptionHandler，能否进应用日志取决于异常处理器和标准错误输出的收集方式。
- `submit()` 默认用 FutureTask 包装任务，失败保存在 Future 中。可以通过 `get()` 取出原因，也可在 JDK 19 起用 `state()` 确认失败后读取 `exceptionNow()`。
- 解决办法：
  - 任务内部 try-catch 并打 error 日志（最直接）；
  - 重写 `afterExecute(Runnable r, Throwable t)`，注意 submit 时 `t` 为 null，要从 Future 里取；
  - 通过 ThreadFactory 设置 UncaughtExceptionHandler，只能处理逃出线程执行栈的异常。即使用 execute 直接传入 FutureTask，后者也会捕获任务失败。
- 优雅关闭：`shutdown()` → `awaitTermination(超时)` → 超时后 `shutdownNow()` 中断 → 再等待一次。JDK 19 起 ExecutorService 实现了 AutoCloseable，`close()` 会 shutdown 并等待所有任务结束（已核对 JDK 25 源码）。

**深入剖析**

统一记录异常的线程池：

```java
@Slf4j
public class LoggingThreadPoolExecutor extends ThreadPoolExecutor {

    public LoggingThreadPoolExecutor(int core, int max, long keepAliveSeconds,
                                     BlockingQueue<Runnable> queue, ThreadFactory factory,
                                     RejectedExecutionHandler handler) {
        super(core, max, keepAliveSeconds, TimeUnit.SECONDS, queue, factory, handler);
    }

    @Override
    protected void afterExecute(Runnable r, Throwable t) {
        super.afterExecute(r, t);
        // submit() 提交的任务被包装成 FutureTask，异常不会通过参数 t 传进来
        if (t == null && r instanceof Future<?> future && future.isDone()) {
            try {
                future.get();
            } catch (CancellationException e) {
                t = e;
            } catch (ExecutionException e) {
                t = e.getCause();
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }
        if (t != null) {
            log.error("task execution failed, errorCode={}, task={}", ErrorCode.ASYNC_TASK_FAILED, r, t);
        }
    }
}
```

优雅关闭单个线程池：

```java
public static void gracefulShutdown(ExecutorService pool, Duration timeout) {
    pool.shutdown();                                          // 1. 不再接收新任务，继续处理队列
    try {
        if (!pool.awaitTermination(timeout.toMillis(), TimeUnit.MILLISECONDS)) {
            List<Runnable> dropped = pool.shutdownNow();      // 2. 超时：中断执行中的任务，返回未执行的任务
            log.info("executor force shutdown, droppedTasks={}", dropped.size());
            pool.awaitTermination(timeout.toMillis(), TimeUnit.MILLISECONDS);
        }
    } catch (InterruptedException e) {
        pool.shutdownNow();
        Thread.currentThread().interrupt();
    }
}
```

**架构师加分点**

优雅停机是一条端到端的链路，关掉线程池只是其中一步。顺序错了，会出现"流量还在进，线程池已经关了"的报错：

```mermaid
flowchart TD
    A["K8s 先执行 preStop<br/>再发送 SIGTERM"] --> B["从注册中心下线<br/>网关摘除流量"]
    B --> C["Web 容器停止接收新请求<br/>server.shutdown=graceful"]
    C --> D["MQ 消费者停止拉取消息"]
    D --> E["业务线程池 shutdown<br/>awaitTermination"]
    E --> F["关闭连接池<br/>刷出缓冲日志"]
    F --> G["进程退出<br/>整体须在 terminationGracePeriodSeconds 内完成"]
```

在 Spring 中，`SmartLifecycle` 的 phase 可控制组件的停止次序。`ThreadPoolTaskExecutor` 的提前拒绝、排空队列和限时等待是三个设置。

本机用 Spring 7.0.6 直接向容器中的 `ThreadPoolTaskExecutor` 送入对应的 `ContextClosedEvent`，检查底层线程池的 `isShutdown()`。默认是 false，只设 `setStrictEarlyShutdown(true)` 时为 true，再启用 `setWaitForTasksToCompleteOnShutdown(true)` 后为 false。原因是[这个执行器自 6.1.4 起默认不严格提前关闭](https://docs.spring.io/spring-framework/docs/7.0.6/javadoc-api/org/springframework/scheduling/concurrent/ThreadPoolTaskExecutor.html#setStrictEarlyShutdown(boolean))。等待任务执行完的设置会覆盖提前关闭，延后到销毁阶段处理队列。`setAwaitTerminationSeconds` 另行限制容器等待多久。测试观察的是关闭事件处理后的一刻，并不保证整个停机期间还能提交任务。

**追问链**

1. **`shutdownNow()` 一定能停掉正在执行的任务吗？**
   不一定。它只是调用 `interrupt()`，任务代码不响应中断就停不下来。
2. **用 execute 提交的任务频繁抛异常，有什么额外代价？**
   若异常逃出普通任务，工作线程会退出。反复补充线程会增加创建开销，不能依赖旧线程上的 ThreadLocal 保留状态。
3. **周期任务（`scheduleAtFixedRate`）抛异常会怎样？**
   JDK 调度器的周期任务抛出未捕获异常后，后续执行会被抑制，返回的 Future 异常完成。需要继续调度时在任务边界处理预期异常并告警。Spring 的错误处理策略另见[《34 定时任务》](../07-工程实践与稳定性/34-定时任务.md)34-03。

---

### 03-15 线程池有哪些典型的生产事故？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：有没有真实的线上排障经验，能否从现象推到根因。

**30 秒版回答**

1. **Executors 工厂方法的无界陷阱**：`newFixedThreadPool` 和 `newSingleThreadExecutor` 使用无界的 LinkedBlockingQueue，任务积压导致 OOM；`newCachedThreadPool` 的最大线程数是 `Integer.MAX_VALUE`，线程数暴涨。
2. **父子任务共用一个线程池导致饥饿死锁**：父任务占满全部线程并同步等待子任务，子任务在队列里永远轮不到执行。
3. **在方法内部创建线程池且不关闭**：每次请求 new 一个线程池，线程持续泄漏。
4. **共用 ForkJoinPool 公共池**：`parallelStream` 和不指定线程池的 CompletableFuture 共用 commonPool，有人在里面做阻塞 IO，全局都会变慢，见 03-20、03-21。
5. **上下文丢失或串号**：ThreadLocal 里的 traceId、租户、登录用户在线程池中不传递，或残留到下一个任务，见 03-19。
6. **丢弃策略 + 不带超时的 `Future.get()`**：任务被丢弃后 Future 永远不会完成，调用线程一直阻塞，高峰过后也恢复不了，见 03-13。

**深入剖析**

父子任务饥饿死锁：

```mermaid
flowchart LR
    subgraph POOL["bizPool 的 2 个线程"]
        direction TB
        W1["线程 1<br/>执行父任务 P1<br/>child.join() 阻塞"]
        W2["线程 2<br/>执行父任务 P2<br/>child.join() 阻塞"]
    end
    subgraph QUEUE["bizPool 工作队列"]
        direction TB
        C1["子任务 C1<br/>等待空闲线程"]
        C2["子任务 C2<br/>等待空闲线程"]
    end
    W1 -->|"等 C1 完成"| C1
    W2 -->|"等 C2 完成"| C2
```

C1、C2 只能由 bizPool 的线程执行，而 bizPool 仅有的两个线程正在等它们完成：线程等子任务，子任务等线程，形成循环等待，谁也结束不了。

```java
// 错误示例：父子任务共用 bizPool，并发父任务数达到线程数时整体卡死
CompletableFuture<Order> parent = CompletableFuture.supplyAsync(() -> {
    CompletableFuture<User> child = CompletableFuture.supplyAsync(this::loadUser, bizPool);
    return buildOrder(child.join());     // 在池内线程上同步等待池内的另一个任务
}, bizPool);
```

修复思路（任选其一）：

- 父子任务使用不同的线程池；
- 改为非阻塞编排，用 `thenCombine` / `thenCompose` 代替在池内线程上 `join()`；
- 迁移到虚拟线程 + 结构化并发，等待不再占用平台线程。

排查特征：jstack 中线程池的所有线程都停在 `CompletableFuture.join` 或 `FutureTask.get` 上，同时队列长度不为 0、CPU 很低。

**追问链**

1. **怎么发现线程泄漏？**
   监控 JVM 存活线程数（Micrometer 的 `jvm.threads.live`）是否持续上涨；用 jstack 按线程名前缀统计。看到 `pool-1234-thread-1` 这种编号不断增大的线程名，基本可以断定有人在方法里创建线程池。
2. **为什么要给线程池起业务名字？**
   出问题时 jstack 里一眼就能看出是哪个线程池、属于哪个业务。可以用 `Thread.ofPlatform().name("order-pool-", 0).factory()`（JDK 21+）或 Guava 的 `ThreadFactoryBuilder` 设置名称前缀。
3. **定时线程池会像缓存线程池那样不断扩线程吗？**
   `newCachedThreadPool` 用 `SynchronousQueue` 直接交接任务，没有空闲线程接手时可能不断建线程。`newScheduledThreadPool` 使用无界延迟队列，主要靠核心线程执行，调大 `maximumPoolSize` 无助于消化积压。还要看取消的任务是否留在队列里。本机 JDK 21 和 25 各提交一个次日到期的任务，取消后队列长度仍为 1。清理旧任务并开启 `setRemoveOnCancelPolicy(true)` 后再测，取消后为 0。

---

## 五、并发容器与工具类

### 03-16 ConcurrentHashMap 如何实现线程安全与协作扩容？

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：是否掌握锁粒度设计、无锁读、多线程协作扩容这三个核心设计。

**30 秒版回答**

- JDK 7 使用 Segment 分段锁：Segment 继承 ReentrantLock，默认 16 段。
- JDK 8 至今（JDK 25 的核心设计没有变化）：数组 + 链表 / 红黑树。**桶为空时用 CAS 插入，桶不为空时 synchronized 锁住桶的头节点**，锁粒度细化到单个桶。
- 读操作完全无锁：Node 的 `val` 和 `next` 是 volatile；读取数组元素用的是 Acquire 语义（JDK 25 的 `tabAt` 调用 `U.getReferenceAcquire`，已核对）。
- 扩容由多线程协作完成：每个线程按 stride（最少 16 个桶）领取一段桶区间，从高到低逐桶迁移。迁移完的桶放一个 ForwardingNode（hash = MOVED = -1）占位。其他线程 put 时遇到它会先 `helpTransfer` 帮忙扩容；get 遇到它会转到新表查找。
- 计数借鉴 LongAdder：`baseCount + CounterCell[]`，避免所有线程争抢一个计数器。

**深入剖析**

`putVal` 的主流程：

```mermaid
flowchart TD
    P["put(key, value)"] --> N{"key 或 value 为 null?"}
    N -->|"是"| NPE["抛出 NullPointerException"]
    N -->|"否"| H["spread(hash) 计算桶下标"]
    H --> T{"table 尚未初始化?"}
    T -->|"是"| INIT["initTable()<br/>CAS 把 sizeCtl 设为 -1<br/>抢到才能初始化"]
    INIT --> H
    T -->|"否"| E{"桶为空?"}
    E -->|"是"| CAS["CAS 放入新节点<br/>失败则自旋重试"]
    E -->|"否"| M{"头节点 hash == MOVED?"}
    M -->|"是"| HELP["helpTransfer()<br/>先帮忙扩容"]
    HELP --> H
    M -->|"否"| SYNC["synchronized 锁住头节点<br/>链表尾插或红黑树插入"]
    SYNC --> TREE{"插入前已有 8 个节点?"}
    TREE -->|"是"| TB["treeifyBin()<br/>表长小于 64 时<br/>优先扩容而不是树化"]
    TREE -->|"否"| ADD["addCount()<br/>计数并判断是否需要扩容"]
    TB --> ADD
    CAS --> ADD
```

多线程协作扩容（迁移过程的空间关系用图更直观）：

![ConcurrentHashMap 多线程协作扩容](assets/03-16-chm-transfer.svg)

源码细节（已核对 JDK 25）：

- `stride = (NCPU > 1) ? (n >>> 3) / NCPU : n`，小于 `MIN_TRANSFER_STRIDE`（16）时取 16。
- `MOVED = -1`（ForwardingNode），`TREEBIN = -2`（红黑树根），`RESERVED = -3`（`computeIfAbsent` 等方法计算期间的占位节点）。
- 树化条件：`TREEIFY_THRESHOLD = 8` 且表长不小于 `MIN_TREEIFY_CAPACITY = 64`。具体在第几个节点触发，见[《02 集合类》](02-集合类.md)02-07 的实测表。
- 构造参数的含义和 HashMap 不同：`new HashMap<>(16)` 的表长是 16，`new ConcurrentHashMap<>(16)` 的表长是 **32**（实测；传 32、64 时分别是 64、128）。它会按 `1 + 参数 / 0.75` 先放大再取 2 的幂，也就是把参数理解为"预计放多少个元素"，所以直接传元素个数就行，不必自己再除以 0.75。

`sizeCtl` 在不同阶段的含义：

| sizeCtl 的值 | 含义 |
| --- | --- |
| 0 | 未初始化，使用默认容量 16 |
| -1 | 正在初始化 |
| 其他负数（扩容中） | 高 16 位是 resizeStamp（标识这一轮扩容），低 16 位是 1 + 正在参与扩容的线程数 |
| 正数 | 初始化前表示初始容量；初始化后表示下次扩容的阈值（0.75n） |

**追问链**

1. **为什么 key 和 value 都不允许为 null？**
   并发场景下，`get` 返回 null 时无法区分"不存在"和"值为 null"，又不能像 HashMap 那样用 `containsKey` 再确认一次，因为两次调用之间可能被其他线程修改。
2. **`size()` 准确吗？**
   不是强一致的快照，只是一个估计值。数量可能超过 int 范围时用 `mappingCount()`。
3. **为什么锁头节点用 synchronized，而不是 ReentrantLock？**
   桶的数量非常多，每个桶配一个 ReentrantLock 对象内存开销太大；synchronized 直接锁头节点，不需要额外对象，无竞争时成本也很低。
4. **用了 ConcurrentHashMap 就一定线程安全吗？**
   不是。单个方法是原子的，组合起来不是。`if (!map.containsKey(k)) map.put(k, v)` 要改成 `putIfAbsent` 或 `computeIfAbsent`。

**生产实践 / 踩坑**

- **`computeIfAbsent` 的函数里不要修改同一个 map**：JDK 8 中可能死循环（JDK-8062841），JDK 9 起会检测到并抛出 `IllegalStateException: Recursive update`。
- **`computeIfAbsent` 的函数里不要做远程调用或其他慢操作**：函数执行期间持有桶锁，同一个桶上的其他写操作都会被阻塞。用它做本地缓存加载时，函数要么足够快，要么改用 Caffeine 这类专门的缓存组件。
- **读多写少的热点路径，先 `get` 再 `computeIfAbsent`**：很多人以为 key 已存在时 `computeIfAbsent` 不加锁，实际上不一定。让另一个线程占住同一个桶 1 秒，再访问桶内**已存在**的 key（实测）：

  | 操作 | JDK 8u341 | JDK 11 / 21 / 25 |
  | --- | --- | --- |
  | `computeIfAbsent`，key 是桶内第 1 个节点 | 等了 1 秒 | 0 ms |
  | `computeIfAbsent`，key 是桶内第 2 个节点 | 等了 1 秒 | **仍然等了 1 秒** |
  | `get` | 0 ms | 0 ms |

  JDK 9 起只对"桶里第一个节点就是它"的情况免锁，排在后面的仍要锁桶。写成 `V v = map.get(k); return v != null ? v : map.computeIfAbsent(k, loader);` 就能避开。

**追问　JDK 8 为什么不再靠固定的 Segment 加锁？**

固定分段时，不同桶落在同一段也要争同一把锁。改成空桶 CAS、普通非空桶锁桶头后，冲突范围可以缩小到一个桶。OpenJDK 25 的 `putVal` 在 `synchronized (f)` 内还会重新检查 `tabAt(tab, i) == f`，避免等待期间桶头已被替换却继续向旧结构写入。复用已有节点作监视器，可以省去为每个桶配置独立锁对象的空间。这里需要的是短临界区互斥，用不到可中断排队、超时获取等能力。不能由此推论 synchronized 在所有负载下都更快。

**追问　不允许 null 键也是为了区分 get 的返回值吗？**

返回值歧义直接解释的是禁止 null **值**。不能从这个理由推出 null **键** 在并发容器中无法实现。键和值都不允许 null 是 ConcurrentHashMap 的 API 约定。

---

### 03-17 CountDownLatch、CyclicBarrier、Semaphore 的区别

> ★★ ｜ 资深 ｜ 高频

**考察意图**：能否讲清三者的语义差异、实现方式和适用场景，而不是混用。

**30 秒版回答**

- CountDownLatch：一个或多个线程**等待 N 个事件完成**，计数归零后无法重置。
- CyclicBarrier：N 个线程**互相等待**，全部到齐后一起继续，之后自动重置，可以循环使用。
- Semaphore：控制**同时访问某资源的线程数**，用于限流和资源池。

**深入剖析**

| 维度 | CountDownLatch | CyclicBarrier | Semaphore |
| --- | --- | --- | --- |
| 语义 | 等待 N 个事件 | N 个线程互相等待 | 控制并发数 |
| 实现 | AQS 共享模式，state = 剩余计数 | ReentrantLock + Condition，按"代"（generation）管理 | AQS 共享模式，state = 剩余许可 |
| 能否复用 | 否 | 是，到齐后自动重置 | 是，归还许可即可 |
| 谁来推进 | 任意线程调用 `countDown()` | 参与线程自己调用 `await()` | `acquire()` / `release()`，可以由不同线程释放 |
| 异常影响 | 任务失败不会自动减计数，漏掉 `countDown()` 会让等待者继续等 | 在线程到齐前，等待者因中断或超时退出会打破本轮屏障，其他等待者通常收到 `BrokenBarrierException` | `acquire()` 因中断失败时未取得许可，不应为该次调用执行 `release()` |
| 典型场景 | 主线程等待多个子任务、启动时等待依赖就绪 | 多阶段并行计算、压测时让所有线程同时开始 | 限流、资源池、虚拟线程的并发上限 |

另外还有 Phaser：可以动态增减参与方的多阶段屏障，相当于更灵活的 CyclicBarrier。

用 Semaphore 限制对某个下游的并发调用数：

```java
public class InventoryGateway {
    private static final int MAX_CONCURRENT_CALLS = 50;
    private static final long ACQUIRE_TIMEOUT_MS = 100;

    private final Semaphore permits = new Semaphore(MAX_CONCURRENT_CALLS);
    private final InventoryClient client;

    public InventoryGateway(InventoryClient client) {
        this.client = client;
    }

    public Stock query(long skuId) throws InterruptedException {
        if (!permits.tryAcquire(ACQUIRE_TIMEOUT_MS, TimeUnit.MILLISECONDS)) {
            throw new BizException(ErrorCode.DOWNSTREAM_BUSY);
        }
        try {
            return client.query(skuId);
        } finally {
            permits.release();
        }
    }
}
```

**追问链**

1. **`countDown()` 应该写在哪里？**
   必须写在 finally 里。否则子任务抛异常时计数减不到 0，主线程会永远 `await()`。主线程最好使用带超时的 `await(timeout, unit)`。
2. **Semaphore 的 `release()` 有什么陷阱？**
   它不校验调用者是否真的 acquire 过，多调用一次 `release()` 就会凭空多出一个许可。所以 acquire 失败的分支绝对不能走到 release。
3. **单机 Semaphore 能做集群限流吗？**
   不能，它只限制当前 JVM。集群限流要用 Redis 计数或 Sentinel 的集群流控，见[《26 高可用》](../06-三高与架构/26-高可用.md)。

**追问　10 个线程都就绪才起跑，全部结束再公布成绩，一个计数器够吗？**

把三个事件分开。裁判等 `ready(10)` 归零，再把 `start(1)` 减到零。每个选手先报告就绪再等发令，退出时在 `finally` 里减少 `done(10)`。裁判等 `done` 归零后还要检查每个任务的结果，结束也可能是异常退出。一次放行不保证同时获得 CPU。

如果固定线程池只有 5 个工作线程，前 5 人等发令，队列里的 5 人却始终不能就绪。让裁判在池外协调，给每个参赛任务留出执行机会，等待设超时。提交被拒绝或就绪超时时，取消已提交的任务并终止本轮，避免只等永远凑不齐的计数。

---

### 03-18 BlockingQueue 有哪些实现？线程池里怎么选？

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否了解各实现的有界性和锁结构，能否结合线程池行为选型。

**30 秒版回答**

- 线程池默认首选**有界队列**：`ArrayBlockingQueue` 或指定容量的 `LinkedBlockingQueue`，再配合合理的拒绝策略。
- 希望"先扩容、后排队"（Web 请求类）：用 `SynchronousQueue` 加较大的 max，或者参考 Tomcat 的 TaskQueue。
- 延迟任务用 `DelayQueue`（单机）；定时任务直接用 `ScheduledThreadPoolExecutor`。
- 最大的坑是 `LinkedBlockingQueue` 不指定容量时默认是 `Integer.MAX_VALUE`，实际等于无界。

**深入剖析**

| 实现 | 有界性 | 锁结构 | 特点与场景 |
| --- | --- | --- | --- |
| ArrayBlockingQueue | 有界，必须指定容量 | 一把 ReentrantLock + notEmpty / notFull 两个 Condition | 数组预分配，入队不产生新节点对象；入队和出队互斥 |
| LinkedBlockingQueue | 可选，默认 Integer.MAX_VALUE | putLock / takeLock 两把锁 + AtomicInteger 计数 | 入队和出队可以并行；**不指定容量是 OOM 的常见源头** |
| SynchronousQueue | 容量为 0 | 无锁，基于 CAS | 直接移交，必须马上有线程接手；`newCachedThreadPool` 使用它 |
| PriorityBlockingQueue | 无界 | 一把锁 | 按优先级出队 |
| DelayQueue | 无界 | 一把锁 + leader-follower | 元素到期才能取出 |
| LinkedTransferQueue | 无界 | 无锁，基于 CAS | `transfer()` 会等到消费者真正取走元素 |
| LinkedBlockingDeque | 可选 | 一把锁 | 双端队列 |

DelayQueue 的 leader-follower 设计：只有一个 leader 线程按队首元素的剩余延迟做限时等待，其余线程无限期等待。队首元素到期后 leader 取走元素，并唤醒一个 follower 成为新的 leader。这样避免了所有消费者在同一时刻被定时唤醒。

**追问链**

1. **add / offer / put 有什么区别？**
   队列满时，`add` 抛 `IllegalStateException`，`offer` 返回 false（也可以带超时），`put` 一直阻塞。出队对应 `remove`、`poll`、`take`。
2. **为什么 LinkedBlockingQueue 用两把锁，ArrayBlockingQueue 只用一把？**
   链表的头尾是不同的节点，入队和出队天然操作不同的数据，用 AtomicInteger 维护计数后就能用两把锁并行。数组实现里两端共享 `count` 和数组，Doug Lea 选择了单锁，换取实现的简单。
3. **用 DelayQueue 做订单超时关闭有什么问题？**
   数据只在单机内存里：重启会丢，也不能水平扩展。分布式场景要用 RocketMQ 定时消息、Redis ZSet 或时间轮，见[《34 定时任务》](../07-工程实践与稳定性/34-定时任务.md)。

---

### 03-19 ThreadLocal 原理、内存泄漏与线程池上下文传递

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否讲清引用链，分清"内存泄漏"和"数据串号"这两类问题，以及在线程池和虚拟线程下的上下文传递方案。

**30 秒版回答**

- 数据不是存在 ThreadLocal 里，而是存在**线程**里：每个 Thread 持有一个 ThreadLocalMap，key 是 ThreadLocal 对象（**弱引用**），value 是存入的值（**强引用**）。冲突用开放寻址（线性探测）解决，哈希增量 `0x61c88647` 让下标分布更均匀。
- 泄漏链路是 Thread → ThreadLocalMap → Entry → value。键被回收后，仍在表中的过期项会继续强引用值。OpenJDK 25 的 `getEntry` 直接命中就返回，只有未命中后沿探测路径碰到过期项才会清理它，不能指望下一次 `get()` 扫完整张表。
- **串号**：仍被静态字段强引用的键不会过期，复用同一工作线程时可能读到上个请求残留的值。请求入口设置的值应在 `finally` 中 `remove()`。
- `InheritableThreadLocal` 在**创建线程**时继承，无法按每次提交更新。本机 JDK 21 和 25 用单线程池首次提交时创建工作线程，提交者先后设置两个不同值，两次任务读到的都是第一个值。按任务传递可以用 TransmittableThreadLocal（TTL）包装执行器。JDK 25 的 ScopedValue 见 03-24。

**深入剖析**

```mermaid
flowchart LR
    subgraph CODE["业务代码"]
        REF["静态字段 USER<br/>static final ThreadLocal"]
    end
    subgraph HEAP["堆"]
        TL["ThreadLocal 对象"]
        T["Thread<br/>线程池中的线程，长期存活"]
        MAP["ThreadLocalMap"]
        ENTRY["Entry"]
        V["value：LoginUser 对象"]
    end
    REF -->|"强引用"| TL
    T -->|"threadLocals 字段"| MAP
    MAP --> ENTRY
    ENTRY -.->|"key：弱引用"| TL
    ENTRY -->|"value：强引用"| V
```

从图上能看出两件事：

1. 只要 `USER` 这个静态字段还在，ThreadLocal 对象就不会被回收，弱引用根本不起作用。
2. `remove()`、覆盖旧值或清理过期项都能切断对旧值的这条引用。如果值又直接或间接指向键，沿这条强引用链还能找回键，弱引用也无济于事。

标准用法：在请求入口统一设置和清理。

```java
public final class UserContext {
    private static final ThreadLocal<LoginUser> HOLDER = new ThreadLocal<>();

    private UserContext() {
    }

    public static void set(LoginUser user) {
        HOLDER.set(user);
    }

    public static LoginUser get() {
        return HOLDER.get();
    }

    public static void clear() {
        HOLDER.remove();
    }
}

// Filter 或拦截器中：保证 finally 里一定清理
try {
    UserContext.set(user);
    chain.doFilter(request, response);
} finally {
    UserContext.clear();
}
```

线程池上下文传递的几种方案：

| 方案 | 原理 | 适用 |
| --- | --- | --- |
| TransmittableThreadLocal | 包装 Runnable / Executor，提交时捕获、执行时回放、结束后恢复 | 存量项目、ThreadLocal 种类多 |
| Spring `TaskDecorator` | 在 `ThreadPoolTaskExecutor` 上包装任务，手动复制上下文 | Spring 项目中的少量上下文 |
| Spring 6.1+ `ContextPropagatingTaskDecorator` | 基于 Micrometer context-propagation 自动传递已注册的上下文（如 traceId、MDC） | Spring Boot 3.2+ 的可观测性场景 |
| ScopedValue | 不可变绑定，在结构化并发的子任务中自动继承 | JDK 25+ 的新代码 |

TTL 的用法：

```java
private static final TransmittableThreadLocal<String> TRACE_ID = new TransmittableThreadLocal<>();

// 包装业务线程池，提交任务时自动捕获、执行时自动回放
ExecutorService ttlPool = TtlExecutors.getTtlExecutorService(bizPool);
```

**追问链**

1. **key 为什么用弱引用，而不是强引用？**
   如果 key 是强引用，即使业务代码不再持有这个 ThreadLocal（例如作为实例字段的 ThreadLocal 随对象一起失效），只要线程活着它就无法回收。弱引用至少保证 ThreadLocal 对象能被回收，并留下 key 为 null 的标记，方便之后清理。
2. **value 为什么不也用弱引用？**
   如果 value 只被 Entry 弱引用，GC 之后 `get()` 就会拿到 null，而业务代码明明还没有 remove，语义就错了。
3. **虚拟线程下使用 ThreadLocal 有什么问题？**
   每个虚拟线程有自己的绑定。在线程池里，用 ThreadLocal 缓存的对象可以由同一工作线程先后执行的任务复用。改成每个任务新建一个虚拟线程后，如果每个任务都初始化昂贵副本，峰值内存就会随并发任务数增长。
4. **Tomcat 热部署时，ThreadLocal 为什么会导致 ClassLoader 泄漏？**
   value 引用了 Web 应用中的类，而线程属于 Tomcat 的线程池、比应用活得久。于是整个 WebappClassLoader 和它加载的所有类都无法卸载。Tomcat 在停止应用时会检测到这种情况并打印告警日志。

**追问　父线程在构造子线程后、启动前换了值，子线程能读到吗？**

本机 JDK 21、25 用默认 `InheritableThreadLocal` 绑定列表 `[A]`，构造子线程后，父线程改绑 `[B]`，再给原列表追加 C，最后启动子线程。子线程读到 `[A, C]`。构造时继承的是当时的引用，后续更换绑定互不影响，但原对象仍可共享。要隔离内容就传不可变快照。

**追问　任务结束后直接 remove，为什么外层请求的 traceId 也没了？**

线程池饱和且仍在运行时，`CallerRunsPolicy` 可能让调用线程自己跑任务。嵌套任务也可能在已有上下文的线程里执行。包装器应在提交时捕获需要传递的不可变字段，真正执行前备份当前线程的旧值，安装快照，在 `finally` 中恢复旧值，原先没有才清理。验证时用一个工作线程先后提交两个租户的任务，再让队列满载触发调用者执行，分别检查任务内、任务后和抛异常后的上下文。不要把连接、事务或整个可变请求对象跨线程传递。

---

## 六、异步编排

### 03-20 CompletableFuture 怎么用？生产中有哪些坑？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：能否写出带超时、降级、异常处理的并行聚合代码，是否了解默认线程池和取消语义的坑。

**30 秒版回答**

- 编排能力：串行用 `thenApply` / `thenCompose`，并行聚合用 `thenCombine` / `allOf` / `anyOf`，异常处理用 `exceptionally` / `handle` / `whenComplete`，超时用 `orTimeout` / `completeOnTimeout`（JDK 9+）。
- **坑 1：默认线程池**。不传 Executor 的 `supplyAsync` 通常使用 ForkJoinPool 公共池，和 `parallelStream` 等共用。公共池并行度为 1 时，JDK 21 和 25 的选择不同，见下方实测。阻塞 IO 建议显式指定独立的执行器。
- **坑 2：异常被包装**。任务抛出普通业务异常时，`join()` 抛 `CompletionException`，`get()` 抛 `ExecutionException`，可用 `getCause()` 追查。直接读取已取消的阶段则会抛 `CancellationException`。异常完成会跳过依赖正常结果的 `thenApply`。
- **坑 3：超时不等于取消**。`orTimeout` 只是让这个 future 以 TimeoutException 结束，**不会中断底层正在执行的任务**；对 CompletableFuture 调用 `cancel(true)` 也不会中断执行线程。超时的任务会继续占用线程和下游连接。
- **坑 4：非 Async 回调在哪个线程执行不确定**。`thenApply` 可能在完成前一步的线程执行，也可能在注册回调的线程执行。耗时逻辑要用 `thenApplyAsync(fn, executor)`。
- **坑 5：上下文不传递**。切换执行线程后，不能指望自动读到本次请求的 traceId 和登录用户，见 03-19。
- **坑 6：线程池拒绝策略影响降级**。用 `AbortPolicy` 时，`supplyAsync` 在提交阶段就可能抛出 `RejectedExecutionException`，后面的 `exceptionally` 尚未注册。静默丢弃则可能留下一个永不完成的阶段，见 03-13。

**深入剖析**

**实测：2 核容器上的默认线程池（JDK 21 与 JDK 25 行为不同）**

用 `-XX:ActiveProcessorCount=2` 模拟 2 核容器，不传 Executor 提交 4 个各 sleep 1 秒的任务：

| JDK | commonPool 并行度 | 4 个任务总耗时 | 执行线程 |
| --- | --- | --- | --- |
| 21 | 1 | 约 1 秒 | `Thread-0` ~ `Thread-3`（每个任务新建一个线程） |
| 25 | 1 | **约 4 秒** | 只有 `ForkJoinPool.commonPool-worker-1`（串行） |
| 21 / 25（8 核） | 7 | 约 1 秒 | commonPool 的 4 个 worker |

原因（已核对源码）：

- JDK 21 / 24：`ASYNC_POOL = USE_COMMON_POOL ? ForkJoinPool.commonPool() : new ThreadPerTaskExecutor()`，其中 `USE_COMMON_POOL` 要求公共池并行度大于 1。2 核时并行度是 2 − 1 = 1，于是退化为**每个任务新建一个线程**。
- JDK 25：改为 `ForkJoinPool.asyncCommonPool()`，始终使用公共池（只有并行度被配置成 0 时才调到 2）。本次 2 核实验里，4 个任务由同一个工作线程依次执行。

本例的 `Thread.sleep` 不会主动通知公共池补偿阻塞。公共池的目标并行度并非线程总数上限。例如工作线程通过 `ForkJoinPool.managedBlock` 等待时，池可能唤醒或新建补偿线程。升级 JDK 后应按实际 CPU 配额和等待方式复测，阻塞 IO 建议显式指定独立的执行器。

并行调用多个下游、带超时与降级的聚合写法：

```java
public ProductDetail queryDetail(long skuId) {
    // 核心数据：超时直接失败
    CompletableFuture<Sku> sku = CompletableFuture
            .supplyAsync(() -> skuClient.query(skuId), ioPool)
            .orTimeout(200, TimeUnit.MILLISECONDS);
    // 非核心数据：超时或异常时降级为默认值
    CompletableFuture<Price> price = CompletableFuture
            .supplyAsync(() -> priceClient.query(skuId), ioPool)
            .orTimeout(150, TimeUnit.MILLISECONDS)
            .exceptionally(e -> Price.UNKNOWN);
    CompletableFuture<Stock> stock = CompletableFuture
            .supplyAsync(() -> stockClient.query(skuId), ioPool)
            .orTimeout(150, TimeUnit.MILLISECONDS)
            .exceptionally(e -> Stock.UNKNOWN);

    // sku 失败时 join 抛出 CompletionException，交给统一异常处理
    return CompletableFuture.allOf(sku, price, stock)
            .thenApply(ignored -> new ProductDetail(sku.join(), price.join(), stock.join()))
            .join();
}
```

这段代码还剩三个问题，面试时能主动说出来很加分：

1. **使用 `AbortPolicy` 时，价格或库存提交被拒也会导致整个接口报错**。拒绝发生在提交阶段，`exceptionally` 接不到。把提交包一层，拒绝也变成"失败的 future"，就能统一降级（JDK 21、25 实测）：

   ```java
   /** 提交阶段被拒绝时返回失败的 future，让后面的 exceptionally 能够接住 */
   private <T> CompletableFuture<T> supply(Supplier<T> task) {
       try {
           return CompletableFuture.supplyAsync(task, ioPool);
       } catch (RejectedExecutionException e) {
           return CompletableFuture.failedFuture(e);
       }
   }
   ```

2. **降级逻辑可能占用共享的定时线程**。超时由共享的延迟调度线程触发（JDK 17、21 上叫 `CompletableFutureDelayScheduler`，JDK 25 上是 `ForkJoinPool.commonPool-delayScheduler`）。本机 JDK 21、25 上，超时前注册的 `exceptionally` 在调度线程执行，超时完成后由主线程注册的回调则在主线程执行。在回调中查库或调备用接口，可能拖延其他 future 的超时处理。实测回调里睡 1.5 秒，另一个 200 ms 的超时拖到约 1.6 秒才触发。需要做 IO 的降级要写成 `exceptionallyAsync(fn, executor)`（JDK 12+）。
3. **sku 超时失败后，price 和 stock 仍会执行到底**，没有被取消。这正是结构化并发要解决的问题，见 03-24。

**追问链**

1. **`thenCompose` 和 `thenApply` 有什么区别？**
   类似 Stream 的 `flatMap` 和 `map`。函数本身返回 CompletableFuture 时用 `thenCompose`，否则会得到嵌套的 `CompletableFuture<CompletableFuture<T>>`。
2. **`allOf` 的结果怎么拿？**
   `allOf` 返回 `CompletableFuture<Void>`，要逐个 `join()` 各个子 future 取值。任一子任务失败，`allOf` 也以异常结束，但**不会取消其他子任务**。
3. **JDK 19 之后 Future 有哪些新方法？**
   用 `state()` 判断状态。只有成功时才能调 `resultNow()`，失败时才能调 `exceptionNow()`，状态不匹配会抛 `IllegalStateException`。
4. **`whenComplete` 记录了异常，下一步就能正常执行吗？** 回调正常返回时，`whenComplete` 保留上游的结果或异常。`exceptionally` 只在异常时提供替代值，`handle` 正常、异常都能转换。恢复后要接着用返回的新阶段，原阶段仍然失败。
5. **`anyOf` 能保证拿到第一个成功的结果吗？** 它会接受异常完成。本机 JDK 21、25 传入一个已失败的阶段和一个未完成的阶段，`anyOf` 立即异常完成，`allOf` 则等第二个阶段完成才报错。要取首个成功结果，需另外处理全部失败的情况。

**追问　前一步完成和下一步注册同时发生，回调会丢吗？**

读 OpenJDK 25 的 `CompletableFuture`，核心字段是结果 `result` 和依赖动作栈 `stack`。未完成时注册方尝试把动作压栈，完成方用 CAS 发布结果，再由 `postComplete` 弹出依赖并尝试触发。注册方也会复查完成状态并尝试触发，避免错过通知。普通的单源变换有认领机制，多个触发尝试不会让同一个用户函数执行两遍。非 Async 变换可能由完成线程或发现结果已就绪的调用线程执行，不能假定固定线程，也不能用多个并列回调的注册顺序约束执行顺序。

**追问　批量代扣用 allOf，三笔中一笔失败，能把整批重跑吗？**

[allOf](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletableFuture.html#allOf(java.util.concurrent.CompletableFuture...)) 等所有传入的任务阶段完成，任一异常会使聚合阶段异常完成。它不会撤销成功的扣款，也不能证明超时的远端没扣。先存批次和每笔固定业务号，限制同时在途的数量，用每笔的 `handle` 收集结果，分别落成成功、明确失败、结果未知。成功保留，明确失败按规则决定能否重试，未知先查单。进程重启也从明细恢复，不能依赖内存中的 Future。若业务要求整批撤销，需有可追踪的退款或冲正流水，补偿本身也可能失败。

---

### 03-21 ForkJoinPool 的工作窃取；parallelStream 为什么要慎用？

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否理解工作窃取的队列设计，是否了解公共池共享带来的隔离问题。

**30 秒版回答**

- ForkJoinPool 的每个工作线程有自己的双端队列。默认模式下，线程从队列一端压入、取出自己 fork 出的子任务（LIFO，局部性好），空闲线程从**别的线程队列的另一端**窃取任务（FIFO，偷到的通常是更大的任务，和队列主人的冲突也更少）。
- 它适合**可以递归拆分的 CPU 密集型**任务（分治、并行流），不适合阻塞 IO。
- 从普通线程发起时，`parallelStream` 通常使用 JVM 共享的公共池，默认目标并行度通常为 `max(1, 可用处理器数 - 1)`。调用线程也可能参与，实际参与线程数取决于拆分和调度。10 核机器曾实测并行度 9，执行线程 10 个，其中一个是 `main`。在并行流里调 RPC 或查库，可能拖慢共用该池的其他并行流和异步任务。
- 下面这些情况，并行流可能比串行更慢：数据量小、数据源难拆分（如 LinkedList）、有顺序依赖的操作（`forEachOrdered`、`limit`）、大量装箱拆箱。

**深入剖析**

```mermaid
flowchart LR
    THIEF["Worker 2<br/>自己的队列已空"] -.->|"② 从 base 端窃取最早的 T1（FIFO）"| BASE
    subgraph DQ["Worker 1 的双端队列"]
        direction LR
        BASE["base 端<br/>T1 最早"] --- T2["T2"] --- T3["T3"] --- TOP["top 端<br/>T4 最新"]
    end
    TOP -->|"① 队列主人从 top 端 push / pop（LIFO）"| OWNER["Worker 1<br/>队列的主人"]
```

把 parallelStream 放进自定义池执行，可以与公共池隔离：

```java
ForkJoinPool pool = new ForkJoinPool(8);
try {
    List<Integer> ids = List.of(2, 5, 8);
    List<Integer> squares = pool.submit(
            () -> ids.parallelStream().map(i -> i * i).toList()).get();
    System.out.println(squares);
} finally {
    pool.shutdown();
}
```

这个技巧依赖并行流在当前 ForkJoin 工作线程所属池里提交子任务的实现细节。验证时要真正消费计算结果。对已知长度的列表，`map` 不改变元素个数，`count()` 可以直接返回长度。本机 JDK 21 和 25 给映射函数加计数器，使用 `count()` 得到 3，映射函数调用 0 次。改用 `toList()` 得到 `[4, 25, 64]`，调用 3 次。

**追问链**

1. **RecursiveTask 怎么写效率更高？**
   在 `compute()` 里 fork 一支，自己直接计算另一支，最后再 join。以原地快排为例，若分区把枢轴放到最终位置 p，左右子任务处理闭区间 `[lo, p-1]` 和 `[p+1, hi]`。小分区直接串行排序。若每次都把最小值选作枢轴，一侧始终为空，工作窃取也无法制造并行性。
2. **公共池的并行度能改吗？** 可以，通过 `-Djava.util.concurrent.ForkJoinPool.common.parallelism=N`。
3. **虚拟线程用的是公共池吗？**
   不是。虚拟线程的调度器是一个**单独的** ForkJoinPool，并且以 FIFO 模式（asyncMode = true）运行（已核对 JDK 25 `VirtualThread.createDefaultScheduler`）。
4. **JDK 25 的 ForkJoinPool 有什么新变化？**
   JDK 25 中 ForkJoinPool 实现了 `ScheduledExecutorService` 接口，可以直接提交延迟任务和周期任务（已核对：JDK 24 源码中还没有，JDK 25 中已经有）。

**追问　并行流只影响速度吗？为什么同一组数据求和结果会变？**

数据源通过 [Spliterator](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/stream/package-summary.html) 拆分，分区独立归约，再合并局部结果。累加函数应满足结合律，初始值应是单位元。给整数加法传 10 做初始值，会让多个分区分别多加一次 10。

本机 OpenJDK 25 以 `-XX:ActiveProcessorCount=4` 对 1 到 4 执行 `reduce(10, Integer::sum)`，串行为 20，并行为 50。改用 0 做单位元，最后统一加 10，结果为 20。实际分区数由实现和数据源决定，不能用处理器数反推需要扣掉多少。若要比较性能，先验证语义一致，再把拆分、装箱、合并和保序的开销都计入。

---

### 03-27 FutureTask 的原理是什么？get 为什么会阻塞，cancel 真的能停掉任务吗？

> ★★ ｜ 资深 ｜ 中频

**考察意图**：`submit()` 返回的 Future 背后就是 FutureTask。讲清它的状态机，才能解释"异常为什么被吞""取消为什么没生效""同一个任务为什么只执行一次"。

**30 秒版回答**

- FutureTask 同时实现了 `Runnable` 和 `Future`：线程池把它当任务执行，调用方把它当凭证取结果。`submit()` 内部就是把 Callable 包成 FutureTask 再 `execute`。
- 核心是四个字段（已核对 JDK 25 源码）：
  - `state`：volatile 的状态，共 7 个值；
  - `outcome`：正常结果或者异常；
  - `runner`：正在执行任务的线程，用 CAS 从 null 改成当前线程，**保证任务只被执行一次**；
  - `waiters`：调用 `get()` 而阻塞的线程，组成一个无锁的栈。
- `run()`：执行任务 → 把结果或异常写进 `outcome` → 修改状态 → 唤醒 `waiters` 里的所有线程。
- `get()`：任务没结束就把自己挂到 `waiters` 上并 `park`；被唤醒后按状态返回结果、抛 `ExecutionException` 或 `CancellationException`。
- `cancel(true)` 只是给执行线程发**中断**，任务不响应中断就会继续跑完，只不过结果被丢弃。

**深入剖析**

状态流转（已核对 JDK 25 `FutureTask` 源码注释）：

```mermaid
stateDiagram-v2
    [*] --> NEW
    NEW --> COMPLETING : 任务执行结束，开始写结果
    COMPLETING --> NORMAL : 结果已写入
    COMPLETING --> EXCEPTIONAL : 异常已写入
    NEW --> CANCELLED : cancel(false)
    NEW --> INTERRUPTING : cancel(true)
    INTERRUPTING --> INTERRUPTED : 已对执行线程发出中断
    NORMAL --> [*]
    EXCEPTIONAL --> [*]
    CANCELLED --> [*]
    INTERRUPTED --> [*]
```

两点说明：

- NEW 既表示"还没开始"，也表示"正在执行"，FutureTask 内部不区分这两者。
- JDK 19 新增的 `Future.state()` 把这 7 个内部状态归并成 4 个对外状态：RUNNING、SUCCESS、FAILED、CANCELLED，同时新增了不阻塞的 `resultNow()` 和 `exceptionNow()`。

下面的代码在本机 JDK 25 上运行过：

```java
// 1. 同一个 FutureTask 被多个线程 run，只会真正执行一次
AtomicInteger executed = new AtomicInteger();
FutureTask<String> task = new FutureTask<>(() -> {
    executed.incrementAndGet();
    Thread.sleep(50);
    return "result";
});
System.out.println("执行前 state=" + task.state());
Thread[] ts = new Thread[4];
for (int i = 0; i < ts.length; i++) { ts[i] = new Thread(task); ts[i].start(); }
for (Thread t : ts) { t.join(); }
System.out.println("4 个线程 run 同一个任务，实际执行次数=" + executed.get()
        + "，get=" + task.get() + "，state=" + task.state());

// 2. 任务抛异常：异常被存进 outcome，get 时才以 ExecutionException 抛出
FutureTask<String> failed = new FutureTask<>(() -> { throw new IllegalStateException("boom"); });
failed.run();
System.out.println("异常任务 run 之后没有任何输出，state=" + failed.state());
try {
    failed.get();
} catch (ExecutionException e) {
    System.out.println("get 抛出 " + e.getClass().getSimpleName() + "，cause=" + e.getCause());
}

// 3. cancel(true) 会中断正在执行的线程；取消之后 get 抛 CancellationException
CountDownLatch started = new CountDownLatch(1);
FutureTask<String> slow = new FutureTask<>(() -> {
    started.countDown();
    try {
        Thread.sleep(10_000);
    } catch (InterruptedException e) {
        System.out.println("任务线程收到中断");
        throw e;
    }
    return "never";
});
Thread runner = new Thread(slow);
runner.start();
started.await();
System.out.println("cancel(true) 返回 " + slow.cancel(true) + "，state=" + slow.state());
runner.join();
try {
    slow.get();
} catch (CancellationException e) {
    System.out.println("取消后 get 抛出 " + e.getClass().getSimpleName());
}
System.out.println("已完成的任务再 cancel 返回 " + task.cancel(true));
```

```text
执行前 state=RUNNING
4 个线程 run 同一个任务，实际执行次数=1，get=result，state=SUCCESS
异常任务 run 之后没有任何输出，state=FAILED
get 抛出 ExecutionException，cause=java.lang.IllegalStateException: boom
任务线程收到中断
cancel(true) 返回 true，state=CANCELLED
取消后 get 抛出 CancellationException
已完成的任务再 cancel 返回 false
```

第三行就是"`submit()` 提交的任务异常消失"的原因：`run()` 把异常接住存了起来，线程池看到的是一次正常结束的执行，不调用 `get()` 就没有任何地方会打印它。处理办法见 03-14。

**追问链**

1. **为什么需要 COMPLETING 这个中间状态？**
   "写入 outcome"和"把状态改成终态"是两步。先用 CAS 把状态从 NEW 改成 COMPLETING，等于抢到了写结果的权利，同时挡住并发的 `cancel`；写完 outcome 再改成 NORMAL 或 EXCEPTIONAL。`get()` 看到 COMPLETING 时知道结果马上就好，只做短暂让步，不会挂起。
2. **`cancel(true)` 之后，任务一定停了吗？**
   不一定。它只做三件事：改状态、对执行线程调用 `interrupt()`、唤醒等待结果的线程。任务代码如果既不调用可中断的阻塞方法，也不检查中断标志，就会一直跑到结束，白白占着线程。写长任务时要在循环里检查 `Thread.currentThread().isInterrupted()`。
3. **定时线程池的周期任务抛了异常，为什么后面就不执行了？**
   周期任务用的是 `runAndReset()`：正常结束后不写结果，把状态留在 NEW，以便下次再跑。任务抛异常时状态变成 EXCEPTIONAL，`runAndReset()` 返回 false，调度器就不再把它放回队列。所以周期任务的方法体必须自己 try-catch，见[《34 定时任务》](../07-工程实践与稳定性/34-定时任务.md)34-03。
4. **Future 有什么局限？**
   只能阻塞地取结果，不能注册回调，也不能把多个异步结果组合起来。这些能力由 `CompletableFuture` 提供，见 03-20。

**生产实践 / 踩坑**

- **`get()` 不带超时**：下游卡住时调用线程永久阻塞，线程池被慢慢占满。一律用 `get(timeout, unit)`，超时后调用 `cancel(true)` 释放执行线程。
- **用 FutureTask 防止重复计算**：缓存里存 `ConcurrentHashMap<K, Future<V>>`，用 `putIfAbsent` 放入 FutureTask，只有放入成功的线程调用 `run()`，其他线程 `get()` 等同一个结果。这样同一个 Key 的昂贵计算只会发生一次，是防缓存击穿的经典写法。计算失败时要把这个 Future 从 Map 里移除，否则失败结果会被永久缓存。手写版本见[《42 编程题》](../10-编码与思维/42-编程题.md)42-06。

---

## 七、虚拟线程与结构化并发

### 03-22 虚拟线程的原理是什么？和平台线程有什么区别？

> ★★★ ｜ 资深 / 架构师 ｜ 高频（JDK 21 之后）

**考察意图**：是否理解虚拟线程的调度模型和挂载 / 卸载机制，是否清楚它提升的是吞吐而不是速度。

**30 秒版回答**

- HotSpot 的平台线程与操作系统线程一一对应，创建和切换都有成本。处理大量短任务时通常用线程池复用，少量长期任务也可以直接启动平台线程。
- 虚拟线程（JDK 21 正式发布，JEP 444）是由 JVM 管理的用户态线程，以 **M:N** 的方式调度到少量**载体线程**（carrier，也是平台线程）上。
- 在支持卸载的阻塞点（如等待 socket 数据、`sleep` 或空队列上的 `take`），虚拟线程通常可以从载体线程上**卸载（unmount）**，让载体执行其他任务。等待结束后，调度器再将它**挂载（mount）**到可用载体上。文件 I/O 或发生固定时可能仍占用载体，见 03-23。
- 底层机制是 Continuation（续体）：yield 时把栈帧保存到堆中的 StackChunk 对象里，恢复时再拷贝回来。
- 默认调度器是一个**独立的** FIFO 模式 ForkJoinPool：并行度 = CPU 核数，载体线程上限 = max(并行度, 256)（已核对 JDK 25 源码，可通过 `jdk.virtualThreadScheduler.parallelism` 和 `jdk.virtualThreadScheduler.maxPoolSize` 调整）。
- 它的主要价值是让大量等待 I/O 的请求能同时推进。减少排队可以降低端到端延迟，但不会让同一段计算执行得更快，也不能突破 CPU 或下游容量限制。

**深入剖析**

一次 socket 读的挂载 / 卸载过程：

```mermaid
sequenceDiagram
    participant VT as 虚拟线程 VT-1
    participant C as 载体线程 Carrier-1
    participant S as 调度器 ForkJoinPool
    participant P as IO Poller（epoll / kqueue）
    S->>C: 调度 VT-1
    C->>VT: mount：在载体上恢复 VT-1 的栈帧
    VT->>VT: 执行业务代码
    VT->>P: socket.read() 数据未就绪，注册 fd
    VT->>C: yield：栈帧保存到堆（StackChunk），unmount
    C->>S: Carrier-1 空闲，继续执行其他虚拟线程
    P-->>S: 数据就绪，把 VT-1 重新提交给调度器
    S->>C: 任意空闲载体（可能是 Carrier-2）mount VT-1
    VT->>VT: 从 read() 返回处继续执行
```

| 维度 | 平台线程 | 虚拟线程 |
| --- | --- | --- |
| 与 OS 线程的关系 | 1:1 | M:N，由 JVM 调度 |
| 栈 | 按 `-Xss` 预留固定大小 | 栈帧存放在堆上，按需增长 |
| 创建成本 | 需要系统调用 | 普通的对象分配 |
| 数量级 | 千级 | 可达百万级 |
| 是否池化 | 大量短任务通常复用 | 不应池化 |
| 守护线程 | 可选 | 永远是守护线程 |
| 优先级 | 可设置 | 固定为 NORM_PRIORITY，设置无效 |
| 适用场景 | CPU 密集、长期运行 | 大量并发的阻塞 IO |

创建方式：

```java
// 1. 直接启动一个虚拟线程
Thread vt = Thread.ofVirtual().name("order-", 0).start(task);

// 2. 每个任务一个虚拟线程的 Executor（JDK 21+），try-with-resources 结束时等待所有任务完成
try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
    List<Future<String>> futures = urls.stream()
            .map(url -> executor.submit(() -> httpGet(url)))
            .toList();
    for (Future<String> f : futures) {
        handle(f.get());
    }
}

// 3. Spring Boot 3.2+：配置 spring.threads.virtual.enabled=true
```

**追问链**

1. **为什么说虚拟线程不能让单个请求变快？**
   假设 800 个任务各等待 50 毫秒，只有 80 个平台线程时至少要分 10 批。若 800 个虚拟线程能同时等待，整批就可能更快完成，但每次等待仍是 50 毫秒。如果下游只允许 80 个并发，排队只会移到下游入口。对比时要固定下游限额，等所有任务结束再计总耗时，并分开看排队时间和执行时间。
2. **文件 IO 为什么会占住载体线程？**
   多数操作系统的文件 IO 没有可用的异步就绪通知，虚拟线程做文件读写时会占住（capture）载体线程。JDK 的做法是临时增加调度器的并行度来补偿，这也是 `maxPoolSize` 默认是 256 的原因。
3. **怎么排查虚拟线程的问题？**
   用 `jcmd <pid> Thread.dump_to_file -format=json <文件>` 导出包含虚拟线程的线程转储；用 JFR 的 `jdk.VirtualThreadStart`、`jdk.VirtualThreadEnd`、`jdk.VirtualThreadPinned`、`jdk.VirtualThreadSubmitFailed` 等事件分析。

**追问　Java 有协程吗？虚拟线程能替代所有协程用法吗？**

先问需求是让大量阻塞式任务共享少数系统线程，还是让调用方显式暂停、恢复一个计算步骤。前者适合虚拟线程，原有同步调用栈可以保留，由运行时在支持的阻塞点调度。后者如实现逐项产出结果的生成器，Java 的公开 Thread API 没有让业务代码随意保存和重入调用栈的接口，可以直接用迭代器或显式状态机。`Thread.yield()` 也不能指定把控制权交给某个调用者。

---

### 03-23 把服务迁移到虚拟线程，需要注意什么？

> ★★★ ｜ 架构师 ｜ 高频（JDK 21 之后）

**考察意图**：是否有系统性的迁移判断，是否意识到瓶颈转移和 pinning 问题。

**30 秒版回答**

1. **不要池化虚拟线程**：它很廉价，一个任务一个线程。过去"用线程池大小限流"的思路，要改成用 **Semaphore** 或下游资源池来限制并发。
2. **瓶颈会转移**：线程不再是瓶颈后，数据库连接池、下游 QPS、Redis 连接会先被打满。HikariCP 的连接数仍然是数据库并发的上限。必须设置超时和限流，否则会把更多请求同时压到下游。
3. **Pinning（钉住载体线程）**：
   - JDK 21~23：虚拟线程在 synchronized 块内或 `Object.wait()` 中阻塞时，会钉住载体线程。大量发生时载体线程耗尽，吞吐骤降，甚至看起来像假死。
   - **JDK 24 起（JEP 491），synchronized 不再导致 pinning**。仍会 pin 的情况：在 native 方法或 FFM 外部函数调用中阻塞、在类加载或类初始化期间阻塞等。JDK 26 又改善了一步：等待**别的线程**完成类初始化时，虚拟线程多数情况下也能卸载（JDK-8369238，官方发行说明）。
   - 诊断：使用 JFR 事件 `jdk.VirtualThreadPinned`。JDK 24 已移除 `-Djdk.tracePinnedThreads`（JDK 25 源码中已无此参数，已核对）。
4. **ThreadLocal 的成本**：每个虚拟线程一份，百万并发乘以大对象会占用大量内存；用 ThreadLocal 做对象池或缓存的老套路失效。
5. **CPU 密集型任务没有收益**，而且调度器目前不做时间片抢占，长时间不阻塞的虚拟线程会一直占着载体线程。

**深入剖析**

是否迁移、如何迁移的判断流程：

```mermaid
flowchart TD
    A{"服务以阻塞 IO 为主吗?<br/>RPC、数据库、HTTP 调用多"} -->|"否，CPU 密集"| N1["不迁移<br/>继续使用平台线程池"]
    A -->|"是"| B{"当前瓶颈是线程数吗?<br/>线程池满、排队，但 CPU 和下游有余量"}
    B -->|"否，瓶颈在数据库或下游"| N2["先治理下游<br/>虚拟线程不会提升吞吐"]
    B -->|"是"| C{"JDK 版本 ≥ 24?"}
    C -->|"否，21 ~ 23"| D["排查 synchronized 内的阻塞 IO<br/>热点改用 ReentrantLock"]
    C -->|"是"| E["开启虚拟线程"]
    D --> E
    E --> F["用 Semaphore / 连接池<br/>给每个下游设置并发上限和超时"]
    F --> G["用 JFR 监控 VirtualThreadPinned<br/>压测对比吞吐和 P99"]
```

Spring Boot 中开启：

```yaml
spring:
  threads:
    virtual:
      enabled: true     # Spring Boot 3.2+：Tomcat 请求线程、@Async、@Scheduled 等改用虚拟线程
  main:
    keep-alive: true    # 虚拟线程都是守护线程，只跑定时任务的应用需要它防止 JVM 直接退出
```

用 JFR 找出 pinning：

```bash
java -XX:StartFlightRecording=filename=vt.jfr,settings=profile -jar app.jar
jfr print --events jdk.VirtualThreadPinned vt.jfr
```

**追问链**

1. **为什么 JDK 21 中 synchronized 会导致 pinning？**
   当时 JVM 记录 monitor 的持有者时，用的是载体线程（操作系统线程）的身份。如果虚拟线程持有 monitor 时被卸载，载体线程转去执行别的虚拟线程，monitor 的归属就乱了，所以只能不卸载。JEP 491 让 monitor 改为记录虚拟线程自己的身份，问题随之解决。
2. **有了虚拟线程，还需要 WebFlux 这类响应式框架吗？**
   以下是观点，不是定论：新项目用"同步阻塞写法 + 虚拟线程"更容易编写、调试和维护，可以作为默认选择；需要背压的流式处理、已经有成熟的响应式技术栈、或者对资源占用要求极致的网关类场景，响应式框架仍有价值。

**架构师加分点**

迁移虚拟线程本质上是把"并发控制"从线程池挪到资源边界上。架构评审时要逐个列出下游（数据库、缓存、RPC、第三方 HTTP），为每个下游定义并发上限、超时和降级策略。否则虚拟线程只会让故障来得更快。

**追问　换虚拟线程后吞吐反而下降，先测哪里？**

固定请求组合和到达速率，对照迁移前后的 CPU、分配速率、数据库连接等待和下游并发数。原来平台线程池可能顺便限制了并发，迁移后大量请求同时挤入连接池，排队、超时重试和上下文占用一起增加。按下游容量设置并发上限并缩短排队预算，再做同负载复测。JDK 21 还要查持有监视器时的阻塞，JDK 24 起 JEP 491 改变了这种固定载体的行为，仍要核对本地调用等路径。

---

### 03-24 结构化并发和 ScopedValue 解决了什么问题？

> ★★★ ｜ 架构师 ｜ 中频，前沿方向

**考察意图**：是否跟进 JDK 新特性，能否说清楚它们解决了 CompletableFuture 和 ThreadLocal 的哪些根本问题。

**30 秒版回答**

- **结构化并发**（`StructuredTaskScope`，到 JDK 27 都是预览特性，需要 `--enable-preview`；JEP 543 计划在 JDK 28 转正）：把"拆成多个并发子任务的一个任务"当作一个有边界的代码块。
  - 子任务的生命周期不会超出这个作用域；
  - 任何一个子任务失败，可以自动取消其他子任务；
  - 父线程被中断时，取消会传播到所有子任务；
  - 线程转储中能看到父子关系。
  它解决了 CompletableFuture 的几个老问题：失败不会取消兄弟任务、超时不会取消底层任务、线程泄漏、调用链难以观测。
- **ScopedValue**（JDK 25 正式发布，JEP 506）提供有明确作用域的上下文绑定。
  - 在 `ScopedValue.where(KEY, value).run(...)` 范围内可读，退出时恢复此前的绑定状态。
  - 当前绑定不可变，不需要 `remove()`。绑定对象本身若可变，仍要考虑并发安全。
  - 在绑定范围内打开 `StructuredTaskScope`，用相同绑定 `fork` 的子任务会继承这组绑定。
    本机 JDK 25 打开结构化并发预览，子任务取到的列表与父线程绑定的是同一个对象。

**深入剖析**

```mermaid
flowchart TD
    REQ["请求线程<br/>ScopedValue.where(USER, user).call(...)"] --> SCOPE["StructuredTaskScope.open()<br/>整体超时 200ms"]
    SCOPE --> S1["子任务：查用户画像<br/>虚拟线程，自动继承 USER"]
    SCOPE --> S2["子任务：查订单<br/>虚拟线程，自动继承 USER"]
    S2 -->|"抛出异常"| FAIL["作用域被取消<br/>中断查用户画像的子任务"]
    S1 -.->|"被中断"| FAIL
    FAIL --> JOIN["join() 抛出 FailedException<br/>close() 保证所有子线程都已结束"]
```

代码示例（基于 JDK 25 的预览 API，方法签名已用 `javap` 核对，编译和运行都需要 `--enable-preview`）：

```java
import java.time.Duration;
import java.util.List;
import java.util.concurrent.StructuredTaskScope;
import java.util.concurrent.StructuredTaskScope.Joiner;
import java.util.concurrent.StructuredTaskScope.Subtask;

public class HomePageService {
    private static final ScopedValue<LoginUser> CURRENT_USER = ScopedValue.newInstance();
    private static final Duration HOME_PAGE_TIMEOUT = Duration.ofMillis(200);

    public HomePage loadHome(LoginUser user) throws InterruptedException {
        return ScopedValue.where(CURRENT_USER, user).call(() -> {
            try (var scope = StructuredTaskScope.open(
                    Joiner.<Object>awaitAllSuccessfulOrThrow(),
                    cf -> cf.withTimeout(HOME_PAGE_TIMEOUT))) {
                Subtask<Profile> profile = scope.fork(this::queryProfile);
                Subtask<List<Order>> orders = scope.fork(this::queryOrders);
                // 任一子任务失败：取消其余子任务并抛出 FailedException；超时抛出 TimeoutException
                scope.join();
                return new HomePage(profile.get(), orders.get());
            }
        });
    }

    private Profile queryProfile() {
        LoginUser user = CURRENT_USER.get();   // 子任务中直接读取，不需要显式传参
        return profileClient.query(user.id());
    }

    private List<Order> queryOrders() {
        return orderClient.listRecent(CURRENT_USER.get().id());
    }
}
```

**实测（JDK 25，`--enable-preview`）**：把上面的代码配上模拟下游跑三种情况。

| 情况 | 结果 | 耗时 | 另一个子任务 |
| --- | --- | --- | --- |
| 两个子任务都成功 | 正常返回 HomePage | 未计时 | 无 |
| 查订单 20 ms 后抛异常，画像要 1 秒 | `StructuredTaskScope$FailedException`，cause 为原始异常 | 约 27 ms | 被中断，没有空跑 1 秒 |
| 两个子任务都要 1 秒 | `StructuredTaskScope$TimeoutException` | 约 207 ms | 都被中断 |

和 03-20 的 CompletableFuture 版本对比：

| 问题 | CompletableFuture | StructuredTaskScope |
| --- | --- | --- |
| 一个子任务失败 | 其他子任务继续执行到底 | 自动取消其他子任务 |
| 整体超时 | `orTimeout` 只结束 future，不中断任务 | 超时后取消所有子任务 |
| 子任务的生命周期 | 可能比调用方活得更久（线程泄漏） | 不会超出 try 块 |
| 上下文传递 | 需要 TTL 等额外方案 | ScopedValue 自动继承 |
| 可观测性 | 线程转储里看不出调用关系 | JSON 格式的线程转储中能看到作用域树 |

**追问链**

1. **ScopedValue 为什么设计成不可变？**
   ThreadLocal 允许调用链深处通过 `set` 改掉当前线程的值，直到再次设置或清除。固定本层绑定可以避免内层无意中替换外层上下文，也方便结构化子任务共享绑定。
2. **确实需要"修改"上下文怎么办？**
   在内层用 `ScopedValue.where(KEY, newValue)` 重新绑定（rebinding）。新值只在内层作用域生效，离开后自动恢复为外层的值。
3. **现在能在生产环境使用吗？**
   ScopedValue 在 JDK 25 已经正式发布，可以使用。StructuredTaskScope 在 LTS 版本 JDK 25 上仍是预览特性，需要 `--enable-preview`，class 文件也会绑定到这个 JDK 版本，建议只在内部工具或非核心链路试点。计划 2027 年 3 月发布的 JDK 28 会转正（JEP 543），之后的 LTS 就能放心用。
4. **按 JDK 25 写的代码，将来要改哪些地方？**
   JDK 26 只有小改动，JDK 27 改得多一些（JEP 525、533，JDK 28 按 27 的样子定稿）：
   - `join()` 在 JDK 25 抛的是非受检的 `FailedException`（已核对 `javap`），27 起默认抛**受检**的 `ExecutionException`，也可以传一个函数换成自己的异常类型；
   - `allSuccessfulOrThrow()` 从返回子任务的 Stream 改为直接返回结果的 List；
   - `anySuccessfulResultOrThrow()` 改名为 `anySuccessfulOrThrow()`；
   - `awaitAll()` 被移除。

   所以试点时最好把作用域封装在一两个工具方法里，升级时只改一处。

**架构师加分点**

结构化并发的核心思想与"结构化编程取代 goto"一样：**让并发的生命周期与代码的语法结构保持一致**。即便暂时不能用 JDK 25，也可以在现有代码中贯彻这个原则：子任务必须在父任务返回前结束或被取消、超时必须向下传播、上下文必须显式传递。这比引入某个具体的 API 更重要。

**追问　老示例里的 ScopedValue.runWhere 在 JDK 25 为什么编译不过？**

本机用 `javap java.lang.ScopedValue` 核对了 [JDK 25 正式 API](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/ScopedValue.html)，没有 `runWhere`。无返回值用 `ScopedValue.where(KEY, value).run(task)`，需要结果用 `.call(...)`。单独使用 ScopedValue 无需打开预览。

实测外层绑定 A、内层重新绑定 B，内层抛异常并在外层捕获，依次读到 `A → B → A`，退出最外层后已无绑定。不可变的是本层绑定。如果绑定的是可变列表，拿到它的代码仍能改元素。普通线程池提交也不会自动继承调用者的绑定，跨边界传递要显式安排。
