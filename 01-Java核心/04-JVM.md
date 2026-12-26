# 04 · JVM

> 适用岗位：Java 资深开发 / 架构师
> 版本基线：JDK 21 / JDK 25（LTS），HotSpot 虚拟机。JDK 8 及更早的差异单独标注；JDK 26、27 的变化来自官方发行说明和 JEP，本机没有这两个版本，未实测
> 事实核对：默认参数来自本机 OpenJDK 25 的 `-XX:+PrintFlagsFinal`（macOS AArch64，部分参数与平台有关，文中会注明）；标「实测」的行为已在 JDK 25 上运行验证
> 相关分类：[《03 Java 并发》](03-Java并发.md)（对象头与锁）、[《33 线上问题排查》](../07-工程实践与稳定性/33-线上问题排查.md)、[《41 容器与云计算》](../09-云原生/41-容器与云计算.md)（容器资源限制）
> 进阶篇：[《04 JVM 垃圾回收进阶》](04-JVM垃圾回收进阶.md)（04-20～04-33，停顿拆解、跨代引用、CMS、Mixed GC、容量估算与监控）

## 题目索引

| 编号 | 题目 | 难度 | 层级 |
| --- | --- | --- | --- |
| [04-01](#04-01-jvm-运行时数据区有哪些jdk-8-前后有什么变化) | JVM 运行时数据区有哪些？JDK 8 前后有什么变化？ | ★ | 资深 |
| [04-34](#04-34-class-文件常量池运行时常量池和字符串池分别存什么) | class 文件常量池、运行时常量池和字符串池分别存什么？ | ★★ | 资深 |
| [04-02](#04-02-对象是怎么创建的在内存中长什么样) | 对象是怎么创建的？在内存中长什么样？ | ★★ | 资深 |
| [04-03](#04-03-容器里-java-进程的内存为什么远大于--xmx) | 容器里 Java 进程的内存为什么远大于 -Xmx？ | ★★★ | 资深 / 架构师 |
| [04-04](#04-04-类加载的过程与初始化时机) | 类加载的过程与初始化时机 | ★★ | 资深 |
| [04-35](#04-35-classnotfoundexception-和-noclassdeffounderror-怎么分为什么包里有类也会报错) | ClassNotFoundException 和 NoClassDefFoundError 怎么分？为什么包里有类也会报错？ | ★★ | 资深 |
| [04-05](#04-05-双亲委派模型是什么哪些场景需要打破它) | 双亲委派模型是什么？哪些场景需要打破它？ | ★★★ | 资深 / 架构师 |
| [04-06](#04-06-如何判断对象可以回收gc-roots-和四种引用) | 如何判断对象可以回收？GC Roots 和四种引用 | ★★ | 资深 |
| [04-07](#04-07-gc-算法与分代收集对象什么时候进入老年代) | GC 算法与分代收集；对象什么时候进入老年代？ | ★★ | 资深 |
| [04-08](#04-08-三色标记与并发标记中的漏标问题) | 三色标记与并发标记中的漏标问题 | ★★★ | 资深 / 架构师 |
| [04-09](#04-09-垃圾收集器的演进与选型jdk-25-视角) | 垃圾收集器的演进与选型（JDK 25 视角） | ★★★ | 架构师 |
| [04-10](#04-10-g1-的工作原理) | G1 的工作原理 | ★★★ | 资深 / 架构师 |
| [04-11](#04-11-zgc-的工作原理) | ZGC 的工作原理 | ★★★ | 架构师 |
| [04-12](#04-12-jvm-参数调优的思路容器中如何配置-jvm) | JVM 参数调优的思路；容器中如何配置 JVM？ | ★★★ | 架构师 |
| [04-13](#04-13-oom-有哪些类型如何排查) | OOM 有哪些类型？如何排查？ | ★★★ | 资深 |
| [04-37](#04-37-main-抛异常运行时-oom收到终止信号时jvm-会怎么退出) | main 抛异常、运行时 OOM、收到终止信号时，JVM 会怎么退出？ | ★★ | 资深 / 架构师 |
| [04-14](#04-14-full-gc-频繁或-gc-停顿过长如何排查) | Full GC 频繁或 GC 停顿过长，如何排查？ | ★★★ | 资深 |
| [04-15](#04-15-内存泄漏有哪些常见场景) | 内存泄漏有哪些常见场景？ | ★★ | 资深 |
| [04-16](#04-16-常用的-jvm-诊断工具有哪些) | 常用的 JVM 诊断工具有哪些？ | ★★ | 资深 |
| [04-17](#04-17-jit-编译做了哪些优化) | JIT 编译做了哪些优化？ | ★★★ | 资深 |
| [04-36](#04-36-同一份-jar-为什么在另一台机器跑不起来java-到底编译了几次) | 同一份 jar 为什么在另一台机器跑不起来？Java 到底编译了几次？ | ★★ | 资深 |
| [04-18](#04-18-什么是安全点为什么-gc-很短但应用停顿很长) | 什么是安全点？为什么 GC 很短但应用停顿很长？ | ★★★ | 架构师 |
| [04-19](#04-19-如何优化-java-应用的启动速度) | 如何优化 Java 应用的启动速度？ | ★★★ | 架构师 |

## 知识地图

```mermaid
flowchart LR
    ROOT["JVM"] --> MEM["内存结构<br/>运行时数据区 · 对象布局 · 堆外内存"]
    ROOT --> CL["类加载<br/>加载过程 · 双亲委派 · 打破委派"]
    ROOT --> GC["垃圾回收<br/>可达性 · 算法 · 三色标记"]
    ROOT --> COLL["收集器<br/>G1 · ZGC · 选型"]
    ROOT --> TUNE["调优与排查<br/>参数 · OOM · Full GC · 泄漏 · 工具"]
    ROOT --> EXEC["执行引擎<br/>JIT · 安全点"]
    ROOT --> START["启动优化<br/>CDS · AOT 缓存 · Native Image"]
    GC --> COLL
    COLL --> TUNE
```

---

## 一、内存结构

### 04-01 JVM 运行时数据区有哪些？JDK 8 前后有什么变化？

> ★ ｜ 资深 ｜ 高频

**考察意图**：基础是否扎实，是否清楚永久代到元空间的变化及其原因。

**30 秒版回答**

- **线程私有**：
  - 程序计数器：当前线程执行到的字节码位置，唯一不会 OOM 的区域；
  - 虚拟机栈：每个方法调用对应一个栈帧（局部变量表、操作数栈、动态链接、返回地址），太深抛 StackOverflowError；
  - 本地方法栈：给 native 方法用，HotSpot 把它和虚拟机栈合二为一。
- **线程共享**：
  - 堆：几乎所有对象实例都在这里，是 GC 的主要区域；
  - 方法区：类的元数据、运行时常量池、JIT 编译后的代码等。它是规范中的概念，具体实现在 JDK 7 及之前是**永久代**，JDK 8 起是**元空间**（Metaspace，使用本地内存）。
- 两个位置变化：
  - **字符串常量池**和**类的静态变量**在 JDK 7 就从永久代移到了堆中（静态变量存放在对应的 Class 对象里）；
  - JDK 8 用元空间取代永久代（JEP 122），不再受 `-XX:MaxPermSize` 限制，默认上限只受本机内存约束（实测 `MaxMetaspaceSize` 默认无上限）。

**深入剖析**

```mermaid
flowchart TB
    subgraph PRIVATE["线程私有（每个线程一份）"]
        direction LR
        PC["程序计数器"]
        VMS["虚拟机栈<br/>栈帧：局部变量表、操作数栈等"]
        NMS["本地方法栈<br/>HotSpot 中与虚拟机栈合并"]
    end
    subgraph SHARED["线程共享"]
        direction LR
        HEAP["堆<br/>对象实例 · 字符串常量池 · 静态变量（JDK 7+）"]
        META["方法区（JDK 8+ 由元空间实现，位于本地内存）<br/>类元数据 · 运行时常量池"]
        CC["Code Cache<br/>JIT 编译后的机器码"]
    end
```

**追问链**

1. **为什么要用元空间替代永久代？**
   永久代大小在启动时固定，类很多（大量动态代理、Groovy 脚本、JSP）时容易 `OutOfMemoryError: PermGen space`，而且很难估算合适的大小；永久代的回收与 Full GC 绑定，效率低。另一个直接原因是 HotSpot 与 JRockit 合并，JRockit 本身就没有永久代。
2. **元空间不设上限有什么风险？**
   类加载器泄漏（热部署、动态生成类不断增加）会让元空间无限增长，最终耗尽机器或容器内存。生产环境建议设置 `-XX:MaxMetaspaceSize`，让问题以 `OutOfMemoryError: Metaspace` 的形式尽早暴露。
3. **JVM 内存结构和 Java 内存模型（JMM）是一回事吗？**
   不是。前者讲 JVM 把内存划分成哪些区域；后者讲多线程之间的可见性和有序性规则，见[《03 Java 并发》](03-Java并发.md)03-01。

---

### 04-34 class 文件常量池、运行时常量池和字符串池分别存什么？

> ★★ ｜ 资深

**考察意图**　能否顺着一条 ldc 指令讲出符号、解析过程和对象身份。

**30 秒版回答**

class 文件的常量池是一张带类型的表，既有字面量信息，也有类、字段和方法的符号引用。JVM 为每个类或接口构建运行时常量池。字符串驻留让内容相同的字面量共享规范引用。两个类可以各有常量池条目，最后拿到同一个 String。

**深入剖析**

```java
class Literal {
    static String label() { return "invoice"; }
    public static void main(String[] args) {
        String copy = new String(label());
        System.out.println(copy == label());
        System.out.println(copy.intern() == label());
    }
}
```

本机 OpenJDK 25 编译运行输出

```text
false
true
```

执行 `javap -v Literal`，沿 `label` 方法的 `ldc` 追到 `CONSTANT_String`，再追到 `CONSTANT_Utf8` 中的文本。下面是概念关系，虚线表示申请规范引用，实际实现还可以缓存解析结果。

```mermaid
flowchart TD
    A["class 文件<br/>String 条目指向 Utf8 文本"] --> B["类的运行时常量池"]
    B --> C["解析字符串常量"]
    C -.-> D["驻留表查找或登记"]
    D --> E["堆中的规范 String"]
    F["另一个类的相同字面量"] --> E
    G["new String 产生独立对象"] -->|intern 返回| E
```

规范依据见 [JVMS §5.1](https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-5.html#jvms-5.1)。HotSpot 的 StringTable 是用于查找的 VM 数据结构，图中落在 Java 堆里的是 String 对象，不能把整张表、所有类的运行时常量池和这些对象当成同一片内存。

**追问链**

1. **什么时候一定已经入池？** 执行到取得字面量引用的那一步时，必须拿到相应的规范对象。具体 VM 可以提前解析，不能断言一定发生在首次执行某行源代码时。
2. **编译期常量和运行时拼接有何区别？** 两个字面量直接相加可以被折叠为一个常量。含普通变量的拼接不能依赖引用相等，按内容比较用 equals，实测见 <a href="01-Java基础.md#01-02-string-为什么不可变常量池与字符串拼接在新版本中如何实现">01-02</a>。

---

### 04-02 对象是怎么创建的？在内存中长什么样？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否了解 TLAB、对象头、压缩指针，以及 JDK 25 紧凑对象头带来的变化。

**30 秒版回答**

- 创建过程：
  1. **类加载检查**：类没有加载过就先加载；
  2. **分配内存**：堆内存规整时用"指针碰撞"，不规整时用"空闲列表"。为避免多线程争抢，每个线程先在 Eden 中预分配一小块私有的 **TLAB**（Thread Local Allocation Buffer，默认开启），在自己的 TLAB 里分配不需要加锁；
  3. **内存清零**：保证字段不赋值也有默认值；
  4. **设置对象头**；
  5. **执行构造函数** `<init>`。
- 内存布局：**对象头 + 实例数据 + 对齐填充**（对象大小按 8 字节对齐）。
  - 对象头 = Mark Word（8 字节，存哈希码、GC 年龄、锁状态）+ 类型指针（开启压缩类指针时 4 字节）；数组对象还有 4 字节的长度。
- 实测（JDK 25，`Unsafe.objectFieldOffset`）：

| 配置 | 对象头大小（第一个字段的偏移量） | int[] 数据起始偏移量 |
| --- | --- | --- |
| 默认 | 12 字节 | 16 字节 |
| `-XX:+UseCompactObjectHeaders`（JEP 519，JDK 25 转正，默认关闭；JDK 27 起默认开启，JEP 534） | **8 字节** | 12 字节 |

  对于大量小对象的应用，每个对象省 4 字节，堆占用能明显下降。

**深入剖析**

```mermaid
flowchart LR
    subgraph OBJ["一个普通对象（默认配置）"]
        direction LR
        MW["Mark Word<br/>8 字节"] --- KP["类型指针<br/>4 字节（压缩）"] --- FIELD["实例字段<br/>按类型重排以减少空隙"] --- PAD["对齐填充<br/>补齐到 8 的倍数"]
    end
```

**压缩指针**：64 位 JVM 上，引用默认被压缩成 32 位（`UseCompressedOops`，默认开启）。因为对象按 8 字节对齐，地址的低 3 位总是 0，把 32 位值左移 3 位就能寻址 2³² × 8 = **32 GB**。堆超过约 32 GB 时压缩指针自动失效，所有引用变成 8 字节，于是出现一个反直觉的现象：**33 GB 的堆可能比 31 GB 的堆能放的对象还少**。

**追问链**

1. **关闭压缩指针后，对象头会变成 16 字节吗？**
   不一定。JDK 15 起压缩类指针（`UseCompressedClassPointers`）与压缩普通指针解耦，实测关闭 `UseCompressedOops` 后对象头仍是 12 字节。
2. **`new Object()` 占多少字节？**
   默认配置下对象头 12 字节，按 8 字节对齐后是 16 字节；开启紧凑对象头后是 8 字节。
3. **TLAB 用完了怎么办？**
   申请一块新的 TLAB；如果要分配的对象太大，TLAB 放不下，就直接在 Eden 的共享区域用 CAS 分配。

**追问　有 TLAB 就说明分配出来的对象是线程私有的吗？**

私有的是这段空间的分配指针，区域仍在共享堆里。线程把引用放进并发队列，消费者就可以取得同一个对象。是否能安全看到初始化结果要看发布方式。方法调用的局部状态按线程入栈出栈，对象则可能被多个线程持有并活得比创建它的方法更久，这也是两者采用不同生命周期管理方式的原因。

---

### 04-03 容器里 Java 进程的内存为什么远大于 -Xmx？

> ★★★ ｜ 资深 / 架构师 ｜ 高频（容器化之后）

**考察意图**：是否清楚 JVM 进程内存的完整构成，能否解释"堆没满，容器却被 OOMKilled"。

**30 秒版回答**

- 进程内存 = 堆 + **堆外的一大堆东西**：
  - 元空间和压缩类空间（压缩类空间默认上限 1 GB，已核对）；
  - 线程栈：线程数 × 栈大小（Linux x64 默认 1 MB；实测 macOS AArch64 为 2 MB）；
  - Code Cache：JIT 编译后的代码（实测 `ReservedCodeCacheSize` 默认 240 MB）；
  - 直接内存：NIO 的 DirectByteBuffer、Netty 的内存池。`MaxDirectMemorySize` 默认值为 0，表示上限**等于最大堆大小**；
  - GC 自身的数据结构（如 G1 的记忆集），在堆大、对象引用复杂时可能占到堆的百分之几到十几；
  - JVM 内部的符号表、JNI 本地库分配的内存、glibc 的内存分配器（malloc arena）预留等。
- 所以"把 -Xmx 设成容器内存上限"，堆用满之后几乎必然被 OOMKilled。经验值：堆占容器内存的 **50% ~ 75%**，再用 NMT 实测确认。
- 排查工具：`-XX:NativeMemoryTracking=summary` 启动后，用 `jcmd <pid> VM.native_memory summary` 查看 JVM 自己管理的各区域占用；NMT 统计不到的部分（JNI 库、malloc 碎片），要用 `pmap` 或系统级工具分析。

**深入剖析**

```mermaid
flowchart LR
    subgraph IN["堆内：受 -Xmx 限制"]
        H["堆<br/>-Xmx 或 MaxRAMPercentage"]
    end
    subgraph OUT["堆外：不受 -Xmx 限制"]
        direction TB
        M["元空间 + 压缩类空间<br/>Code Cache"]
        T["线程栈<br/>线程数 × Xss"]
        D["直接内存 NIO / Netty<br/>GC 数据结构<br/>JNI · malloc arena · 符号表"]
    end
```

内核按 cgroup 的实际内存用量执行限制，记账范围还包括同组其他进程的内存和计入该组的文件缓存。触及上限且回收不足时可能触发 OOM，Java 堆本身可能还远没有用满。

**容器中的默认堆大小**：JDK 10 起（并向下移植到 8u191）JVM 能识别容器的内存限制，在识别到限制、未指定 `-Xmx` 的常见配置下，最大堆通常按可用内存的 **25%** 估算，小内存等场景例外。本机 OpenJDK 25 用 `-XX:MaxRAM=2g` 模拟，默认 `MaxRAMPercentage = 25`，最大堆为 512 MiB。调高比例前，先按峰值给堆外内存和同组其他开销留足余量。

**小版本号要看 cgroup 版本**：8u191 只认识 cgroup v1。新的 Linux 发行版和 K8s 节点大多已经切换到 cgroup v2，要 **JDK 15+、11.0.16+ 或 8u372+** 才能识别（Red Hat 文档）。版本不够时，JVM 看不到容器限制，会按**宿主机**的内存和 CPU 计算默认值：堆上限和 GC 线程数都可能偏大。典型事故是"应用一行没改，节点升级操作系统后开始频繁 OOMKilled"。用 `java -XshowSettings:system -version` 可以直接看到 JVM 识别出的容器限制（JDK 11+，仅 Linux）。

**追问链**

1. **线程很多时要注意什么？**
   1000 个线程 × 1 MB 栈 = 1 GB 的虚拟内存预留（实际占用取决于栈用了多深）。线程数过多除了内存，还有上下文切换的开销，这也是虚拟线程的价值所在。
2. **Pod 被 OOMKilled，但 Java 日志里没有任何 OOM 异常，正常吗？**
   正常。内核强制终止进程时，JVM 来不及抛异常或生成堆转储。先对齐容器和节点的内存曲线，再核对堆、堆外及同组其他进程的用量。仅凭退出码 137 不能判定 OOM，见 04-13 和 04-37。

**追问　进程 RSS 一直涨，GC 后堆和元空间都很平，怎样验证是不是 NIO 直接内存？**

先把同一时间段的堆已提交量、线程数、映射文件与匿名页分开看。再通过 [BufferPoolMXBean](https://docs.oracle.com/en/java/javase/25/docs/api/java.management/java/lang/management/BufferPoolMXBean.html) 取 `direct` 池的数量、总容量和估算内存用量，单独观察 `mapped` 池。容量增长说明分配增加，RSS 还取决于页面是否驻留。两个池都平稳时，继续查框架自管的本地分配和 JNI。

本机 OpenJDK 25 在 `-Xmx64m -XX:MaxDirectMemorySize=16m` 下保留 4 个各 1 MiB 的 `allocateDirect` 缓冲区，数量增 4，总容量和内存用量各增 4,194,304 字节。线上应再降流量或停掉可疑路径，比较池中在用量、复用量和多轮峰值后的低位。池化内存可能留给下次使用，只看一次 RSS 不回落无法证明泄漏。

---

## 二、类加载

### 04-04 类加载的过程与初始化时机

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否清楚每个阶段做了什么，能否判断"哪些写法会触发类初始化"。

**30 秒版回答**

- 生命周期：**加载 → 链接（验证、准备、解析）→ 初始化 → 使用 → 卸载**。
  - 加载：根据全限定名读取字节流，在方法区生成类的元数据，在堆中生成对应的 Class 对象；
  - 验证：检查字节码格式和语义是否合法；
  - 准备：为**静态变量**分配内存并赋**默认值**（0、null），`static final` 的编译期常量此时直接赋最终值；
  - 解析：把常量池中的符号引用替换为直接引用（可以延迟到第一次使用时）；
  - 初始化：执行 `<clinit>`，也就是静态变量赋值语句和 static 代码块，按源码顺序执行。
- 主动使用才会触发初始化：`new`、读写非常量的静态字段、调用静态方法、`Class.forName(name)`、初始化子类时先初始化父类、启动时的主类。
- **不会**触发初始化的被动引用：通过子类引用父类的静态字段（只初始化父类）；创建该类的数组；引用编译期常量（常量在编译时已经内联到调用方）；`X.class`；`ClassLoader.loadClass(name)`。

**深入剖析**

几种容易混淆的写法，用一个带 static 代码块的类 X 逐一验证（JDK 25 实测）：

| 写法 | 是否执行 static 代码块 |
| --- | --- |
| `Class.forName("X")` | **是**，老式 JDBC 驱动就靠这一行完成注册 |
| `Class.forName("X", false, loader)` | 否，第二个参数就是"要不要初始化" |
| `loader.loadClass("X")` | 否 |
| `X.class`、`new X[1]` | 否 |
| `X.A`（`static final int A = 1`） | 否，编译期常量已经内联 |
| `X.B`（`static final Integer B = 1`） | **是**，包装类型不是编译期常量 |

`<clinit>` 由 JVM 保证**线程安全**：多个线程同时初始化一个类时，只有一个线程执行，其他线程阻塞等待。静态内部类单例（Holder 模式）正是利用了这一点：

```java
public final class IdGenerator {
    private IdGenerator() {
    }

    /** 外部类加载时不会初始化 Holder，第一次调用 getInstance 时才触发，且由 JVM 保证只初始化一次 */
    private static final class Holder {
        private static final IdGenerator INSTANCE = new IdGenerator();
    }

    public static IdGenerator getInstance() {
        return Holder.INSTANCE;
    }
}
```

**追问链**

1. **类初始化会导致死锁吗？**
   会。线程 1 初始化类 A，A 的静态代码块用到了类 B；同时线程 2 初始化类 B，B 的静态代码块用到了类 A。两个线程各自持有一个类的初始化锁、等待另一个，形成死锁。jstack 中能看到线程停在 `<clinit>`。静态初始化代码应尽量简单，不要互相引用。
2. **静态代码块里抛出异常会怎样？**
   第一次使用时抛 `ExceptionInInitializerError`，之后再使用这个类，会抛 `NoClassDefFoundError: Could not initialize class X`。线上看到后者，要去找第一次初始化失败时的日志。

**追问　执行 `new Part[2]` 时，谁创建数组类？会初始化 Part 吗？**

[JVM 规范 第 5.3.3 节](https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-5.html#jvms-5.3.3) 规定数组类由虚拟机创建，引用类型数组的定义加载器取组件类型的定义加载器。分配两个初值为 `null` 的槽位不会创建两个 Part 实例。本机 OpenJDK 25 将静态初始化块的执行标记放在外部类，建数组后标记仍为 false，数组与组件的定义加载器相同，随后首次 `new Part()` 才把标记改为 true。

---

### 04-35 ClassNotFoundException 和 NoClassDefFoundError 怎么分？为什么包里有类也会报错？

> ★★ ｜ 资深

**考察意图**　能否区分主动查找失败、链接时缺依赖和类初始化失败。

**30 秒版回答**

按名字调用 `Class.forName` 或 `loadClass` 找不到目标，常见的是受检异常 ClassNotFoundException。JVM 解析程序所需的类定义失败，可能抛出属于 LinkageError 的 NoClassDefFoundError。同一个类如果初始化已经失败，后续主动使用也可能报后者。先找最早的错误，再决定查依赖还是配置。

**深入剖析**

```java
class Initialization {
    static class Settings {
        static final int LIMIT = Integer.parseInt("missing");
    }

    public static void main(String[] args) {
        try {
            Class.forName("example.AbsentForInterview");
        } catch (ClassNotFoundException e) {
            System.out.println(e.getClass().getSimpleName());
        }
        for (int i = 0; i < 2; i++) {
            try {
                System.out.println(Settings.LIMIT);
            } catch (ExceptionInInitializerError | NoClassDefFoundError e) {
                System.out.println(e.getClass().getSimpleName());
            }
        }
    }
}
```

本机 OpenJDK 25 编译运行输出

```text
ClassNotFoundException
ExceptionInInitializerError
NoClassDefFoundError
```

示例中的 LIMIT 依赖方法调用，不能被编译器作为常量内联。第一次读取时，初始化器抛出的 NumberFormatException 被包装。这个 Class 被标为错误状态，第二次读取不会重跑初始化器。规则见 [JLS §12.4.2](https://docs.oracle.com/javase/specs/jls/se25/html/jls-12.html#jls-12.4.2)。

**追问链**

1. **不初始化可以检查类是否存在吗？** `Class.forName(name, false, loader)` 可以请求加载而不主动触发初始化。成功只说明该次查找成功，不保证所有方法体里的符号都能解析。
2. **依赖树里有这个包，还查什么？** 比对运行产物、实际定义加载器、传递依赖和最早的 cause。若提示 Could not initialize class，尤其要往前找配置解析、静态资源访问等第一次失败的证据。

---

### 04-05 双亲委派模型是什么？哪些场景需要打破它？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：能否讲清楚委派的目的，以及 SPI、Tomcat、模块化等打破或修改委派的原因。

**30 秒版回答**

- JDK 9 起的类加载器层次（已实测）：
  - **启动类加载器**（Bootstrap，在 Java 中表现为 null）：加载 `java.base` 等核心模块，例如 String；
  - **平台类加载器**（`ClassLoaders$PlatformClassLoader`，取代了 JDK 8 的扩展类加载器）：加载 `java.sql` 等平台模块；
  - **应用类加载器**（`ClassLoaders$AppClassLoader`）：加载类路径上的类。
- 双亲委派：加载类时先检查自己是否已加载过，没有就**先委派给父加载器**，父加载器找不到时才自己加载（`loadClass` → `findLoadedClass` → `parent.loadClass` → `findClass`）。
- 先委派给父加载器，能让多个子加载器复用父加载器已定义的公共类型。父加载器找不到的类仍可能由不同子加载器各自定义。`java.*` 包的定义还有额外限制，见下方追问。
- 需要打破的场景：
  1. **SPI**：核心库要发现应用提供的实现类时，`ServiceLoader.load(service)` 默认使用线程上下文类加载器，也可以显式指定加载器，见[《01 Java 基础》](01-Java基础.md)01-15；
  2. **Tomcat**：每个 Web 应用有自己的 WebappClassLoader，**优先自己加载**（java.* 等核心类除外），实现应用之间的隔离，允许不同应用使用同一个库的不同版本；
  3. **热部署**：丢弃旧的类加载器、创建新的类加载器重新加载，例如 Spring Boot DevTools 的重启类加载器；
  4. **OSGi 等模块化框架**：类加载器之间是网状委派。
- JDK 9 模块化后的变化：平台和应用类加载器在委派给父加载器之前，会先判断要加载的类属于哪个命名模块，**直接交给负责该模块的加载器**。

**深入剖析**

```mermaid
flowchart BT
    APP["应用类加载器<br/>类路径上的类"] -->|"1. 先委派给父加载器"| PLAT["平台类加载器<br/>java.sql 等平台模块"]
    PLAT -->|"2. 再委派"| BOOT["启动类加载器<br/>java.base 等核心模块"]
    CUS["自定义类加载器"] -->|"委派"| APP
    BOOT -.->|"3. 找不到时，由子加载器自己 findClass"| PLAT
    PLAT -.->|"找不到"| APP
```

类的身份 = **类的全限定名 + 定义它的类加载器**。同名的类被两个不同的加载器加载，就是两个不同的类型。这解释了一个经典的诡异异常：`ClassCastException: com.x.User cannot be cast to com.x.User`。常见于热部署之后，或者同一个类既在 Web 应用中、又在容器的共享目录中。

**追问链**

1. **自定义类加载器应该重写 loadClass 还是 findClass？**
   只想从新的位置加载类时，重写 `findClass`，保留双亲委派；只有在确实要改变委派顺序时（比如实现 Tomcat 那样的隔离），才重写 `loadClass`。
2. **类什么时候会被卸载？**
   对普通具名类，关键是**定义它的加载器已经可以被垃圾收集器回收**，见 [JLS 12.7](https://docs.oracle.com/javase/specs/jls/se25/html/jls-12.html#jls-12.7)。加载器、Class 对象和实例之间相互引用，若整体已不可达，也可能一起被回收。是否真的卸载由虚拟机决定。启动类加载器定义的类不可卸载。
3. **Spring Boot 的可执行 jar 是怎么加载嵌套 jar 的？**
   标准的 `URLClassLoader` 不能直接读取 jar 中嵌套的 jar。Spring Boot 的启动器使用自己的类加载器和 URL 处理器读取 `BOOT-INF/lib` 下的依赖，`Main-Class` 指向 Spring Boot 的启动类，再由它启动应用的主类。

**架构师加分点**

做插件化、多租户脚本、规则引擎热更新这类需求时，类加载器隔离是核心手段：每个插件一个类加载器，共享 API 由父加载器加载，实现由插件加载器加载。同时要防止类加载器泄漏：插件卸载时清理它注册的线程、ThreadLocal、JDBC 驱动、定时任务，否则元空间会持续增长。

**追问　两个线程同时请求同一个类，会各定义一次吗？**

看 OpenJDK 25 的 `ClassLoader.loadClass`。默认实现先取得 `getClassLoadingLock(name)` 返回的锁，在锁内用 `findLoadedClass` 检查，再尝试委派和自行查找。第二个线程拿到锁时可以复用第一次的成功结果。普通加载器默认锁住自身，注册为支持并行加载的类加载器可以按类名分锁。自己改写流程丢了这层保护，同一加载器重复定义同名类可能抛出 LinkageError。

**追问　自定义加载器先查自己的包，就能替换 java.lang.String 吗？**

改变查找顺序解决的是谁先尝试加载。普通应用类加载器通过 `defineClass` 定义 `java.*` 下的类还会受到包名限制，抛出 SecurityException。即便另起包名写一个 String，也改变不了既有字节码对 `java/lang/String` 的符号引用。参见 [ClassLoader.defineClass](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/ClassLoader.html)。

**追问　Spring Boot 能加载嵌套 JAR，就说明它全面绕过了双亲委派吗？**

先看 [可执行 JAR 的启动入口](https://docs.spring.io/spring-boot/specification/executable-jar/launching.html)。`Main-Class` 指向启动器，`Start-Class` 指向业务入口。启动器扩展应用类加载器能搜索的范围，让它看见 `BOOT-INF/classes` 和 `BOOT-INF/lib`。能找到嵌套依赖和遇到同名类时先问谁，是两个问题。

本机用 Boot Loader 3.5.6 和 OpenJDK 25 组装一个最小可执行 JAR，把测试类只放进内层依赖。业务入口的加载器是 `LaunchedClassLoader`，它的父加载器是系统加载器，当前线程的上下文加载器是前者。系统加载器单独查测试类失败，前者能找到。排查 IDE 正常、打包后 SPI 找不到实现时，应同时检查服务描述文件和查找时使用的加载器，参见 [Boot 的类加载限制](https://docs.spring.io/spring-boot/specification/executable-jar/restrictions.html)。

---

## 三、垃圾回收基础

### 04-06 如何判断对象可以回收？GC Roots 和四种引用

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解可达性分析，能否说出四种引用各自的使用场景。

**30 秒版回答**

- JVM 用**可达性分析**：从一组 GC Roots 出发沿引用关系遍历，遍历不到的对象就是可回收的。不用引用计数，因为它解决不了循环引用。
- 常见的 GC Roots：
  - 各线程栈帧中的局部变量和参数；
  - 已加载类的静态字段（类本身由类加载器持有）；
  - JNI 引用；
  - 被 synchronized 持有的锁对象；
  - JVM 内部的引用（基本类型对应的 Class 对象、常驻的异常对象、系统类加载器等）。
- 四种引用强度：

| 引用 | 何时被回收 | 典型用途 |
| --- | --- | --- |
| 强引用 | 只要可达就不回收 | 普通对象引用 |
| 软引用 SoftReference | 保证在抛 OOM 之前回收；**一段时间没被访问，内存充足时也会回收** | 内存敏感的缓存（实际很少推荐，见追问） |
| 弱引用 WeakReference | 下一次 GC 时 | WeakHashMap、ThreadLocalMap 的 key |
| 虚引用 PhantomReference | 不影响回收，只用于在对象被回收后收到通知 | `Cleaner`、堆外内存释放 |

**深入剖析**

```mermaid
flowchart LR
    subgraph ROOTS["GC Roots"]
        R1["线程栈中的局部变量"]
        R2["类的静态字段"]
        R3["JNI 引用 / 锁对象"]
    end
    R1 --> A["对象 A"]
    A --> B["对象 B"]
    R2 --> C["对象 C"]
    D["对象 D"] --> E["对象 E"]
    E --> D
    NOTE["D、E 互相引用，但从任何 GC Root 都不可达<br/>可以回收（引用计数法做不到）"] -.- D
```

**追问链**

1. **为什么不推荐用软引用做缓存？**
   回收时机不受你控制。HotSpot 的规则是：距离上次访问超过"**可用堆的 MB 数 × `SoftRefLRUPolicyMSPerMB`**"毫秒就回收，这个参数默认 1000，即每 1 MB 可用堆保留 1 秒。于是两头不讨好：
   - 堆很大、很空闲时，软引用能活几十分钟甚至更久，把堆占满，然后在内存紧张时被大批清空，缓存同时失效，流量全部打到数据库；
   - 参数调小后，内存还很充裕也会被清掉。实测把它设为 1，堆还有约 510 MB 可用，1.5 秒没访问的软引用照样被回收。

   缓存应该用有明确容量上限和淘汰策略的组件（Caffeine）。
2. **对象被判定不可达后，一定马上被回收吗？**
   不一定。它只是"可回收"，具体什么时候回收取决于收集器和它所在的区域。历史上覆盖了 finalize 的对象还要经过一次 finalize 才能真正回收，见[《01 Java 基础》](01-Java基础.md)01-06。

---

### 04-07 GC 算法与分代收集；对象什么时候进入老年代？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解三种基本算法的取舍，以及对象晋升的几种路径。

**30 秒版回答**

- 三种基本算法：
  - **标记-清除**：会产生内存碎片；
  - **标记-复制**：没有碎片，但需要额外的空闲空间，适合存活率低的区域；
  - **标记-整理**：没有碎片，但移动对象的成本高，适合存活率高的区域。
- **分代假说**：绝大多数对象朝生夕灭；熬过多次 GC 的对象往往会一直存活。所以把堆分为年轻代和老年代：年轻代用复制算法，老年代用整理算法（或者像 G1 那样按区域选择性地回收）。
- 对象进入老年代的几种情况：
  1. **年龄达到阈值**：以 G1 为例，疏散时先看对象原有年龄。达到本轮阈值就尝试晋升，复制到 Survivor 才把年龄加 1。`MaxTenuringThreshold` 是阈值上限（本机 OpenJDK 25 默认 15）；
  2. **动态年龄判断**：按年龄从小到大累加 Survivor 中的对象大小，首次严格超过目标字节数的年龄用于确定后续疏散的阈值，受上述上限约束。目标按预计 Survivor 容量和 `TargetSurvivorRatio` 计算，默认比例为 50%。已经复制进 Survivor 的对象不会因此当场再搬一次；
  3. **Survivor 分配失败**：G1 会改为尝试分配到老年代。老年代也可能分配失败，出现疏散失败；
  4. **大对象**：G1 中超过半个 Region 大小的对象（Humongous 对象）直接分配在老年代的连续 Region 中。

**深入剖析**

```mermaid
flowchart TD
    NEW["new 对象"] -->|"普通对象"| EDEN["Eden<br/>优先在 TLAB 中分配"]
    NEW -->|"G1 大对象<br/>超过半个 Region"| OLD["老年代"]
    EDEN -->|"疏散时存活"| AGE{"原年龄达到<br/>本轮晋升阈值？"}
    S["Survivor"] -->|"下一次疏散时仍存活"| AGE
    AGE -->|"否"| SPACE{"Survivor 分配成功？"}
    SPACE -->|"是，复制后年龄加 1"| S
    SPACE -->|"否"| PROMOTE["尝试晋升"]
    AGE -->|"是"| PROMOTE
    PROMOTE -->|"成功"| OLD
    PROMOTE -->|"分配失败"| FAIL["疏散失败"]
```

**追问链**

1. **为什么要有两个 Survivor 区？**
   复制算法需要一块空的目标区域。每次 Young GC 把 Eden 和其中一个 Survivor 的存活对象复制到另一个 Survivor，两个 Survivor 轮流作为"来源"和"目标"，始终有一个是空的，也就不会产生碎片。（G1 中 Survivor 由若干个 Region 组成，数量动态调整，但思想相同。）
2. **"大对象直接进老年代"有什么坑？**
   在 G1 中，频繁分配略大于半个 Region 的数组（比如一次性加载的大批量查询结果、大的 byte 数组），会占用大量 Humongous Region，导致老年代被快速填满、过早触发并发标记甚至 Full GC。可以调大 `-XX:G1HeapRegionSize`，或者在业务上避免一次性分配巨大的对象。

**追问　只留一个 Survivor，下一轮还能不能回收？**

看存活对象往哪里放。假设这一块已经有上轮幸存的对象，这一轮 Eden 和这块区域一起作为复制来源，就需要另外的可用空间接收存活对象。只剩一块且没有其他目标空间，就得改为提前晋升、另找空闲区或改用原地整理，复制成本和老年代压力都会变化。两个 Survivor 是传统布局中轮换来源和目标的办法，G1 可以把空闲 Region 分配给下一轮幸存对象。

---

### 04-08 三色标记与并发标记中的漏标问题

> ★★★ ｜ 资深 / 架构师 ｜ 中频，区分度高

**考察意图**：是否理解并发收集器的核心难题，能否说出增量更新和 SATB 的区别。

**30 秒版回答**

- 三色标记把对象分成三种状态：
  - **白色**：还没被访问到，标记结束时仍为白色的对象会被回收；
  - **灰色**：自己已被访问，但它引用的对象还没有全部扫描完；
  - **黑色**：自己和它引用的对象都已扫描完。
- 并发标记时用户线程仍在修改引用，可能造成**漏标**：一个存活对象被错误地当成垃圾回收。漏标必须**同时满足两个条件**：
  1. 一个**黑色**对象新增了一条指向**白色**对象的引用；
  2. 所有从**灰色**对象到这个白色对象的路径都被删除了。
- 破坏任意一个条件即可：
  - **增量更新**（CMS 使用）：破坏条件 1。黑色对象新增引用时用写屏障记录下来，重新标记阶段把这些黑色对象当作灰色重新扫描；
  - **SATB，原始快照**（G1、Shenandoah 使用）：破坏条件 2。删除引用时用写屏障把被删除的旧引用记录下来，按照"标记开始时的快照"把它们视为存活。代价是会多保留一些本已死亡的对象（浮动垃圾），留到下一轮回收。

**深入剖析**

```mermaid
sequenceDiagram
    participant GC as GC 标记线程
    participant APP as 用户线程
    Note over GC,APP: 初始：A 黑色（已扫描完），B 灰色，B.f → C，C 白色
    APP->>APP: A.f = C（黑色对象新增指向白色对象的引用）
    APP->>APP: B.f = null（删除灰色到白色的唯一路径）
    GC->>GC: 扫描 B，找不到 C
    GC->>GC: A 已经是黑色，不会再扫描
    Note over GC,APP: 标记结束，C 仍为白色，被回收，<br/>但 A 还在引用它，程序出错
    Note over GC,APP: 增量更新：记录 A.f = C，重新扫描 A<br/>SATB：记录被删除的 B.f → C，把 C 视为存活
```

**追问链**

1. **G1 为什么选 SATB 而不是增量更新？**
   SATB 只需要在重新标记阶段处理写屏障记录的引用，不需要重新扫描黑色对象，所以重新标记的停顿时间更短、更可预测，符合 G1 追求可控停顿的目标。
2. **ZGC 如何处理并发问题？**
   ZGC 依靠读屏障和着色指针，在用户线程读取引用时检查并修正对象状态，从而实现并发标记和并发转移，见 04-11。

---

## 四、收集器

### 04-09 垃圾收集器的演进与选型（JDK 25 视角）

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：知识是否停留在 JDK 8 的 CMS 时代，能否根据业务目标选择收集器。

**30 秒版回答**

- 演进脉络（JDK 25 视角）：

| 收集器 | 特点 | 状态 |
| --- | --- | --- |
| Serial | 单线程，STW | 仍在；**CPU 少于 2 个，或者内存不足 1792 MB** 时会被自动选中，JDK 27 起取消了这条规则，一律默认 G1（JEP 523） |
| Parallel | 多线程，吞吐优先 | 仍在；**JDK 8 的默认收集器** |
| CMS | 并发标记清除，低停顿，有碎片 | JDK 9 废弃，**JDK 14 移除**（JEP 363） |
| G1 | 分区，可预测停顿 | **JDK 9 起成为默认**（实测 JDK 25 默认即 G1） |
| ZGC | 并发转移，亚毫秒级停顿 | JDK 15 转正；JDK 21 推出分代模式；JDK 23 默认分代；**JDK 24 移除非分代模式**（实测 `-XX:+ZGenerational` 提示"support was removed in 24.0"） |
| Shenandoah | 并发转移，低停顿 | JDK 15 转正；JDK 25 分代模式转正（JEP 521）；**Oracle 发布的构建不包含它**（实测本机 jdk.java.net 构建报"not supported"），需要用 Temurin、Corretto、Red Hat 等发行版 |
| Epsilon | 只分配不回收 | JDK 11 引入，用于性能测试和极短命的任务 |

- 选型：
  - 大多数在线服务：**G1**，默认即可，先只设置堆大小；
  - 对延迟敏感、堆大（几十 GB 以上）、能接受一定吞吐损失：**分代 ZGC**；
  - 离线批处理、只看吞吐：**Parallel**；
  - 小规格容器：很多人以为"默认都是 G1"，其实 2 核 1 GB 的 Pod 默认就是 **Serial**。实测同一个 JDK 17 镜像，`--cpus 2 -m 1g` 选了 Serial，`--cpus 2 -m 4g` 才选 G1。对延迟有要求时要显式写 `-XX:+UseG1GC`，不要依赖自动选择。

**深入剖析**

```mermaid
flowchart TD
    A{"业务最关心什么?"} -->|"吞吐量<br/>离线批处理"| P["Parallel GC"]
    A -->|"延迟与吞吐兼顾<br/>大多数在线服务"| G["G1（默认）"]
    A -->|"极低延迟<br/>P99 停顿要求在毫秒以内"| B{"堆大小与资源"}
    B -->|"堆较大，有 CPU 和内存余量"| Z["分代 ZGC"]
    B -->|"堆很小"| G
    G --> CHECK["上线前压测：对比 GC 停顿、吞吐、CPU 占用"]
    Z --> CHECK
    P --> CHECK
```

**追问链**

1. **低延迟收集器的代价是什么？**
   读写屏障会消耗一部分 CPU，吞吐量通常略低于 G1 和 Parallel；并发回收需要堆留有余量，回收速度跟不上分配速度时，ZGC 会出现"分配停顿"（Allocation Stall），线程在分配内存时被阻塞。
2. **从 JDK 8 + CMS 升级到 JDK 21 + G1，参数要怎么改？**
   - 去掉所有 CMS 参数：实测在 JDK 21 / 25 上，`-XX:+UseConcMarkSweepGC`、`-XX:CMSInitiatingOccupancyFraction=70` 都会报 "Unrecognized VM option"，**JVM 直接无法启动**；
   - 去掉 `-Xmn`、`-XX:NewRatio` 之类固定年轻代大小的参数，G1 会自动调整年轻代，固定它反而会破坏停顿预测；
   - GC 日志改用统一日志 `-Xlog:gc*`。旧的 `-XX:+PrintGCDetails` 实测只打印废弃警告并自动转换，但 `-XX:+PrintGCDateStamps` 这类参数已不再识别；
   - 然后只保留堆大小和停顿目标，压测后再微调。

**追问　从 JDK 8 到 11，为什么不改参数，GC 日志也会大变？**

在典型的服务端 HotSpot 配置上，JDK 8 常默认选 Parallel GC，JDK 9 起改选 G1，目标是兼顾吞吐量和较可控的停顿。JDK 11 还有实验性的 ZGC，不能把当年的可用平台和实现等同于今天。资源受限环境可能选到其他收集器，用目标机上的 `java -XX:+PrintCommandLineFlags -version` 和启动日志确认。

**追问　并行和并发是同一件事吗？**

多个 GC 线程协作处理同一阶段叫并行。GC 和应用线程在重叠的时间内推进叫并发。一次收集可以既有并行的停顿阶段，也有并发标记阶段。以 G1 为例，初始标记搭在年轻代停顿上建立起点，应用恢复后由写屏障记录标记期间的变化，最终标记再暂停应用收尾。不同算法建立一致视图的方式不同，不能把这组停顿安排当成所有 GC 的硬性要求。

**追问　银行交易系统要求低延迟，直接上 ZGC 吗？**

把联机交易和日终批处理拆开评估。联机先拿端到端 P99.9、超时率和最低吞吐目标，把慢请求与 GC、安全点、数据库锁等待、外部清算调用对齐。若慢请求集中在行锁等待，换收集器很难达标。若确有长停顿，在同一 JDK、CPU 配额、内存上限和流量回放下，对照 G1 与 ZGC。

用相同到达速率覆盖突发交易和高存活量，计入超时请求，比较尾延迟、吞吐、CPU、RSS 和分配停滞。[ZGC 的堆容量](https://docs.oracle.com/en/java/javase/25/gctuning/hotspot-virtual-machine-garbage-collection-tuning-guide.pdf#page=50) 要给并发回收期间的新分配留空间。只有交易指标达标且保有故障切流余量才逐步切换。批处理则按完成窗口和资源成本独立选型。

---

### 04-10 G1 的工作原理

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：能否讲清 Region、记忆集、回收周期和"停顿可预测"是如何实现的。

**30 秒版回答**

- **Region 化**：堆被划分为大量大小相同的 Region（大小为 2 的幂，目标是分成约 2048 块，自动选择的范围是 1~32 MB；也可用 `-XX:G1HeapRegionSize` 指定，JDK 18 起手动最大能设到 512 MB，在 JDK 17 上设 64 MB 会直接启动失败，实测）。每个 Region 动态扮演 Eden、Survivor、Old 或 Humongous（大对象）角色，年轻代和老年代不再是固定的连续空间。
- **记忆集**（Remembered Set，RSet）：每个 Region 记录"有哪些其他 Region 引用了我"。回收某些 Region 时只需扫描它们的 RSet，不用扫描整个堆。RSet 靠写屏障维护。
- 回收周期：
  1. **Young GC**：STW，把所有年轻代 Region 中的存活对象复制到 Survivor 或老年代；
  2. 老年代占用达到**整个堆**的 45%（`InitiatingHeapOccupancyPercent`，默认开启自适应调整，已核对；JDK 27 起改名为 `G1IHOP`）时，触发**并发标记**：初始标记（借助一次 Young GC 完成）→ 并发标记 → 重新标记（STW）→ 清理；
  3. **Mixed GC**：在回收年轻代的同时，挑选一部分**垃圾最多**的老年代 Region 一起回收（Garbage-First 名字的由来）。
- **停顿可预测**：G1 根据历史数据估算每个 Region 的回收耗时，在 `MaxGCPauseMillis`（默认 200 ms，已核对）的预算内选择收益最高的一组 Region。
- 兜底：回收速度跟不上分配速度时会发生 Full GC（JDK 10 起是并行的，JEP 307），停顿很长，需要避免。

"45%" 的分母经常被答错，以为是老年代的 45%。开 `-Xlog:gc+ihop=debug` 看一眼就清楚了，`-Xmx512m` 时（JDK 25 实测）：

```text
threshold: 241591910B (45.00), target occupancy: 536870912B
```

241591910 正好是 512 MB 的 45%。

**深入剖析**

```mermaid
flowchart LR
    subgraph HEAP["G1 堆：大小相同的 Region"]
        direction TB
        R1["E"] --- R2["E"] --- R3["S"] --- R4["O"]
        R5["O"] --- R6["H"] --- R7["H"] --- R8["空闲"]
        R9["O"] --- R10["E"] --- R11["空闲"] --- R12["O"]
    end
    LEGEND["E = Eden · S = Survivor<br/>O = Old · H = Humongous（大对象，占连续 Region）"] -.- HEAP
```

```mermaid
stateDiagram-v2
    state "Young GC（只回收年轻代）" as Young
    state "并发标记周期" as Mark
    state "Mixed GC（年轻代 + 部分老年代）" as Mixed
    state "Full GC（兜底，应避免）" as Full
    [*] --> Young
    Young --> Young : Eden 满
    Young --> Mark : 老年代占用超过 IHOP 阈值
    Mark --> Mixed : 标记完成，统计出各 Region 的垃圾比例
    Mixed --> Mixed : 分多次回收候选 Region
    Mixed --> Young : 候选 Region 回收完毕
    Young --> Full : 晋升失败 / 空间耗尽
    Mixed --> Full : 回收速度跟不上分配速度
    Full --> Young
```

**追问链**

1. **`MaxGCPauseMillis` 设得越小越好吗？**
   不是。设得太小，G1 每次只能回收很少的 Region，回收速度跟不上分配速度，反而导致更频繁的 GC，甚至 Full GC。一般保持默认值，或根据业务的延迟要求做小幅调整。
2. **日志中出现 "to-space exhausted" 或 "Evacuation Failure" 是什么意思？**
   复制存活对象时找不到空闲的 Region，通常说明堆太小，或者瞬时的分配速率太高。处理方式：加大堆、降低 IHOP 让并发标记更早开始、排查突发的大量分配。
3. **G1 的写屏障做了什么？**
   有两类：写之前的屏障把被覆盖的旧引用记入 SATB 队列（用于并发标记，见 04-08）；写之后的屏障把跨 Region 的新引用对应的卡片标记为脏，后续由线程更新到 RSet。写屏障是 G1 吞吐略低于 Parallel 的主要原因，JDK 26 的 JEP 522 增加了第二张卡表，减少业务线程和优化线程之间的同步，官方在大量修改引用字段的应用上观察到 5%~15% 的吞吐提升。
4. **什么是大对象（Humongous）？为什么要避免？**
   大小超过半个 Region 的对象会绕过年轻代，直接占用连续的老年代 Region，最后一个 Region 剩下的空间也浪费了。大量产生时会频繁触发并发标记，甚至因为找不到连续 Region 而 Full GC。实测同一段代码不断分配 600 KB 的数组：Region 为 1 MB 时，日志里全是 `Pause Young (Concurrent Start) (G1 Humongous Allocation)`；改成 `-XX:G1HeapRegionSize=2m` 后一次都没有。常见来源是一次性读入的大文件、大 JSON 字符串、过大的批量查询结果。先改代码（分页、流式处理），改不了再调 Region。

**追问　Region 大小固定，G1 怎么调每次停顿？能精确卡在目标时间吗？**

同一个运行中的 G1 堆采用统一的 Region 大小，变化的是各角色占用的数量。本机 OpenJDK 25 以 64 MiB 最大堆分别指定 `-XX:G1HeapRegionSize=1m` 和 `2m`，启动日志 `-Xlog:gc+init=info` 分别显示 1M 和 2M。上限相同，分区粒度可以不同，不能把某次启动的值当成所有进程的常量。

[G1 的停顿预测](https://docs.oracle.com/en/java/javase/25/gctuning/garbage-first-g1-garbage-collector1.html) 会影响年轻代大小和混合回收的候选集合。混合回收要兼顾老年代回收进度，预算有余时才继续处理可选部分。若存活率突然升高、跨区引用增多或 CPU 被限流，实际耗时可能超过预测。目标是软约束，验收要看停顿分布和业务延迟。

---

### 04-11 ZGC 的工作原理

> ★★★ ｜ 架构师 ｜ 中频（低延迟场景高频）

**考察意图**：是否理解 ZGC 能做到停顿时间与堆大小无关的原因。

**30 秒版回答**

- 目标：GC 停顿不超过 1 毫秒（设计目标），且**停顿时间与堆大小无关**，最大支持 16 TB 的堆。
- 两个核心技术：
  - **着色指针**：在对象引用（指针）中借用若干位存放元数据（标记状态、是否已重新映射），通过指针本身就能知道对象处于 GC 的哪个阶段；
  - **读屏障**（load barrier）：用户线程从堆中读取一个引用时，插入一小段检查代码。如果指针的"颜色"不对（比如对象已经被移动），就走慢速路径：找到对象的新地址，并**把这个引用就地修正**（自愈），下次读取就不再走慢速路径。
- 因此标记、转移（移动对象）、重定位这些耗时的工作都可以与用户线程**并发执行**，只有扫描根集合等极短的步骤需要 STW。
- **分代 ZGC**（JDK 21 引入，JDK 23 成为默认，JDK 24 起是唯一模式）：增加年轻代和老年代，频繁回收年轻代，降低了回收开销和对内存余量的要求；同时引入了写屏障。

**深入剖析**

```mermaid
flowchart TD
    A["用户线程执行 obj = holder.field"] --> B{"读屏障：检查指针颜色"}
    B -->|"颜色正常（快速路径）"| C["直接使用该引用"]
    B -->|"颜色过期：对象可能已被移动"| D["慢速路径：查转发表，得到对象的新地址"]
    D --> E["把 holder.field 就地修正为新地址（自愈）"]
    E --> C
```

**追问链**

1. **ZGC 一般需要调哪些参数？**
   通常只需要设置 `-Xmx`，必要时用 `-XX:SoftMaxHeapSize` 设一个软上限，让 ZGC 尽量把堆控制在这个范围内，只在必要时才用到 `-Xmx`。其余参数（如并发 GC 线程数）大多可以交给 JVM 自适应。
2. **什么情况下 ZGC 反而表现不好？**
   CPU 资源紧张时（并发回收要和业务线程争 CPU）；分配速率极高、堆余量不足时，会出现分配停顿；对吞吐非常敏感的批处理任务，读写屏障的开销可能不划算。
3. **从 G1 切到 ZGC，堆大小可以不变吗？**
   通常要加大。着色指针占用了引用的高位，所以 ZGC **不支持压缩普通指针**，每个引用固定 8 字节（实测开启 ZGC 后 `UseCompressedOops = false`）。同样的数据，引用越多的结构占用涨得越多；再加上并发回收需要的余量，几 GB 的小堆切换后反而可能更紧张。

---

## 五、调优与排查

### 04-12 JVM 参数调优的思路；容器中如何配置 JVM？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：是否有方法论（目标、度量、单变量调整），而不是堆砌参数。

**30 秒版回答**

- 调优的顺序：
  1. **先确定目标**：延迟（P99 停顿）、吞吐（GC 时间占比）、内存占用，三者不可兼得；
  2. **先度量**：打开 GC 日志，用 JFR 采样，拿到基线数据；
  3. **先排除代码问题**：大部分"GC 问题"其实是代码问题（内存泄漏、一次性加载大量数据、缓存无上限），调参数解决不了；
  4. **一次只改一个参数**，压测对比；
  5. 默认值往往已经足够好：现代 JVM 的自适应能力很强，参数越少越好。
- 容器中的基础配置（JDK 21 / 25）：用 `MaxRAMPercentage` 而不是写死 `-Xmx`，这样调整容器规格时不用改参数；保留 GC 日志和 OOM 现场；让编排系统负责重启。

**深入剖析**

一套适合大多数在线服务的起步参数（需按压测结果调整）：

```bash
java \
  -XX:MaxRAMPercentage=70 -XX:InitialRAMPercentage=70 \
  -XX:MaxMetaspaceSize=512m \
  -Xlog:gc*,safepoint:file=/logs/gc-%p-%t.log:time,uptime,level,tags:filecount=10,filesize=50m \
  -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/dumps \
  -XX:+ExitOnOutOfMemoryError \
  -jar app.jar
```

| 参数 | 作用 | 说明 |
| --- | --- | --- |
| `MaxRAMPercentage=70` | 最大堆占容器内存的 70% | 默认只有 25%（已核对），通常偏小；剩余 30% 留给堆外内存，见 04-03 |
| `InitialRAMPercentage=70` | 初始堆与最大堆一致 | 避免运行中扩缩堆带来的停顿和抖动。不设置时，默认是内存的 1/64，JDK 26 起改为更小的最小堆 |
| `MaxMetaspaceSize` | 限制元空间 | 让类加载器泄漏尽早以 OOM 的形式暴露 |
| `-Xlog:gc*,safepoint` | 统一日志格式的 GC 和安全点日志 | 带轮转，防止写满磁盘 |
| `HeapDumpOnOutOfMemoryError` | OOM 时自动转储堆 | 转储目录要挂载持久卷，否则容器重启后就丢了 |
| `ExitOnOutOfMemoryError` | OOM 后直接退出 | 发生 OOM 的 JVM 状态已经不可信，让 K8s 重启比"带病运行"更好。**它不能覆盖所有 OOM**，见 04-13 |

**追问链**

1. **JVM 在容器里拿到的 CPU 数准确吗？**
   JVM 会根据 cgroup 的 CPU 配额计算可用的处理器数，它决定了 GC 线程数、ForkJoinPool 公共池的并行度、虚拟线程调度器的并行度等。配额很小（比如 1 个 CPU），或者内存不足 1792 MB 时，JVM 会把它当作非服务器级机器，**自动选择 Serial GC**（实测，JDK 27 起不再如此）。可以用 `-XX:ActiveProcessorCount` 显式指定。
   还有一个版本差异：老版本 JDK 会把 K8s 的 `requests.cpu`（对应 cgroup 的 cpu.shares）也折算成 CPU 数，只设 requests、不设 limits 的 Pod 可能只看到 1 个 CPU；JDK 19 起只看 `limits.cpu`（JDK-8281181，并移植到了 17u、11u 的后续更新），没有 limits 时看到的就是整台宿主机的核数。升级小版本后线程数突然变多，先查这一条。
2. **为什么不建议 `-XX:+DisableExplicitGC`？**
   NIO 分配直接内存时，如果额度不够，会调用 `System.gc()` 来回收已经不可达的 DirectByteBuffer，从而释放它们占用的堆外内存。禁用显式 GC 后这条路被堵死，可能出现 `OutOfMemoryError: Direct buffer memory`。如果是担心 `System.gc()` 造成长停顿，用 `-XX:+ExplicitGCInvokesConcurrent`，让它触发一次并发周期而不是 Full GC。

**架构师加分点**

JVM 参数应该作为**基础设施的一部分统一管理**：基础镜像中放一份经过压测的默认参数，按服务类型（在线、批处理、网关）提供少数几个模板，业务只覆盖必要的项。比每个服务各自调参、无人能说清的状况要好得多。

怎么从 QPS 和常驻数据推导堆大小，见[《垃圾回收进阶》](04-JVM垃圾回收进阶.md) 04-29。

---

### 04-13 OOM 有哪些类型？如何排查？

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否根据错误信息快速判断方向，并有一套标准的排查流程。

**30 秒版回答**

不同的错误信息指向不同的区域，排查方向完全不同：

| 错误信息 | 含义 | 常见原因 | 排查方向 |
| --- | --- | --- | --- |
| `Java heap space` | 堆无法满足本次分配 | 内存泄漏、一次性加载大量数据、堆设置过小 | 堆转储 + MAT 分析 |
| `GC overhead limit exceeded` | GC 时间占比超过 98%，却只回收了不到 2% 的堆 | 本质上与 heap space 相同，堆接近耗尽。**是否出现取决于收集器**：同一段程序，Parallel 抛它，G1 和 Serial 抛 `Java heap space`（JDK 25 实测；JDK 26 起 G1 也支持） | 同上 |
| `Metaspace` | 元空间满了 | 动态生成类过多（CGLIB、Groovy、反射访问器）、类加载器泄漏 | 统计类加载数量，找出加载类最多的类加载器 |
| `Direct buffer memory`，新版本为 `Cannot reserve … bytes of direct buffer memory` | 直接内存满了 | NIO / Netty 的缓冲区没有释放，或额度太小 | NMT、Netty 的泄漏检测 |
| `unable to create native thread` | 无法创建操作系统线程 | 线程泄漏、达到系统或容器的线程数 / 进程数上限、内存不足 | 统计线程数和线程名，检查 `ulimit -u` 和 cgroup 的 pids 限制 |
| `Requested array size exceeds VM limit` | 申请的数组超过 JVM 上限 | 代码 bug，例如长度计算错误 | 看异常堆栈 |
| 无 Java 异常，进程退出码 137 | 可能收到 SIGKILL，也可能主动以 137 退出 | OOM、强制停止等 | 对照容器退出原因和内核日志，结合 cgroup v2 的 `memory.events` 中 `oom_kill` 计数变化核实，见 04-03 和 04-37 |

**深入剖析**

标准排查流程：

```mermaid
flowchart TD
    A["进程报错或退出"] --> B{"有 Java OOM？"}
    B -->|"无，退出码 137"| K["查终止原因和内核日志<br/>区分 OOM、强停或主动退出"]
    B -->|"有"| C{"堆分配失败？"}
    C -->|"否"| N["按上表检查元空间、直接内存<br/>线程资源或数组长度"]
    C -->|"是"| D["检查 GC 日志与分配大小<br/>查找可用堆转储"]
    D --> E["有转储时用 MAT 看支配树<br/>按保留大小定位对象"]
    E --> F{"对象持续积压？"}
    F -->|"是"| G["沿 GC Roots 路径<br/>查找持有者"]
    F -->|"证据不足"| H["核对单次分配<br/>流量和堆容量"]
```

**配了 `ExitOnOutOfMemoryError` 和 `HeapDumpOnOutOfMemoryError`，就高枕无忧了吗？** 不是。它们只对**虚拟机自己**抛出的 OOM 生效，对 Java 类库代码里 `throw new OutOfMemoryError(...)` 和创建线程失败都不起作用（实测）：

| OOM 类型 | 是否触发 JVM 强制退出 | 是否自动生成堆转储 |
| --- | --- | --- |
| `Java heap space` | 退出，退出码 3 | 是 |
| 直接内存不足（`Cannot reserve … bytes of direct buffer memory`） | **不退出** | **否** |
| `unable to create native thread`（容器内限制 pids 复现） | **不退出** | **否** |

本机 OpenJDK 25 同时开启这两个选项，直接内存上限设为 1 MiB，申请 2 MiB 时捕获异常后仍能继续执行。换成 16 MiB 堆申请 32 MiB 的字节数组，虽然堆还有空余，JVM 仍生成堆转储并以 3 退出。服务进程存活也可能无法处理请求，要结合健康探测和直接内存告警判断。

**追问链**

1. **线上 8 GB 的堆，直接 `jmap -dump` 可以吗？**
   要谨慎。`jmap -dump:live` 会先触发一次 Full GC，转储期间应用停顿，大堆可能停顿几十秒，转储文件的大小取决于实际对象和转储选项，应提前检查磁盘空间。应该先把这个实例从负载均衡中摘除，再做转储。`jcmd <pid> GC.heap_dump` 默认同样会先触发 Full GC，加 `-all` 才不会；JDK 17+ 可以加 `-gz=1` 边转储边压缩，减少磁盘占用。
2. **MAT 的 Shallow Heap 和 Retained Heap 有什么区别？**
   Shallow 是对象本身占用的大小；Retained 是"如果这个对象被回收，总共能释放多少内存"，包括只被它引用的所有对象。找泄漏时看 Retained Heap。

---

### 04-37 main 抛异常、运行时 OOM、收到终止信号时，JVM 会怎么退出？

> ★★ ｜ 资深 / 架构师

**考察意图**　能否区分线程终止、JVM 关闭序列和操作系统强制终止。

**30 秒版回答**

未捕获的异常通常结束当前线程。若还有其他非守护线程，main 抛错也不一定退出进程。最后一个非守护线程结束或调用 System.exit 会启动正常关闭序列。Runtime.halt 和操作系统强杀绕过正常清理。OOM 还得看来源和启动参数，见 04-13。

**深入剖析**

| 路径 | 可以依赖什么 |
| --- | --- |
| 最后一个非守护线程结束 | 已注册的关闭钩子会尝试运行，钩子之间没有固定顺序 |
| 常见 HotSpot 在 Linux 收到 SIGTERM | 正常信号处理下会进入关闭流程，仍有平台宽限期。自定义信号处理和 `-Xrs` 等配置会影响行为 |
| SIGKILL、宿主机突然掉电 | 应用没有执行清理的机会，不能靠 finally 或关闭钩子补账 |

JVM 不会在关闭时替所有存活线程逐层退栈。关键结果应在对外确认前持久化。停机时先摘流量，再限时排空任务，最后关闭资源。未完成的请求依靠持久化进度和幂等重试恢复。规则见 [Runtime 的关闭序列](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Runtime.html)。

**追问链**

1. **退出码 137 能证明发生 OOM 吗？** 不能。常见含义是进程受到 SIGKILL，强制停止也会产生相同结果。还需核对容器终止原因、内核记录及内存事件。
2. **关闭钩子能相互等待吗？** 不要依赖另一个钩子先完成。把依赖顺序放到一个协调流程，给每一步设超时，避免超过平台宽限期。

---

### 04-14 Full GC 频繁或 GC 停顿过长，如何排查？

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否从 GC 日志中读出原因，并区分"分配太多"和"回收不掉"两类问题。

**30 秒版回答**

- 第一步看 GC 日志中 Full GC 的**触发原因**（括号里的 cause），常见的有：

| 触发原因 | 含义 | 处理思路 |
| --- | --- | --- |
| `Allocation Failure` / `G1 Evacuation Pause` 后接 Full GC | 回收速度跟不上分配速度 | 降低分配速率，增大堆，让并发标记更早开始 |
| `Metadata GC Threshold` | 元空间达到阈值 | 检查动态类生成和类加载器泄漏 |
| `System.gc()` | 代码或库显式调用 | 找出调用方，考虑 `ExplicitGCInvokesConcurrent` |
| `G1 Humongous Allocation` | 大对象分配 | 避免巨大的数组，或调大 Region |
| `To-space exhausted`（新版本写作 `Evacuation Failure: Allocation`） | 复制时没有空闲 Region | 增大堆，提前开始并发标记 |

- 第二步判断是"**分配太多**"还是"**回收不掉**"：
  - 每次 Full GC 后老年代占用都能降到很低：说明是分配速率太高、对象过早晋升，属于"分配问题"；
  - Full GC 后老年代占用仍然很高，且一次比一次高：说明对象一直存活，大概率是**内存泄漏**，见 04-15。
- 常用工具：`jstat -gcutil <pid> 1000` 每秒观察各区域使用率和 GC 次数；用 JFR 的分配采样找出分配最多的代码位置。

**深入剖析**

看一段真实的 G1 日志（JDK 25，`-Xmx256m`，程序不断往静态集合里放数据）：

```text
GC(6) Pause Young (Normal) (G1 Evacuation Pause) (Evacuation Failure: Allocation) 241M->241M(256M) 1.273ms
GC(7) Pause Young (Prepare Mixed) (G1 Evacuation Pause) (Evacuation Failure: Allocation) 253M->255M(256M) 1.916ms
GC(8) Pause Full (G1 Compaction Pause) 255M->234M(256M) 6.125ms
```

每行按"类型 → 原因 → 回收前 → 回收后（堆大小）→ 停顿"来读：

1. `241M->241M`：Young GC 什么也没回收掉，存活对象没有空闲 Region 可以搬，标出了转移失败；
2. `253M->255M`：回收后反而变多，说明已经到了极限；
3. `Pause Full ... 255M->234M`：被迫做整堆压缩，但 234M 仍然占堆的 91%。**Full GC 之后占用依然很高，就是"回收不掉"的信号**，应该去做堆转储找泄漏，而不是继续调 GC 参数。

如果第 3 行变成 `255M->30M`，结论就完全相反：对象大部分是垃圾，只是分配太快，这时才轮到降低分配速率、加大堆或者提前触发并发标记。

**追问链**

1. **Young GC 停顿也很长，可能是什么原因？**
   存活对象太多（复制的成本与存活对象数量成正比）；跨代引用多，扫描记忆集耗时长；或者问题不在 GC 本身，而是**线程迟迟到不了安全点**，见 04-18。
2. **如何减少对象分配？**
   复用对象（尤其是大的缓冲区）；避免在循环中创建临时对象；避免把大量数据一次性加载到内存，改为分页或流式处理；日志中避免拼接无用的字符串（使用占位符）。

继续深挖：[《垃圾回收进阶》](04-JVM垃圾回收进阶.md) 04-20（停顿花在哪个阶段）、04-26（Mixed GC 收不动）、04-28（从日志算速率）、04-32（停顿突然变长的分层定位）。

**追问　Full GC 多久一次才正常？**

先确认采集工具统计的事件在当前收集器里代表什么，再按照原因、停顿和业务影响分组。一次持续数秒且阻塞交易的 Full GC 就值得排查。维护期明确触发的一次诊断回收，处理优先级可以不同。观察时把请求量、分配速率、每次回收前后占用和最慢请求放到同一时间轴，比较同负载下的趋势。计数为零仍可能发生分配停滞或长时间到达安全点。

---

### 04-15 内存泄漏有哪些常见场景？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否有真实的排查经验，能否举出具体场景。

**30 秒版回答**

Java 中的"内存泄漏"指对象已经没有用了，却仍然从 GC Roots 可达，无法被回收。常见场景：

1. **无上限的静态集合或缓存**：用 static 的 HashMap 做缓存，只放不删；
2. **ThreadLocal 没有 remove**：在线程池中，value 随线程一直存活，见[《03 Java 并发》](03-Java并发.md)03-19；
3. **监听器、回调注册后没有注销**；
4. **资源没有关闭**：连接、流、文件句柄；
5. **非静态内部类或匿名类持有外部类的引用**：内部类对象被长期持有（例如提交到线程池的匿名 Runnable、注册的回调），外部类对象也就无法回收；
6. **可变对象做 HashMap 的 key**：key 的 hashCode 改变后无法再删除，见[《01 Java 基础》](01-Java基础.md)01-01；
7. **类加载器泄漏**：热部署后旧的类加载器被某个线程、ThreadLocal 或 JDBC 驱动注册表引用，导致旧版本的所有类都无法卸载；
8. **大集合的 subList 被长期持有**，见[《02 集合类》](02-集合类.md)02-18。

**深入剖析**

判断方法：观察**每次 Full GC 之后**的老年代占用。正常的应用呈"锯齿状"，每次 Full GC 后都能回落到相近的水平；泄漏的应用则是锯齿的底部不断抬高。

定位方法：间隔一段时间做两次堆转储，在 MAT 中对比，看哪类对象的数量在持续增长，再沿着它到 GC Roots 的路径找到持有者。

**追问链**

1. **内存泄漏和内存溢出是什么关系？**
   泄漏是原因之一，溢出是结果。泄漏积累到一定程度会导致溢出；但溢出也可能只是因为负载太大、堆太小，并没有泄漏。

---

### 04-16 常用的 JVM 诊断工具有哪些？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否有实际使用经验，能否为不同问题选对工具。

**30 秒版回答**

| 工具 | 用途 | 注意事项 |
| --- | --- | --- |
| `jcmd` | **统一入口**：`Thread.print`、`GC.heap_info`、`GC.class_histogram`、`GC.heap_dump`、`VM.flags`、`VM.native_memory`、`JFR.start`、`Thread.dump_to_file` | 优先使用，能替代下面大部分 j 系列工具 |
| `jstat` | 实时观察 GC 统计 | 开销极小，适合线上持续观察 |
| `jstack` | 线程转储 | 不显示虚拟线程，虚拟线程用 `jcmd Thread.dump_to_file -format=json` |
| `jmap` | 对象直方图、堆转储 | `-histo:live` 和 `-dump:live` 都会触发 Full GC。改用 `jcmd` 也一样：`GC.class_histogram` 和 `GC.heap_dump` 默认就会触发，加 `-all` 才不会（实测） |
| JFR + JMC | 低开销的持续记录：CPU、分配、锁、IO、GC、虚拟线程 | 默认配置的开销很低，可以在生产环境常开；JDK 25 新增了方法计时，见下方 |
| async-profiler | CPU、内存分配、锁、墙钟时间的火焰图 | 没有安全点偏差，比基于 JVMTI 采样的工具更准确 |
| Arthas | 线上诊断：`dashboard`、`thread -n 3`、`watch`、`trace`、`jad` 反编译 | 会修改字节码，用完要执行 `stop` 还原 |
| MAT | 分析堆转储 | 大的转储文件需要给 MAT 分配足够的内存 |

**追问链**

1. **什么是安全点偏差？**
   一些采样分析工具只能在线程到达安全点时采样，而热点循环中可能很少有安全点，导致采样结果偏向某些位置，看不到真正耗 CPU 的代码。async-profiler 基于操作系统信号和 `AsyncGetCallTrace` 采样，没有这个问题。
2. **不改代码、不装 Agent，怎么统计某个方法的耗时？**
   JDK 25 的 JFR 支持按方法计时和追踪（JEP 520）。例如启动慢，怀疑是某个类的静态初始化拖的，用一行参数就能把所有静态代码块的耗时排出来（实测）：

   ```bash
   java '-XX:StartFlightRecording:method-timing=::<clinit>,filename=clinit.jfr' -jar app.jar
   jfr view method-timing clinit.jfr
   ```

   ```text
   Timed Method                    Invocations  Minimum Time  Average Time  Maximum Time
   Boot$SlowConfig.<clinit>()                1 183.000000 ms 183.000000 ms 183.000000 ms
   Boot$FastConfig.<clinit>()                1   0.001790 ms   0.001790 ms   0.001790 ms
   ```

   过滤条件也可以写成具体的类或方法，例如 `com.example.OrderService::create`。JDK 25 之前，同样的需求一般用 Arthas 的 `trace` / `monitor`。

**追问　旧排障笔记从 jps 写到 jhat，换到 JDK 25 还照抄吗？**

先按问题选证据。在本机 OpenJDK 25 的 `bin` 目录核对过下列工具，旧版堆分析工具 `jhat` 已在 JDK 9 [移除](https://openjdk.org/jeps/241)。已有堆转储可以交给 Eclipse MAT 离线分析。

| 目的 | 命令示例 | 容易误判的地方 |
| --- | --- | --- |
| 找 Java 进程 | `jps -l` | [jps](https://docs.oracle.com/en/java/javase/25/docs/specs/man/jps.html) 受权限和进程可见范围影响，没列出不等于进程已退出 |
| 比较多个时点的栈 | `jstack -l PID` | 一份线程转储只能说明采样那一刻。结合多次栈、锁持有者和线程 CPU 才能区分忙等和阻塞 |
| 看对象占用 | `jmap -histo PID` | 直方图只按类聚合，找谁持有对象还要看引用链。堆转储含业务数据，要限制访问和留存时间 |
| 查实际部署类 | `javap -c -v Order.class` | 查的是所给文件的指令和常量池，先核对它与实际加载版本是否一致 |
| 看 GC 趋势 | `jstat -gcutil PID 1000 10` | [每隔约一秒采样](https://docs.oracle.com/en/java/javase/25/docs/specs/man/jstat.html)，共十次。累计时间差不能还原每次暂停，长停顿要对照 GC 日志或 JFR |

这里的 PID 需换成目标进程号。线程转储、堆转储和进程崩溃生成的 core 文件用途不同，申请诊断材料时要明确想回答的问题。

---

## 六、执行引擎

### 04-17 JIT 编译做了哪些优化？

> ★★★ ｜ 资深 ｜ 中频

**考察意图**：是否理解 Java "越跑越快"的原因，能否解释逃逸分析的真实效果。

**30 秒版回答**

- **分层编译**（`TieredCompilation`，默认开启）：代码先由解释器执行，热点方法依次被 C1（编译快，优化少）和 C2（编译慢，优化激进）编译。热点通过方法调用计数器和循环回边计数器探测，循环可以在运行中途切换到编译后的代码（OSR，栈上替换）。实测分层编译下进入 C2 的调用阈值 `Tier4InvocationThreshold` 默认 5000。
- 主要优化：
  - **方法内联**：最重要的优化，消除调用开销，并为其他优化创造条件。普通调用点只内联字节码不超过 35 字节的方法，热点调用点放宽到 325 字节（实测 `MaxInlineSize = 35`、`FreqInlineSize = 325`）。这只是上限，内联深度过大、目标方法已经编译成很大的本地代码等情况下仍会放弃；
  - **逃逸分析**：判断对象是否会逃出方法或线程，在此基础上做**标量替换**（把对象拆成若干局部变量，不再在堆上分配）和**锁消除**（实测 `DoEscapeAnalysis`、`EliminateAllocations`、`EliminateLocks` 默认都开启）；
  - 循环展开、去除冗余的空值和范围检查、**内建函数**（intrinsic，直接用特定的 CPU 指令实现 `System.arraycopy`、`Math` 中的方法等）。
- **去优化**：C2 的优化基于运行时收集的类型统计（例如"这个接口到目前为止只有一个实现"），假设被打破时会退回解释执行，之后重新编译。

**深入剖析**

```mermaid
flowchart LR
    I["解释执行<br/>同时收集调用次数和类型统计"] -->|"调用次数达到阈值"| C1["C1 编译<br/>快速生成本地代码，继续收集统计"]
    C1 -->|"成为真正的热点"| C2["C2 编译<br/>内联 · 逃逸分析 · 循环优化"]
    C2 -->|"优化假设被打破<br/>例如出现了新的实现类"| DEOPT["去优化<br/>退回解释执行"]
    DEOPT --> I
```

一个常见误解：**HotSpot 并没有真正把对象分配到栈上**。逃逸分析的效果是标量替换，对象被拆成字段对应的局部变量，可能直接放在寄存器里，根本不存在一个对象。

**追问链**

1. **"Code Cache is full. Compiler has been disabled" 是什么问题？**
   存放 JIT 编译结果的 Code Cache 满了（实测默认预留 240 MB），JIT 停止编译新的热点方法，后续代码只能解释执行，性能会断崖式下降。动态生成大量类的应用更容易遇到，可以调大 `ReservedCodeCacheSize`。
2. **一个方法写了几千行，除了难维护，对性能有影响吗？**
   有，而且可能很大。字节码超过 8000 字节的方法，HotSpot **永远不会编译**，再热也只能解释执行（`DontCompileHugeMethods`，默认开启）。实测一个 13578 字节的方法，预热后调用 2 万次要 156 ms，关掉这个限制后是 26 ms，差 6 倍。常见的是代码生成器产出的巨型 switch、超长的规则方法。解决办法是拆方法，不是关参数。
3. **服务刚启动时为什么慢？怎么缓解？**
   热点代码还在解释执行，JIT 还没完成编译（预热问题）。缓解方法：发布时用预热流量提前触发编译；JDK 25 的 AOT 缓存可以保存方法的运行统计（JEP 515），让新启动的 JVM 更快地进入编译状态，见 04-19。

---

### 04-36 同一份 jar 为什么在另一台机器跑不起来？Java 到底编译了几次？

> ★★ ｜ 资深

**考察意图**　能否把可移植的 class 文件与运行平台上的本地代码、系统资源区分开来。

**30 秒版回答**

javac 把源码编成有版本号的 class 文件。HotSpot 可以解释执行字节码，也可以把热点方法编译成本机指令，甚至按新的运行信息重编译。跨平台成立的前提包括目标 JVM 能读这个版本、依赖完整、系统能力满足要求。

**深入剖析**

| 报错或现象 | 首先核对 |
| --- | --- |
| UnsupportedClassVersionError | 用 `javap -verbose` 查 major version，对照运行时。构建端用 `--release` 约束目标和标准库 API |
| UnsatisfiedLinkError | JNI 库是否存在，操作系统、CPU 架构、动态链接依赖是否匹配 |
| 同一文件解析出不同结果 | 字符集、行尾、时区、路径大小写和权限，避免依赖机器默认值 |

Java 常把可移植性放在字节码层。C++ 常见部署方式是为目标 ABI 编译，借助 RAII 在作用域退出时析构局部资源。Java 的 GC 回收不可达对象，文件和连接仍应显式关闭。选型时把部署目标、现有库、冷启动和维护成本一起评估，不按语言给性能排固定名次。

**追问链**

1. **反编译能恢复原源码吗？** `javap -c` 是反汇编，展示指令。反编译器从指令重构高级语法，源码注释、局部变量名和原始语法糖可能已经丢失。不同写法生成相同指令的例子见 <a href="01-Java基础.md#01-32-while-true-和-for--哪个更快忙等可以用空循环吗">01-32</a>。
2. **垃圾回收是 Java 独有的吗？** Go 和 .NET 等运行环境也提供 GC。回收策略属于具体运行时，不能将 HotSpot 的收集器选择套用到其他语言。

---

### 04-18 什么是安全点？为什么 GC 很短但应用停顿很长？

> ★★★ ｜ 架构师 ｜ 中频，区分度高

**考察意图**：是否理解 STW 的完整过程，是否遇到过"到达安全点耗时"的问题。

**30 秒版回答**

- **安全点**（safepoint）是代码中一些特定位置（方法返回、非计数循环的回边等），线程在这些位置时，JVM 能准确知道它的栈上哪些位置存放着对象引用。
- 需要 STW 的操作（GC 的停顿阶段、去优化、类重定义、部分线程转储等）要先让**所有**线程到达安全点。整个停顿 = **等所有线程到达安全点的时间（TTSP）** + 真正执行操作的时间。
- 如果某个线程在执行一个很长的循环、迟迟不经过安全点，其他所有已经停下来的线程都要等它。这就是"GC 日志显示只用了 10 毫秒，应用却停了 2 秒"的原因。
- 历史上的典型场景：以 int 为计数器的循环（计数循环）被 C2 优化掉了安全点检查。JDK 10 引入了**循环条带挖掘**（loop strip mining），把长循环拆成每 1000 次迭代检查一次安全点，大大缓解了这个问题。但它**只在 G1、ZGC 下默认开启**，Serial 和 Parallel 默认仍是关闭的（实测 `UseCountedLoopSafepoints` 分别为 true 和 false）。
- JDK 10 还引入了**线程本地握手**（JEP 312），一部分操作可以逐个线程执行，不再需要全局安全点。

**深入剖析**

```mermaid
sequenceDiagram
    participant VM as VM 线程
    participant T1 as 业务线程 1
    participant T2 as 业务线程 2（长循环中）
    VM->>T1: 请求进入安全点
    VM->>T2: 请求进入安全点
    T1->>VM: 很快到达安全点并阻塞
    Note over T2: 仍在执行没有安全点检查的长循环……
    T2->>VM: 终于到达安全点
    VM->>VM: 执行 GC 停顿阶段（可能只需 10 ms）
    VM->>T1: 恢复执行
    VM->>T2: 恢复执行
    Note over VM,T2: 应用停顿 = 等待 T2 的时间 + GC 时间
```

排查：打开 `-Xlog:safepoint`，看每次安全点操作中"到达安全点"花了多久；JFR 中也有安全点相关事件。

复现一次：一个线程执行 10 亿次的计数循环，主线程调用 `System.gc()`（JDK 25 实测，日志有删减）：

```text
# Parallel：GC 本身只有 2 毫秒，等那个循环等了 3.87 秒
Safepoint "ParallelGCCollect", Reaching safepoint: 3874917375 ns, At safepoint: 2086917 ns

# G1：循环被条带化，0.23 毫秒就停下来了
Safepoint "G1CollectFull", Reaching safepoint: 231125 ns, At safepoint: 6287875 ns

# Parallel 加上 -XX:+UseCountedLoopSafepoints -XX:LoopStripMiningIter=1000
Safepoint "ParallelGCCollect", Reaching safepoint: 277459 ns, At safepoint: 17384583 ns
```

看日志时抓住 `Reaching safepoint` 这一项：它大，就去找长循环，调 GC 参数没有用。离线计算服务喜欢用 Parallel，恰好最容易碰到。

**追问链**

1. **处于 native 代码中的线程会阻塞安全点吗？**
   不会。执行 native 代码的线程被视为已经处于安全状态（它不会修改 Java 堆中的引用），只有在返回 Java 代码时才会被拦住。
2. **大数组拷贝、大对象清零会影响安全点吗？**
   某些内建操作在执行期间不检查安全点，超大的数组操作可能拖长 TTSP。这是避免一次性分配和拷贝超大数组的又一个理由。

---

## 七、启动优化

### 04-19 如何优化 Java 应用的启动速度？

> ★★★ ｜ 架构师 ｜ 中频（云原生、Serverless 场景高频）

**考察意图**：是否了解 JDK 近几个版本在启动优化上的进展，能否根据场景选择方案。

**30 秒版回答**

- 启动慢的三个来源：**类的加载与链接**、**框架初始化**（Spring 扫描 Bean、创建代理）、**JIT 预热**（刚启动时以解释执行为主）。
- 方案按侵入性从低到高：

| 方案 | 原理 | 版本 / 适用 |
| --- | --- | --- |
| CDS / AppCDS | 把解析好的类元数据存成归档文件，启动时直接映射 | JDK 12 起 JDK 自身的类默认使用 CDS；应用类需要额外生成归档，JDK 19 起加 `-XX:+AutoCreateSharedArchive -XX:SharedArchiveFile=app.jsa` 就能自动生成和更新，还在用 JDK 21 的服务首选它 |
| **AOT 缓存** | 训练运行时记录加载并链接好的类，下次启动直接使用；JDK 25 还能保存方法的运行统计 | JDK 24 引入（JEP 483），JDK 25 简化为一步生成（JEP 514），并加入方法剖析数据（JEP 515）；JDK 26 起缓存里的 Java 对象可用于任意收集器，之前 ZGC 用不上这部分（JEP 516） |
| CRaC | 在应用预热完成后对整个进程做检查点，之后从检查点恢复 | 需要支持 CRaC 的 JDK 发行版，仅限 Linux；要处理好连接、文件句柄等资源的关闭与重建 |
| GraalVM Native Image | 提前编译成本地可执行文件（封闭世界假设） | 启动最快、内存最小；但构建慢，反射和动态代理需要额外配置，峰值性能可能不如 JIT |

- JDK 25 中 AOT 缓存的用法（实测）：

```bash
# 训练运行：执行一遍有代表性的流程，退出时生成 AOT 缓存
java -XX:AOTCacheOutput=app.aot -cp app.jar com.example.Main

# 正式运行：使用缓存
java -XX:AOTCache=app.aot -cp app.jar com.example.Main
```

  实测注意点：类路径中**不能包含目录**，必须全部是 jar 包，否则生成时报 "Cannot have non-empty directory in paths"。

**深入剖析**

```mermaid
flowchart LR
    subgraph TRAIN["构建阶段：训练运行"]
        T1["启动应用"] --> T2["执行代表性的流程<br/>加载类、执行热点方法"]
        T2 --> T3["退出时写出 app.aot<br/>已加载链接的类 + 方法运行统计"]
    end
    subgraph RUN["生产启动"]
        R1["-XX:AOTCache=app.aot"] --> R2["直接映射已链接好的类"]
        R2 --> R3["借助运行统计更早完成 JIT 编译"]
    end
    T3 --> R1
```

**追问链**

1. **AOT 缓存有什么约束？**
   训练和生产必须使用**同一个 JDK 版本、同一个平台**，类路径要一致（生产中可以在后面追加），否则缓存无法使用，JVM 会回退到正常启动。所以缓存应该在构建镜像时生成，和应用打包在一起。
2. **Spring Boot 应用怎么用这些能力？**
   Spring Boot 3.3 起文档中提供了 CDS 的使用方式：用一个"启动完上下文就退出"的训练运行生成归档。Spring Boot 3 起也支持 GraalVM Native Image（AOT 处理会在构建时生成 Bean 定义代码，减少运行时反射）。
3. **Native Image 适合什么场景？**
   Serverless 函数、命令行工具、需要快速扩容的小服务。对于长期运行、依赖大量反射和动态特性的大型单体应用，JIT 的峰值性能和兼容性优势通常更重要。

**架构师加分点**

选择启动优化方案时，先量化"启动慢"带来的真实影响：是影响弹性扩容的速度？是影响发布时长？还是 Serverless 的冷启动？不同的问题对应不同的方案。对于大多数 Kubernetes 上的常规服务，AOT 缓存（零代码改动）+ 合理的就绪探针和预热，就已经能解决大部分问题。

**追问　服务已就绪，刚接流量时 Load、CPU 和响应时间一起升高，如何判断是不是 JIT 预热？**

对照同版本、同请求分布的新老实例。Linux 的 Load 还包含不可中断睡眠任务，先看可运行队列、CPU 限流和磁盘等待。再把首次请求的耗时拆成类加载、连接建立、缓存回源和业务计算，把 [JFR](https://docs.oracle.com/en/java/javase/25/troubleshoot/troubleshoot-performance-issues-using-jfr.html) 的编译事件、编译线程 CPU 与请求尾延迟按时间对齐。

短进程尤其要核对事件开关和阈值。本机 OpenJDK 25 启动一个 Spring 小程序，默认 `profile` 录制没有采到 `jdk.Compilation` 事件，显式启用该事件并把阈值降到 0 毫秒后能采到。没有事件不能直接断定没有编译，采到编译也不能直接归因。用不产生业务副作用的代表性请求预热，逐步放量，对比首批请求 P99、错误率和达到稳定吞吐所需时间，确认收益。

**追问　开了 AOT 缓存，为什么启动后仍能看到 JIT 编译？**

AOT 说的是把一部分工作移到运行前，先确认产物究竟是什么。JDK 25 的 HotSpot AOT 缓存可以复用类的加载、链接成果和方法剖析数据，运行时仍可根据真实热点生成并优化机器码。提前生成独立本地可执行文件是另一种部署路径。对训练阶段缺失的请求路径，要单独测首次执行和稳定后的延迟，不能拿进程启动时间替代。
