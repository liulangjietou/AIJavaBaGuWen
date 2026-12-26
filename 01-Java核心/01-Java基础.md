# 01 · Java 基础

> 适用岗位：Java 资深开发 / 架构师
> 版本基线：JDK 21 / JDK 25（LTS），JDK 8 时代的差异单独标注；JDK 26、27（非 LTS）的内容来自官方发行说明，本机没有这两个版本，未实测
> 事实核对：标「已核对」「实测」的结论，均用本机 OpenJDK 25 运行或读取 `-XX:+PrintFlagsFinal` 得到
> 相关分类：[《02 集合类》](02-集合类.md)（HashMap）、[《03 Java 并发》](03-Java并发.md)、[《04 JVM》](04-JVM.md)（类加载、字符串常量池）、[《05 Spring》](../02-框架与容器/05-Spring.md)（AOP 代理）

## 题目索引

| 编号 | 题目 | 难度 | 层级 |
| --- | --- | --- | --- |
| [01-01](#01-01-equalshashcode-的关系为什么重写-equals-必须重写-hashcode) | `==`、equals、hashCode 的关系？为什么重写 equals 必须重写 hashCode？ | ★ | 资深 |
| [01-02](#01-02-string-为什么不可变常量池与字符串拼接在新版本中如何实现) | String 为什么不可变？常量池与字符串拼接在新版本中如何实现？ | ★★ | 资深 |
| [01-26](#01-26-一个汉字占几个-char字符串的长度上限按什么算) | 一个汉字占几个 char？字符串的长度上限按什么算？ | ★★ | 资深 |
| [01-03](#01-03-包装类缓存与自动拆装箱有哪些坑) | 包装类缓存与自动拆装箱有哪些坑？ | ★ | 资深 |
| [01-27](#01-27-为什么取绝对值后分片下标还是负数) | 为什么取绝对值后分片下标还是负数？ | ★ | 资深 |
| [01-32](#01-32-while-true-和-for--哪个更快忙等可以用空循环吗) | while (true) 和 for (;;) 哪个更快？忙等可以用空循环吗？ | ★ | 资深 |
| [01-04](#01-04-java-是值传递还是引用传递) | Java 是值传递还是引用传递？ | ★ | 资深 |
| [01-05](#01-05-深拷贝与浅拷贝为什么不推荐-clone) | 深拷贝与浅拷贝；为什么不推荐 clone？ | ★ | 资深 |
| [01-06](#01-06-object-有哪些方法finalize-为什么被废弃) | Object 有哪些方法？finalize 为什么被废弃？ | ★★ | 资深 |
| [01-07](#01-07-抽象类和接口怎么选default-方法冲突如何解决) | 抽象类和接口怎么选？default 方法冲突如何解决？ | ★★ | 资深 |
| [01-28](#01-28-重载和重写分别什么时候决定父类引用能调用哪个实现) | 重载和重写分别什么时候决定？父类引用能调用哪个实现？ | ★★ | 资深 |
| [01-29](#01-29-枚举能直接用-ordinal-存订单状态吗版本升级后怎么读旧数据) | 枚举能直接用 ordinal 存订单状态吗？版本升级后怎么读旧数据？ | ★★ | 资深 |
| [01-08](#01-08-泛型的类型擦除桥方法与通配符) | 泛型的类型擦除、桥方法与通配符 | ★★ | 资深 |
| [01-09](#01-09-record-是什么和-lombok-的-value-有什么区别) | record 是什么？和 Lombok 的 @Value 有什么区别？ | ★★ | 资深 |
| [01-10](#01-10-sealed--record--模式匹配能解决什么问题) | sealed + record + 模式匹配能解决什么问题？ | ★★★ | 架构师 |
| [01-23](#01-23-类和对象的初始化顺序是怎样的构造器里为什么不能调用可重写的方法) | 类和对象的初始化顺序是怎样的？构造器里为什么不能调用可重写的方法？ | ★★ | 资深 |
| [01-30](#01-30-一个类没有无参构造器还能被框架创建吗) | 一个类没有无参构造器，还能被框架创建吗？ | ★★ | 资深 |
| [01-24](#01-24-内部类有哪几种非静态内部类为什么容易造成内存泄漏) | 内部类有哪几种？非静态内部类为什么容易造成内存泄漏？ | ★★ | 资深 |
| [01-11](#01-11-异常体系与异常处理的最佳实践) | 异常体系与异常处理的最佳实践 | ★★ | 资深 |
| [01-12](#01-12-反射的原理与性能jdk-18-之后有什么变化) | 反射的原理与性能，JDK 18 之后有什么变化？ | ★★★ | 资深 |
| [01-13](#01-13-jdk-动态代理cglibbytebuddy-的区别) | JDK 动态代理、CGLIB、ByteBuddy 的区别 | ★★★ | 资深 / 架构师 |
| [01-14](#01-14-注解的原理运行期注解和编译期注解处理器) | 注解的原理：运行期注解和编译期注解处理器 | ★★ | 资深 |
| [01-15](#01-15-spi-机制是什么和-springdubbo-的扩展机制有何不同) | SPI 机制是什么？和 Spring、Dubbo 的扩展机制有何不同？ | ★★★ | 架构师 |
| [01-16](#01-16-lambda-表达式的底层原理) | Lambda 表达式的底层原理 | ★★★ | 资深 |
| [01-17](#01-17-stream-的执行原理与-gatherers) | Stream 的执行原理与 Gatherers | ★★ | 资深 |
| [01-18](#01-18-optional-怎么用才算正确) | Optional 怎么用才算正确？ | ★ | 资深 |
| [01-19](#01-19-java-序列化机制与反序列化漏洞) | Java 序列化机制与反序列化漏洞 | ★★★ | 架构师 |
| [01-20](#01-20-bigdecimal-做金额计算有哪些坑) | BigDecimal 做金额计算有哪些坑？ | ★★ | 资深 |
| [01-21](#01-21-日期时间-api-的坑与-javatime-的正确用法) | 日期时间 API 的坑与 java.time 的正确用法 | ★★ | 资深 |
| [01-22](#01-22-java-8-到-27-的关键演进与升级关注点) | Java 8 到 27 的关键演进与升级关注点 | ★★ | 架构师 |
| [01-31](#01-31-升级到-jdk-25-后main-能省掉哪些部分怎样兼容旧运行环境) | 升级到 JDK 25 后，main 能省掉哪些部分？怎样兼容旧运行环境？ | ★★ | 资深 |
| [01-25](#01-25-二方包升级后没有重新编译的调用方会出什么问题) | 二方包升级后，没有重新编译的调用方会出什么问题？ | ★★★ | 资深 / 架构师 |

## 知识地图

```mermaid
flowchart LR
    ROOT["Java 基础"] --> OBJ["对象与类型<br/>equals · String · 包装类 · 拷贝"]
    ROOT --> OOP["类型系统<br/>接口 · 泛型 · record · sealed · 模式匹配<br/>初始化顺序 · 内部类"]
    ROOT --> EXC["异常体系"]
    ROOT --> META["元编程<br/>反射 · 动态代理 · 注解 · SPI"]
    ROOT --> FP["函数式<br/>Lambda · Stream · Optional"]
    ROOT --> SER["序列化与安全"]
    ROOT --> API["常用 API 陷阱<br/>BigDecimal · 日期时间"]
    ROOT --> VER["版本演进<br/>8 → 11 → 17 → 21 → 25"]
    META -->|"是 Spring AOP、ORM、RPC 的基础"| FRAME["框架原理"]
```

---

## 一、对象与类型

### 01-01 `==`、equals、hashCode 的关系？为什么重写 equals 必须重写 hashCode？

> ★ ｜ 资深 ｜ 高频

**考察意图**：是否理解哈希容器依赖的契约，能否说出违反契约的真实后果。

**30 秒版回答**

- `==` 比较基本类型的值，或者比较两个引用是否指向同一个对象。
- `equals` 比较"逻辑相等"，默认实现就是 `==`，由类自己按业务语义重写。
- `hashCode` 契约：**equals 相等的两个对象，hashCode 必须相等**；反过来不要求。
- 只重写 equals 不重写 hashCode，会导致 HashMap、HashSet 里"明明相等的对象却找不到"。因为哈希容器先用 hashCode 定位桶，再在桶内用 equals 比较，hashCode 不同时根本走不到 equals 这一步。

**深入剖析**

HashMap 查找一个 key 的过程：

```mermaid
flowchart TD
    A["map.get(key)"] --> B["计算 key.hashCode()<br/>再做扰动 h ^ (h >>> 16)"]
    B --> C["(n - 1) & hash 定位桶"]
    C --> D{"桶内是否有节点<br/>hash 相等?"}
    D -->|"否"| NF["返回 null<br/>（只重写 equals 时就会走到这里）"]
    D -->|"是"| E{"key == 节点 key<br/>或 key.equals(节点 key)?"}
    E -->|"是"| F["返回 value"]
    E -->|"否，继续比较下一个节点"| D
```

equals 必须满足五条约定：自反性、对称性、传递性、一致性，以及与 null 比较返回 false。最容易被破坏的是**对称性**和**传递性**，典型场景是父类和子类混合比较：

- 用 `instanceof` 判断类型时，`父类对象.equals(子类对象)` 为 true，反过来可能为 false，对称性被破坏。
- 用 `getClass() != o.getClass()` 判断时，满足对称性，但子类对象永远不等于父类对象，违反里氏替换原则。

实践中的选择：值对象优先用 record，或者把类声明为 final；需要继承的普通类，用 `getClass()` 比较。**JPA 实体是例外**：懒加载拿到的是运行时生成的代理子类，用 `getClass()` 会把同一行数据的代理和真身判为不相等，见追问 3。

**追问链**

1. **用可变对象做 HashMap 的 key 会怎样？**
   放进去之后修改了参与 hashCode 计算的字段，对象还在原来的桶里，但用新的 hashCode 去找就定位到另一个桶，于是 `get` 返回 null，`remove` 删不掉，形成"幽灵数据"和内存泄漏。key 应该是不可变对象。
2. **Lombok 的 `@EqualsAndHashCode` 有什么坑？**
   默认不包含父类字段（`callSuper = false`），子类继承了父类的 id 却不比较它，两个 id 不同的对象可能被判为相等。编译时 Lombok 会给出警告，但很容易被淹没。团队可以在 `lombok.config` 里写 `lombok.equalsAndHashCode.callSuper = call`，统一改成默认包含父类。
3. **JPA 实体的 equals 怎么写？**
   有两个坑：
   - **hashCode 会变**：用数据库 id 计算时，新建对象在保存之前 id 为 null，放进 HashSet 后再保存，hashCode 变了就找不到。做法是用业务主键（如订单号）比较，或者让 hashCode 返回固定值（牺牲哈希性能换正确性）。
   - **懒加载代理会让比较失败**：`order.getUser()` 拿到的可能是代理类。实测 Hibernate 7.2.7，真身与代理是同一行数据时：

   | equals 的写法 | `real.equals(proxy)` | 原因 |
   | --- | --- | --- |
   | `getClass() != o.getClass()` | false | 代理的类是 `User$HibernateProxy` |
   | `instanceof` + 直接读 `other.id` | false | 代理对象自己的字段没有赋值，读到 null |
   | `instanceof` + 调用 `other.getId()` | **true** | getter 会转发给真身 |

---

### 01-02 String 为什么不可变？常量池与字符串拼接在新版本中如何实现？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否了解 String 的内部结构在 JDK 9 之后的变化，能否准确判断对象创建个数。

**30 秒版回答**

- String 是 final 类，内部字段 `private final byte[] value` 不对外暴露，也没有任何修改它的方法，所以不可变。
- 不可变带来的好处：可以安全地放进常量池共享；hashCode 可以缓存；可以安全地作为 HashMap 的 key、类名、文件路径；天然线程安全。
- **JDK 9 的紧凑字符串（JEP 254）**：内部从 `char[]` 改成 `byte[]` 加一个 `coder` 字段。全是 Latin-1 字符时每个字符占 1 字节，否则按 UTF-16 占 2 字节。纯英文数字的字符串内存减半。默认开启（`CompactStrings = true`，已核对）。
- **JDK 9 的字符串拼接（JEP 280）**：`"a" + x` 不再编译成 StringBuilder，而是编译成一条 `invokedynamic`，在运行时由 `StringConcatFactory` 生成最优的拼接策略（已核对 javap 输出：`makeConcatWithConstants`）。
- 字符串常量池（StringTable）从 JDK 7 起放在堆中。

**深入剖析**

`String s = new String("ab");` 创建几个对象？

```mermaid
flowchart TD
    subgraph STACK["栈帧"]
        S["局部变量 s"]
    end
    subgraph HEAP["堆"]
        subgraph POOL["字符串常量池 StringTable"]
            LIT["String 对象 ab<br/>首次执行到该字面量时创建"]
        end
        OBJ["new 出来的 String 对象"]
        ARR["byte 数组 ab"]
    end
    S --> OBJ
    OBJ -->|"共享同一个 value 数组"| ARR
    LIT --> ARR
```

- 如果常量池中还没有 `"ab"`：会创建常量池中的那个 String，再加上 new 出来的一个，共 2 个 String 对象（两者共享底层 byte 数组）。
- 如果常量池中已有 `"ab"`：只创建 new 出来的那 1 个。
- `s.intern()` 返回常量池中的那个对象；`s == "ab"` 为 false，`s.intern() == "ab"` 为 true。
- 字面量是**懒解析**的：类加载时只登记了文本，HotSpot 第一次执行到对应的 `ldc` 指令时，才真正创建 String 并放进 StringTable。

理解了懒解析，就能答对下面这道变形题（JDK 8 和 JDK 25 实测结果一致）：

```java
String s1 = new String("ja") + new String("vaX1");      // 运行时拼出来的 "javaX1"，常量池里还没有它
System.out.println(s1.intern() == s1);                  // true：池里没有，直接把 s1 的引用登记进去

String lit = "hello-lit";                               // 先执行到字面量，池里登记的是 lit
String s2 = new String("he") + new String("llo-lit");
System.out.println(s2.intern() == s2);                  // false：池里已经有了，返回的是 lit
```

第一个结果为 true，是因为 JDK 7 起常量池搬到了堆中，`intern()` 发现池里没有时只登记**原对象的引用**；JDK 6 会往永久代里复制一份，结果是 false。

拼接的几种情况：

| 写法 | 编译结果 | 说明 |
| --- | --- | --- |
| `"a" + "b"` | 编译期直接折叠为 `"ab"` | 和字面量 `"ab"` 是同一个对象 |
| `final String a = "a"; a + "b"` | 编译期折叠 | final 局部常量也会参与折叠 |
| `a + b`（变量） | `invokedynamic makeConcatWithConstants` | JDK 9+ 运行时生成拼接逻辑 |
| 循环中 `s += i` | 每次循环都生成新的 String | 仍然要用 StringBuilder |

**追问链**

1. **既然 JDK 9 优化了拼接，循环里还需要 StringBuilder 吗？**
   需要。`invokedynamic` 只优化"一个表达式内的拼接"，循环中每次 `+=` 都会生成一个新的 String 并复制已有内容，整体是 O(n²)。
2. **intern 有什么用？有什么风险？**
   可以用来对大量重复的字符串去重（比如从数据库读出的城市名）。风险是 intern 进去的字符串都由 StringTable 管理，大量 intern 会让表持续增长，并增加 GC 处理这张表的负担。JDK 11 之前 StringTable 的桶数固定，链表变长后查找明显变慢；JDK 11 起它会按负载自动扩容，`StringTableSize`（JDK 25 默认 65536，已核对）只是初始桶数。只想节省内存时，G1 的 `-XX:+UseStringDeduplication`（默认关闭，已核对）更省心：它只合并底层数组，不改变对象身份。
3. **String 真的绝对不可变吗？**
   通过反射修改 `value` 数组可以改变内容，但 JDK 16 起对 JDK 内部类的强封装会让这种反射直接抛 `InaccessibleObjectException`，除非显式加 `--add-opens java.base/java.lang=ALL-UNNAMED`。

**追问　换一个 JDK，为什么 `s.intern() == s` 变了？**

保证成立的是内容相等的字符串调用 `intern()` 后得到同一引用。比较结果与原来的 `s` 是否同一对象，取决于调用前是否已有相等对象入池。启动器、依赖、测试框架和此前执行过的代码都可能提前用过短字符串。上面的懒解析是常见路径，不能推导出某个字面量第一次出现在源码的位置就是它首次入池的时刻。要比较版本，用各自独立的 JVM 和相同启动参数，记录 `intern()` 的返回值，不要只换两个数字就归因于版本。

**追问　共享拼接结果用 StringBuffer 就够了吗？**

`StringBuilder` 适合方法内独占的可变缓冲区。`StringBuffer` 在同一实例上同步单次操作，线程 A 的两次 append 中间仍可能插入线程 B 的内容。一条记录要整体写入，可先各自构建完整记录，再由一个线程写出，或把整条记录放到一次同步操作里。

---

### 01-26 一个汉字占几个 char？字符串的长度上限按什么算？

> ★★ ｜ 资深

**考察意图**　能否把界面字数、Java 下标、传输字节和 class 文件限制分开。

**30 秒版回答**

`char` 是一个 16 位 UTF-16 码元。常用汉字通常占一个，扩展区的某些汉字占两个。`length()` 数码元，`codePointCount` 数码点，报文限长则要按约定编码数实际字节。编译报常量太长，先看 class 文件的编码限制，运行时字符串另受内部表示和可分配内存限制。

**深入剖析**

拿订单备注 `A中𠀀` 做一次换算。最后一个字是 U+20000，写成 UTF-16 要用一对代理码元。

| 输入 | UTF-16 码元 | Unicode 码点 | UTF-8 字节 |
| --- | --- | --- | --- |
| A | 1 | 1 | 1 |
| 中 | 1 | 1 | 3 |
| 𠀀 | 2 | 1 | 4 |
| 合计 | 4 | 3 | 8 |

```java
import java.nio.charset.StandardCharsets;

class TextUnits {
    public static void main(String[] args) {
        String s = "A中𠀀";
        System.out.println(s.length() + " " + s.codePointCount(0, s.length())
                + " " + s.getBytes(StandardCharsets.UTF_8).length);
        System.out.println(s.substring(0, s.offsetByCodePoints(0, 2)));
    }
}
```

本机 OpenJDK 25 编译运行输出

```text
4 3 8
A中
```

[JVMS §4.4.7](https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-4.html#jvms-4.4.7) 给单个 `CONSTANT_Utf8_info` 留了两个字节记录**修订版 UTF-8** 的字节数，上限 65,535。这里 U+20000 编成 6 个字节。用 `+` 拆成多个字面量，编译器还可能把它们折叠回一个常量。长模板放资源文件，运行时读取。运行时 `length()` 的返回类型是 `int`，底层数组大小、编码方式和可用堆还会收紧实际容量。

**追问链**

1. **按码点截断就一定看起来完整吗？** 组合音标和连在一起的 emoji 可能含多个码点。面向用户的字数要约定字素簇规则，字节限额则按编码边界截断。
2. **GBK 和 UTF-8 怎么选？** 以对端协议为准。UTF-8 可覆盖全部 Unicode，GBK 无法表示这里的扩展字。交接时显式指定字符集，需要拒绝损坏数据时让编解码器报告错误。

---

### 01-03 包装类缓存与自动拆装箱有哪些坑？

> ★ ｜ 资深 ｜ 高频

**考察意图**：是否踩过拆箱空指针、缓存比较这类线上问题。

**30 秒版回答**

- `Integer.valueOf` 至少缓存 -128 到 127，所以 `Integer a = 127, b = 127; a == b` 为 true。128 超出保证范围，结果取决于实际缓存上限。HotSpot 可用 `-XX:AutoBoxCacheMax=N` 调大上限。在 OpenJDK 25 中，Long、Short、Byte 缓存 -128 到 127，Character 缓存 0 到 127，Float 和 Double 的 `valueOf` 不复用实例。
- **比较同类型包装对象的值**用 `equals`，可能为空时用 `Objects.equals`。两个引用用 `==` 比较身份，和基本数值比较时还要考虑拆箱。
- 拆箱时如果对象为 null，会抛 NullPointerException。最隐蔽的是**三元运算符**和**算术运算**触发的自动拆箱。

**深入剖析**

三个真实的线上坑（均已实测）：

```java
Map<String, Integer> map = new HashMap<>();
boolean flag = true;

// 坑 1：三元运算符的两个分支一个是 Integer、一个是 int，结果类型按 int 处理，
//        于是 map.get("k") 的返回值被自动拆箱，为 null 时抛 NPE
Integer r = flag ? map.get("k") : 0;

// 坑 2：key 类型是 Long，用 int 字面量去查，1 被装箱成 Integer，永远查不到
Map<Long, String> users = new HashMap<>();
users.put(1L, "one");
users.get(1);          // 返回 null

// 坑 3：数据库字段可能为 null，映射成 Integer 后直接参与运算
Integer score = order.getScore();
int total = score + 10;   // score 为 null 时 NPE
```

坑 1 要先确定空值语义。允许保留 null 时，两个分支都用包装类型，写成 `flag ? map.get("k") : Integer.valueOf(0)`。若缺键和显式 null 都应当作 0，在 JDK 9 及以上可写 `flag ? Objects.requireNonNullElse(map.get("k"), 0) : 0`。本机 JDK 15、21、25 实测，缺键时 [getOrDefault](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Map.html#getOrDefault(java.lang.Object,V)) 返回默认值，调用 `map.put("k", null)` 后再取仍返回 null，直接拆箱依旧会失败。

JDK 14 引入更详细的空指针异常信息，[JDK 15 起](https://www.oracle.com/java/technologies/javase/15-relnote-issues.html)默认启用 `ShowCodeDetailsInExceptionMessages`。上述坑 1 在本机触发的异常信息如下。

```text
Cannot invoke "java.lang.Integer.intValue()" because the return value of "java.util.Map.get(Object)" is null
```

这里源码没有显式调用 `intValue()`，是编译器为拆箱插入了调用。若有人直接写 `map.get("k").intValue()`，也会得到同样的异常信息。要结合出错行判断调用从何而来。

**追问链**

1. **POJO 的字段用基本类型还是包装类型？**
   与数据库、RPC 对接时，若未填写和 0 有不同含义，DTO、PO 可以用包装类型保留空值。绑定到基本类型时，缺失可能留下零值，显式 null 也可能直接报错，要核对绑定规则。局部变量和计算过程用基本类型，避免装箱开销。
2. **`new Integer(1)` 还能用吗？**
   `Integer(int)` 构造器从 JDK 9 起已弃用，JDK 16 起被标记为待移除。新代码用 `Integer.valueOf`。

   读旧代码时，设 `Integer a = new Integer(1), b = Integer.valueOf(1), c = 1`。本机 JDK 15、21、25 实测，`a.equals(b)` 为 true，`a == b` 为 false，因为构造器创建了新对象。`b == c` 为 true，二者复用缓存。`a == 1` 也为 true，这次先把 a 拆成了 int。

**追问　既然要装箱，包装类解决了什么问题？**

`List<Integer>` 能复用面向引用类型的集合 API，包装类型还能表达缺失值。字段缺失时原始类型可能保留零值，具体要看映射器，Java 对 `null` 直接拆箱会抛异常。高频数值计算优先用原始数组或 `IntStream`，避免把包装对象的分配成本带进热路径。

**追问　RPC 的成功标志用 boolean 还是 Boolean？**

先看协议能否区分未传、显式为空和 false。若字段必填，在反序列化边界校验存在性，进入业务后可用基本类型。若老版本没有这个字段，缺失不能等同于失败，就保留可空状态或显式的未知枚举。包装类型可以表示 null，但能否区分缺失与显式空值，还要看协议及绑定器。对可能为空的包装值直接拆箱会抛异常。

**追问　把两个 1000 自动装箱后用 == 比较，一定是 false 吗？**

本机 OpenJDK 25 用 `-XX:AutoBoxCacheMax=127` 和 `=1000` 各跑一次。两次分别装箱字面量 100 后比较都为 true，1000 那组从 false 变成 true，`equals` 两次都为 true。[JLS 5.1.7](https://docs.oracle.com/javase/specs/jls/se25/html/jls-5.html#jls-5.1.7) 对一定范围内的整型常量表达式装箱有身份保证，范围外不能依赖对象身份。泛型集合需要引用类型，业务比较数值时也要统一包装类型。

**追问　DTO 里有个 Boolean isSuccess，为什么对方读不到 success？**

先看生成的访问器。本机 OpenJDK 25 用 `Introspector` 分别检查四个只有一个取值方法的类。`boolean isSuccess()` 和 `Boolean getSuccess()` 都对应可读属性 `success`。`Boolean getIsSuccess()` 对应 `isSuccess`，而 `Boolean isSuccess()` 没有被识别为可读属性。JSON 框架还可能按字段或注解取名。对外协议固定键名，拿真实报文做新旧客户端的双向测试。

再看值。假设未初始化的实例字段 `long limit` 在绑定时被跳过，它保留默认值 0。若 0 表示禁止使用，而缺失表示沿用原额度，直接更新就可能误停服务。把缺失、显式 null、0 和正数分别作为用例，按协议校验后再更新。

---

### 01-27 为什么取绝对值后分片下标还是负数？

> ★ ｜ 资深

**考察意图**　能否从一个极端输入解释偶发的数组越界，并判断修复会不会挪动历史数据。

**30 秒版回答**

`int` 的最小值是 −2³¹，最大值是 2³¹−1，正数一侧少一个位置。`Math.abs(Integer.MIN_VALUE)` 保留原值，Java 的余数也可能为负。新设计里用正数作分片数，再用 `Math.floorMod(hash, n)` 得到从 0 到 n−1 的下标。老系统先核对路由兼容性。

**深入剖析**

假设有 7 个分片，在纸上先挑三个输入，再跑程序验证。

```java
class ShardIndex {
    public static void main(String[] args) {
        for (int h : new int[]{-1, Integer.MIN_VALUE, 8}) {
            System.out.println(h + " " + Math.abs(h) % 7 + " " + Math.floorMod(h, 7));
        }
    }
}
```

本机 OpenJDK 25 编译运行输出

```text
-1 1 6
-2147483648 -2 5
8 1 1
```

第二列沿用旧算法，第三列为新算法。`-1` 的旧结果为 1，新结果为 6。只替换写入端会让同一个用户在新旧服务上命中不同分片。

**追问链**

1. **只想知道绝对值溢出了怎么办？** JDK 15 起有 `Math.absExact`，最小值会抛 `ArithmeticException`。处理 int 也可先转 long 再取绝对值，反过来已经晚了。
2. **老数据怎么兼容？** 先把历史路由做成回归样本。若仅修越界，保留其余输入的旧规则，并约定最小值走哪个分片。若要统一换算法，读写双方必须识别路由版本并安排迁移。

---

### 01-32 while (true) 和 for (;;) 哪个更快？忙等可以用空循环吗？

> ★ ｜ 资深

**考察意图**　能否用编译产物验证推断，并看出真正影响 CPU 和可见性的条件。

**30 秒版回答**

这两种空循环在本机 javac 25 下生成同一条跳转指令。循环体里的等待方式才值得关注。用普通布尔字段跨线程控制退出可能看不到更新，改成 volatile 能解决可见性，却仍然可能占满一个核。

**深入剖析**

本机把 `static void a() { while (true) {} }` 和 `static void b() { for (;;) {} }` 编译在同一类中。`javap -c` 显示两个方法的 Code 都只有 `0: goto 0`。这只能证明此次编译结果相同，不能用它推算某个线上循环的 CPU 时间。

工作线程等任务到达，优先阻塞在 `BlockingQueue.take()`。需要限时检查退出条件时用带超时的 `poll`，并约定谁发中断、由谁清理资源。

**追问链**

1. **Thread.onSpinWait 能让修改可见吗？** 它只是给运行时的自旋提示。可见性和原子性仍依赖 volatile、锁或原子类。
2. **空队列也一直轮询怎么办？** 先量空轮询率和线程 CPU 时间。只在等待时间有上界且已验证收益时采用短暂自旋，超出预算切换到阻塞等待。

---

### 01-04 Java 是值传递还是引用传递？

> ★ ｜ 资深 ｜ 中频

**考察意图**：是否理解"引用本身也是一个值"。

**30 秒版回答**

- Java **只有值传递**。基本类型传的是值的副本；引用类型传的是**引用的副本**（对象地址的拷贝）。
- 所以在方法里通过引用修改对象的字段，调用方能看到；但在方法里让参数指向一个新对象，调用方的变量不受影响。

**深入剖析**

```mermaid
flowchart LR
    subgraph CALLER["调用方栈帧"]
        U["user 变量<br/>保存地址 0x100"]
    end
    subgraph CALLEE["被调用方法栈帧"]
        P["参数 u<br/>拷贝得到地址 0x100"]
    end
    subgraph HEAP["堆"]
        O1["User 对象 @0x100<br/>name = 改名后"]
        O2["User 对象 @0x200<br/>方法内 new 出来的"]
    end
    U --> O1
    P -->|"u.setName(...)：调用方可见"| O1
    P -.->|"u = new User()：只改了副本"| O2
```

```java
void rename(User u) {
    u.setName("new");     // 修改的是同一个对象，调用方可见
    u = new User();       // 只是让副本指向新对象，调用方的 user 仍指向原对象
    u.setName("other");   // 改的是新对象，调用方看不到
}
```

**追问链**

1. **那 String 作为参数传进去，为什么改不了？**
   String 不可变，方法里所谓的"修改"其实是让参数副本指向一个新的 String，原理和上面的 `u = new User()` 一样。

---

### 01-05 深拷贝与浅拷贝；为什么不推荐 clone？

> ★ ｜ 资深 ｜ 中频

**考察意图**：是否了解 Cloneable 的设计缺陷，能否给出工程上更好的替代方案。

**30 秒版回答**

- 浅拷贝：新对象的引用类型字段与原对象指向同一个子对象。深拷贝：子对象也递归复制一份。
- `Object.clone()` 是浅拷贝，而且设计上有缺陷，《Effective Java》明确建议不要用：
  - Cloneable 是一个没有任何方法的标记接口，却改变了父类 `clone()` 的行为；
  - `clone()` 是 protected 的，返回 Object，需要强转；
  - 不调用构造函数创建对象，构造函数里的校验和初始化逻辑被绕过；
  - 与 final 字段冲突，深拷贝时无法给 final 字段重新赋值。
- 替代方案：拷贝构造函数或静态工厂（`new Order(other)`）；不可变对象根本不需要拷贝；DTO 之间的转换用 MapStruct（编译期生成代码，没有反射开销）。

**追问链**

1. **用序列化做深拷贝可以吗？**
   可以，但慢，而且要求整个对象图都可序列化。只适合偶尔使用的场景，不要放在高频路径上。
2. **`BeanUtils.copyProperties` 有什么坑？**
   它是浅拷贝，基于反射有性能开销。更麻烦的是**两个同名工具类的行为不一样**（实测 Spring 7.0.6 与 Commons BeanUtils 1.9.4）：

   | 场景 | Spring `BeanUtils` | Apache Commons `BeanUtils` |
   | --- | --- | --- |
   | 参数顺序 | `(源, 目标)` | `(目标, 源)`，混用时容易写反 |
   | `String "100"` → `Integer` | **静默跳过**，目标保持原值 | 自动转换成 100 |
   | `List<String>` → `List<Integer>` | 跳过（5.3 起会比较泛型） | **直接塞进去**，取元素时才抛 `ClassCastException` |
   | 值为 null 的 `Integer` → `int` | 抛 `FatalBeanException` | 抛 `IllegalArgumentException` |

   最危险的是前面几种不报错的：Spring 会悄悄丢字段，Commons 会造成堆污染。MapStruct 在编译期就能发现类型对不上，这是推荐它的主要理由，性能反而是其次。

**追问　改完订单，为什么审计快照里的数量也从 2 变成了 5？**

本机用 Spring 7.0.6 的 `BeanUtils.copyProperties(source, snapshot)` 复制订单。两个对象的 `items` 都是普通读写属性，复制后指向同一个列表。把源订单第一项的数量从 2 改成 5，快照也读到 5。即使事先用 `List.copyOf` 固定了列表内容，其中的可变明细仍是同一对象。

审计只需商品编号和当时数量，就在修改前逐项提取这两个值，构造不可变明细并保存独立列表。回归时既修改原明细，又向原列表增删元素，断言快照中的数量和条目仍保持原样。

---

### 01-06 Object 有哪些方法？finalize 为什么被废弃？

> ★★ ｜ 资深 ｜ 中频

**考察意图**：基础是否完整，是否了解资源回收的现代做法。

**30 秒版回答**

- Object 的方法：`equals`、`hashCode`、`toString`、`getClass`、`clone`、`wait`（三个重载）、`notify`、`notifyAll`、`finalize`。
- `finalize` 从 JDK 9 起废弃，JDK 18 起被标记为待移除（JEP 421，实测注解为 `@Deprecated(forRemoval=true, since="9")`）。原因：
  - **执行时间不确定**：要等 GC 发现对象不可达，再由 Finalizer 线程执行，可能很久以后才执行，甚至不执行；
  - **拖慢 GC**：有 finalize 方法的对象至少要经历两次 GC 才能回收；
  - **可能复活对象**：在 finalize 里把 this 赋给静态变量，对象就"复活"了；
  - **Finalizer 线程只有一个**：某个 finalize 执行很慢或者卡住，后面所有待回收对象都会堆积，最终 OOM。
- 替代方案：显式关闭资源，优先使用 try-with-resources；作为兜底的安全网，用 `java.lang.ref.Cleaner`（JDK 9）。

**深入剖析**

```java
public final class NativeBuffer implements AutoCloseable {
    private static final Cleaner CLEANER = Cleaner.create();

    private final Cleaner.Cleanable cleanable;

    public NativeBuffer(long size) {
        long address = allocate(size);
        // 注意：清理动作不能引用 NativeBuffer 本身，否则对象永远不可达，清理永远不会触发
        this.cleanable = CLEANER.register(this, new FreeAction(address));
    }

    @Override
    public void close() {
        cleanable.clean();          // 主路径：调用方显式关闭，只会执行一次
    }

    private record FreeAction(long address) implements Runnable {
        @Override
        public void run() {
            free(address);
        }
    }

    private static long allocate(long size) { return 0L; }
    private static void free(long address) { }
}
```

**追问链**

1. **线上出现大量 `java.lang.ref.Finalizer` 对象，可能是什么原因？**
   某些类（老版本 JDK 中的 `FileInputStream`、部分第三方库）实现了 finalize，对象创建得多而 Finalizer 线程处理得慢，导致堆积。用 `jmap -histo` 看 Finalizer 数量，用 jstack 看 Finalizer 线程卡在哪里。

---

## 二、面向对象与类型系统

### 01-07 抽象类和接口怎么选？default 方法冲突如何解决？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：能否从"建模意图"而不是语法差异来回答；是否了解 JDK 8 之后接口能力的变化。

**30 秒版回答**

- 语法差异：抽象类可以有构造函数、实例字段、各种访问修饰符的方法，只能单继承；接口只能有常量，方法默认 public，JDK 8 起可以有 default 和 static 方法，JDK 9 起可以有 private 方法，一个类可以实现多个接口。
- 建模意图才是选择依据：
  - **接口表示"能做什么"**（能力、契约），如 `Comparable`、`Runnable`；
  - **抽象类表示"是什么"并提供共同的状态和骨架实现**（模板方法），如 `AbstractList`、`AbstractQueuedSynchronizer`。
- 常见组合是"接口定义契约 + 抽象类提供骨架实现"，调用方依赖接口，实现方继承骨架。
- JDK 17 的 sealed（JEP 409）让接口和抽象类都能限定"允许哪些子类型"，见 01-10。

**深入剖析**

一个类实现的多个接口有同签名的 default 方法时，按下面的规则决定用哪个：

```mermaid
flowchart TD
    A["调用 obj.method()"] --> B{"类或父类中<br/>有这个方法的实现?"}
    B -->|"是"| C["规则 1：类优先<br/>使用类中的实现"]
    B -->|"否"| D{"多个接口提供 default 实现<br/>其中一个接口继承了另一个?"}
    D -->|"是"| E["规则 2：更具体的接口优先<br/>子接口的 default 方法胜出"]
    D -->|"否，彼此无关"| F["规则 3：编译报错<br/>必须在类中重写，可用 A.super.method() 指定"]
```

```java
interface Flyable {
    default String move() { return "fly"; }
}

interface Swimmable {
    default String move() { return "swim"; }
}

class Duck implements Flyable, Swimmable {
    @Override
    public String move() {
        return Flyable.super.move() + " & " + Swimmable.super.move();   // 显式选择或组合
    }
}
```

**追问链**

1. **接口的 default 方法有什么设计目的？**
   主要为了接口演进：在不破坏已有实现类的前提下给接口加方法。`Collection.stream()`、`Iterable.forEach()` 都是这样加进来的。不要把 default 方法当作多继承来堆业务逻辑，接口里没有状态，复杂逻辑放进去很难维护。
2. **抽象类里一定要有抽象方法吗？**
   不需要。没有抽象方法的抽象类可以用来阻止直接实例化，例如只提供骨架实现、要求使用者继承后再用。

**追问　面向过程和面向对象怎么选？**

拿订单取消举例。过程式写法可以是一个函数接收订单和时间，校验后返回新状态。对象式写法由 `order.cancel(now)` 持有状态约束，应用服务协调退款和发消息。两者都可以写出清晰的代码。若多个入口反复复制同一状态判断，优先把约束收回领域对象。若只是无状态的数据转换，一个函数就够了。

---

### 01-28 重载和重写分别什么时候决定？父类引用能调用哪个实现？

> ★★ ｜ 资深

**考察意图**　能否沿着编译和运行两个阶段，判断一个真实调用点会走哪段代码。

**30 秒版回答**

先看接收者和实参的编译期类型，选出能调用的重载签名。对普通可重写的实例方法，再按接收者的运行时类型选择这个签名的实现。实参即使运行时是更具体的类型，也不会重选一遍重载。

**深入剖析**

```java
class Dispatch {
    static class Writer {
        String send(Object v) { return "base-object"; }
        String send(String v) { return "base-string"; }
    }

    static class JsonWriter extends Writer {
        @Override String send(Object v) { return "json-object"; }
    }

    public static void main(String[] args) {
        Writer writer = new JsonWriter();
        Object value = "order";
        System.out.println(writer.send(value));
        System.out.println(writer.send((String) value));
    }
}
```

本机 OpenJDK 25 编译运行输出

```text
json-object
base-string
```

第一行选中 `send(Object)`，子类重写了它。第二行显式转换让编译器选中 `send(String)`，子类继承了父类的实现。可用 `javap -c Dispatch` 对照两处 `invokevirtual` 的参数描述符。参见 [JLS §15.12](https://docs.oracle.com/javase/specs/jls/se25/html/jls-15.html#jls-15.12)。

**追问链**

1. **static 方法呢？** 同签名的静态方法发生隐藏，按编译期类型确定。字段访问也没有实例方法那样的动态分派。用类名调用静态方法能避免误读。
2. **为什么 Java 只允许继承一个类？** 这是语言的设计选择。两个有状态的父类会引入共享祖先的状态有几份、构造顺序和同名实现冲突等问题。Java 允许实现多个接口，默认方法冲突按 01-07 处理。

---

### 01-29 枚举能直接用 ordinal 存订单状态吗？版本升级后怎么读旧数据？

> ★★ ｜ 资深

**考察意图**　能否区分内存中的有限取值与跨版本保存的业务协议。

**30 秒版回答**

枚举能把状态和行为放在一起，枚举常量可以用 `==` 比较。`ordinal()` 是声明位置，往中间插一项就会改变后面所有编号。数据库和消息体应保存明确约定、发布后不复用的业务码，再做双向映射。

**深入剖析**

假设原来是 `NEW, PAID, CLOSED`，数据库中 1 表示已支付。新版在最前面加 `CREATED`，按 `values()[1]` 回读就成了未支付。这个错误可能完全没有异常，却允许订单被二次扣款。

| 边界 | 做法 |
| --- | --- |
| 进程内 | 用枚举表达允许的状态，让状态迁移方法校验前置条件 |
| 写数据库或消息 | 为 PAID 分配固定业务码，例如 `P`，启动时检查编码唯一 |
| 收到新版本未知码 | 查询可保留原码并显示未知，扣款等写操作应拒绝并告警 |

**追问链**

1. **用 name 就稳了吗？** 调整声明顺序不影响它，改名仍会破坏旧数据。Java 原生枚举序列化保存常量名，不能假设 JSON 和 ORM 也按同一种方式保存。
2. **已经存了序号怎么办？** 按写入时的版本还原旧映射。先让读端兼容新旧字段，回填并比对，切换写入后再停掉旧字段。版本信息丢失且同一个序号有多种含义时需要业务流水佐证。

**追问　服务端新增审核中，老客户端的 switch 写了 default 就够了吗？**

未必能执行到分支。本机 OpenJDK 25 中，旧枚举只有 `PENDING` 和 `PAID`，`State.valueOf("REVIEW")` 在转换时就抛出 `IllegalArgumentException`。先用旧客户端读取含新码的真实格式报文。如果协议允许扩展，先让读端接收原码并处理未知值，再让写端发新码。透传消息时也要保留原码，不能把所有未知状态回写成同一个值。

---

### 01-08 泛型的类型擦除、桥方法与通配符

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解擦除带来的限制，能否用 PECS 原则设计 API。

**30 秒版回答**

- Java 泛型是**编译期**机制：编译器做类型检查并自动插入强制转换，生成的字节码中类型参数被**擦除**为上界（没有上界时擦除为 Object）。
- 擦除带来的限制：不能 `new T()`、不能 `new T[]`、不能对一个 Object 做 `instanceof List<String>`、不能用基本类型做类型参数、静态字段不能使用类的类型参数。
- 类型信息并没有完全消失：类、字段、方法声明上的泛型信息保存在 class 文件的 Signature 属性里，可以通过反射读取。Jackson 的 `TypeReference`、Gson 的 `TypeToken` 都是利用"匿名子类的父类泛型参数"拿到完整类型。
- 通配符遵循 **PECS**（Producer Extends, Consumer Super）：只从集合里读用 `? extends T`，只往集合里写用 `? super T`。

**深入剖析**

擦除后为了保持多态，编译器会生成**桥方法**：

```java
class Node<T> {
    T data;
    void set(T data) { this.data = data; }
}

class IntNode extends Node<Integer> {
    @Override
    void set(Integer data) { super.set(data); }
}

// 擦除后 Node.set 的签名是 set(Object)，而 IntNode 只有 set(Integer)，两者不构成重写。
// 编译器在 IntNode 中自动生成桥方法：
//   void set(Object data) { set((Integer) data); }
// 所以 node.set("abc") 这种通过原始类型绕过检查的调用，会在桥方法的强转处抛 ClassCastException。
```

PECS 的标准例子是 `Collections.copy`：

```java
public static <T> void copy(List<? super T> dest, List<? extends T> src)
```

`src` 提供元素，可按 T 读取。不能随意写入一个 T，因为实际元素类型可能更窄。`dest` 能接收 T，读出时通常只能按 Object 使用。把 `List<Integer>` 复制进 `List<Number>` 时，目标还须支持替换，且已有元素数量不能少于源列表。`new ArrayList<>(3)` 只有初始容量，大小为 0，直接向它复制两个元素会抛 `IndexOutOfBoundsException`。

**追问链**

1. **`List<Object>` 和原始类型 `List` 有什么区别？**
   `List<Object>` 可以接收不同类型的对象，`List<String>` 不能赋值给它。原始类型 `List` 允许绕过元素类型约束，写入时编译器会给出未检查调用警告。
2. **为什么泛型不支持基本类型？**
   擦除后类型参数变成 Object，而基本类型不是 Object，只能装箱。这带来了装箱开销，也是 JDK 提供 `IntStream`、`OptionalInt` 等特化类型的原因。Project Valhalla 正在从根本上解决：第一步是值对象（JEP 401），以预览特性进入 JDK 28（计划 2027 年 3 月发布）；让泛型直接支持基本类型属于后续步骤。
3. **泛型方法里怎么创建 T 的实例？**
   传入 `Class<T>` 或 `Supplier<T>`，例如 `<T> T create(Supplier<T> factory)`。
4. **`instanceof` 后面真的完全不能写带参数的泛型吗？**
   JDK 16 起放宽了：只要编译器能从变量的静态类型**证明安全**，就允许写。例如变量声明为 `List<String>`，可以写 `list instanceof ArrayList<String>`（实测 `--release 11` 编译报错，`--release 16` 通过）；变量声明为 Object 时仍然报"Object 无法安全地转换为 List<String>"。运行时检查的始终只有 `ArrayList`，类型参数靠编译期推导。

**追问　K、V、E、T、? 和 Object 能互换吗？**

前四个是程序员取的类型变量名，习惯上分别表示键、值、元素和一般类型。`<T> T first(List<T> xs)` 把入参元素类型与返回类型关联起来。`List<?>` 表示元素类型未知，可以接收 `List<String>`，不能随意写入字符串。`List<Object>` 可以加入字符串，却不能接收 `List<String>`，否则就能通过它把整数塞进字符串列表。

**追问　为什么数组允许协变，泛型列表却不行？**

`Object[] a = new String[2]` 可以编译。数组在运行时知道自己的组件类型，`a[0] = 1` 当场抛 `ArrayStoreException`。普通 `ArrayList<String>` 没有同样的运行时写入检查。本机 JDK 25 通过反射调用擦除后的 `add(Object)` 写入整数成功，随后按 String 取出才抛 `ClassCastException`。泛型类的静态字段也由同一个类的各个参数化类型共享，不会按类型实参各建一份。

**追问　语法糖在哪里展开？**

看 `javap -c`。装箱常见为 `Integer.valueOf`，对 Iterable 的增强 for 使用迭代器，对数组则走下标循环。带资源的 try 会生成关闭与异常抑制路径。不能凭源码短就推断运行成本低。

---

### 01-09 record 是什么？和 Lombok 的 @Value 有什么区别？

> ★★ ｜ 资深 ｜ 中频（JDK 17 之后高频）

**考察意图**：是否在用新特性，是否理解 record 的语义定位（透明的数据载体），而不只是"少写代码"。

**30 秒版回答**

- record（JDK 16 正式，JEP 395）是**透明的、不可变的数据载体**。声明 `record Point(int x, int y)`，编译器自动生成 private final 字段、规范构造函数、同名访问方法 `x()`、`equals`、`hashCode`、`toString`。
- 限制：隐式 final，不能继承其他类（隐式继承 `java.lang.Record`），不能声明额外的实例字段，可以实现接口、可以有静态字段和方法。
- 与 Lombok `@Value` 的区别：
  - record 是语言特性，不依赖注解处理器，IDE 和编译器原生理解；
  - record 能参与**模式匹配解构**（`case Point(int x, int y)`），见 01-10；
  - record 的**反序列化一定经过规范构造函数**，构造函数里的校验不会被绕过，比普通类的 Java 序列化更安全；
  - `@Value` 更灵活（可以控制访问方法名、可以用 `@Builder`），record 的访问方法名固定，没有 getXxx 前缀。

**深入剖析**

用紧凑构造函数做参数校验和规范化：

```java
public record Money(BigDecimal amount, Currency currency) {
    public Money {
        Objects.requireNonNull(amount, "amount");
        Objects.requireNonNull(currency, "currency");
        if (amount.signum() < 0) {
            throw new IllegalArgumentException("amount must be non-negative");
        }
        // 只统一小数位，不做舍入：精度超出币种约定时抛 ArithmeticException，由调用方决定怎么舍入
        amount = amount.setScale(currency.getDefaultFractionDigits(), RoundingMode.UNNECESSARY);   // 给参数重新赋值，最终写入字段
    }

    public Money add(Money other) {
        if (!currency.equals(other.currency)) {
            throw new IllegalArgumentException("currency mismatch");
        }
        return new Money(amount.add(other.amount), currency);
    }
}
```

这几行里有两个容易被追问的细节（均已实测）：

- **为什么要统一小数位**：record 自动生成的 `equals` 会调用 `BigDecimal.equals`，而后者比较标度，`1.0` 和 `1.00` 不相等。规范化之后，`new Money(1.0, CNY)` 才等于 `new Money(1.00, CNY)`。
- **为什么用 `UNNECESSARY` 而不是 `HALF_UP`**：在值对象的构造函数里悄悄舍入，`10.005` 会变成 `10.01` 而不留任何痕迹，对账时很难查。改成抛异常（`Rounding necessary`）后，问题在产生的那一行就暴露。另外，黄金 `XAU` 这类代码的 `getDefaultFractionDigits()` 返回 -1，业务要用到时需单独约定小数位。

**追问链**

1. **record 能当 JPA 实体吗？**
   不能。JPA 实体需要无参构造函数、可变字段，并且要被代理（懒加载），这与 record 的不可变语义冲突。但从 Jakarta Persistence 3.2 起，record 可以声明为 `@Embeddable`，上面的 `Money` 就能直接嵌进订单实体。此外 record 适合做 DTO、值对象、查询投影结果、方法的多返回值。
2. **record 里的 List 字段是不可变的吗？**
   不是。record 只保证字段引用不变，List 本身仍可修改。需要在紧凑构造函数里做防御性拷贝：`items = List.copyOf(items);`。
3. **Jackson、MyBatis 支持 record 吗？**
   Jackson 2.12 起支持 record 的序列化和反序列化；MyBatis 可以通过构造函数映射（`<constructor>` 或按参数名自动映射）支持 record 作为查询结果。

---

### 01-10 sealed + record + 模式匹配能解决什么问题？

> ★★★ ｜ 架构师 ｜ 中频，区分度高

**考察意图**：是否理解这三个特性组合起来的建模能力（代数数据类型），能否说清它在领域建模中的价值。

**30 秒版回答**

- **sealed**（JDK 17，JEP 409）：限定一个类或接口的子类型只能是 `permits` 列出的几个。
- **record**：不可变的数据载体。
- **模式匹配**：`instanceof` 模式（JDK 16）、switch 模式匹配（JDK 21，JEP 441）、record 解构模式（JDK 21，JEP 440）、未命名变量 `_`（JDK 22，JEP 456）。
- 三者组合就是**代数数据类型**：用 sealed 接口表达"或"（支付结果要么成功、要么失败、要么处理中），用 record 表达"且"（成功包含流水号和金额）。switch 匹配 sealed 类型时，编译器能检查**是否覆盖了所有子类型**，新增一个子类型时，所有没处理它的 switch 都会编译失败。
- 价值：把"状态的所有可能性"交给编译器检查，取代容易遗漏的 `if-else + instanceof` 和魔法字符串状态码。

**深入剖析**

```mermaid
classDiagram
    class PayResult {
        <<sealed interface>>
    }
    class Success {
        <<record>>
        String tradeNo
        BigDecimal amount
    }
    class Failure {
        <<record>>
        String errorCode
        String message
    }
    class Pending {
        <<record>>
        Instant retryAt
    }
    PayResult <|.. Success
    PayResult <|.. Failure
    PayResult <|.. Pending
```

```java
public sealed interface PayResult permits PayResult.Success, PayResult.Failure, PayResult.Pending {
    record Success(String tradeNo, BigDecimal amount) implements PayResult { }
    record Failure(String errorCode, String message) implements PayResult { }
    record Pending(Instant retryAt) implements PayResult { }
}

public String handle(PayResult result) {
    // 穷尽性检查：不需要 default 分支；以后新增子类型时，这里会编译失败，提醒补上处理逻辑
    return switch (result) {
        case PayResult.Success(String tradeNo, BigDecimal amount) when amount.signum() == 0 -> "zero-amount:" + tradeNo;
        case PayResult.Success(String tradeNo, var amount) -> "paid:" + tradeNo;
        case PayResult.Failure(String code, String ignored) -> "failed:" + code;
        case PayResult.Pending(Instant retryAt) -> "retry at " + retryAt;
    };
}
```

实现上，对 sealed 类型的 switch 会被编译成 `invokedynamic typeSwitch`，由 `SwitchBootstraps` 在运行时生成匹配逻辑（已核对 javap 输出）。

**追问链**

1. **switch 模式匹配和访问者模式比有什么优势？**
   访问者模式为了在不修改类的前提下增加操作，要写一套 accept / visit 的双分派样板代码。sealed + switch 同样能保证穷尽性，代码量少得多，操作逻辑也集中在一处。
2. **`case` 的顺序有要求吗？**
   有。更具体的模式必须写在更宽泛的模式前面（带 `when` 守卫的写在不带的前面），否则编译器会报"被支配"（dominated）错误。
3. **sealed 的子类有什么要求？**
   必须在同一个模块中（未使用模块时在同一个包中），并且必须声明为 `final`、`sealed` 或 `non-sealed` 之一。
4. **二方包里的 sealed 接口新增了子类型，调用方没有重新编译会怎样？**
   穷尽性检查只在编译时生效。旧的 class 遇到不认识的子类型时，运行时抛 `java.lang.MatchException`（JDK 21 实测，异常没有任何文字说明）。所以对外发布的 SDK 给 sealed 类型加子类型是**破坏性变更**，要升主版本并要求调用方重新编译，见 01-25。跨服务的消息和接口返回值更不能依赖穷尽性，反序列化时要能处理"未知类型"。

**架构师加分点**

在 DDD 中，状态机、领域事件、命令结果都非常适合用 sealed + record 建模。它让非法状态在类型层面就无法表达（make illegal states unrepresentable），比在运行时做状态校验更早发现问题。

---

### 01-23 类和对象的初始化顺序是怎样的？构造器里为什么不能调用可重写的方法？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：笔试常考输出顺序，面试更想听你讲出"编译器把这些代码放进了哪个方法"，以及这个顺序在实际项目里会造成什么 bug。

**30 秒版回答**

- **类初始化（每个类只做一次）**：父类的静态字段赋值和静态代码块 → 子类的静态字段赋值和静态代码块。同一个类里按**源码书写顺序**执行。
- **对象实例化（每次 new 都做）**：父类的实例字段赋值和实例代码块 → 父类构造器 → 子类的实例字段赋值和实例代码块 → 子类构造器。
- 从字节码看更好记：静态部分被编译进 `<clinit>` 方法；实例字段赋值和实例代码块被编译器**拷贝到每个调用 `super(...)` 的构造器里，位置紧跟在 `super(...)` 之后**。所以"先父后子"其实只是"构造器第一句是 `super()`"的结果。以 `this(...)` 开头的构造器不会拷贝这段代码，否则实例代码块就要执行两遍（实测只执行一次）。
- 由此产生两个坑：
  1. 父类构造器里调用了被子类重写的方法，这个方法运行时子类字段还没赋值，读到的是默认值（null、0）；
  2. 静态字段按书写顺序初始化，写在前面的静态字段用到写在后面的，读到的是默认值。
- JDK 25 起正式支持在 `super(...)` 之前写语句（灵活构造器体，JEP 513），可以先校验参数、先给本类字段赋值，再调用父类构造器。

**深入剖析**

```mermaid
flowchart TD
    A["第一次使用 Child 类"] --> B["父类 clinit<br/>静态字段赋值 + 静态代码块"]
    B --> C["子类 clinit<br/>静态字段赋值 + 静态代码块"]
    C --> D["new Child()：分配内存<br/>所有实例字段先置为默认值"]
    D --> E["子类构造器的第一句 super()"]
    E --> F["父类实例字段赋值 + 实例代码块"]
    F --> G["父类构造器的方法体"]
    G --> H["回到子类<br/>子类实例字段赋值 + 实例代码块"]
    H --> I["子类构造器的方法体"]
```

下面的代码在本机 JDK 25 上运行过，输出原样贴出：

```java
public class InitOrderDemo {
    static class Parent {
        static String ps = log("1. 父类静态字段");
        static { log("2. 父类静态代码块"); }
        String pf = log("5. 父类实例字段");
        { log("6. 父类实例代码块"); }
        Parent() {
            log("7. 父类构造器");
            show(); // 构造器里调用了可被重写的方法
        }
        void show() { log("父类 show"); }
    }

    static class Child extends Parent {
        static String cs = log("3. 子类静态字段");
        static { log("4. 子类静态代码块"); }
        private String name = log("8. 子类实例字段");
        { log("9. 子类实例代码块"); }
        Child() { log("10. 子类构造器"); }
        @Override
        void show() { log("   子类 show 被父类构造器调用，此时 name=" + name); }
    }

    static String log(String s) { System.out.println(s); return s; }

    public static void main(String[] args) {
        new Child();
        System.out.println("---- 第二次 new，静态部分不再执行 ----");
        new Child();
    }
}
```

```text
1. 父类静态字段
2. 父类静态代码块
3. 子类静态字段
4. 子类静态代码块
5. 父类实例字段
6. 父类实例代码块
7. 父类构造器
   子类 show 被父类构造器调用，此时 name=null
8. 子类实例字段
9. 子类实例代码块
10. 子类构造器
---- 第二次 new，静态部分不再执行 ----
5. 父类实例字段
6. 父类实例代码块
7. 父类构造器
   子类 show 被父类构造器调用，此时 name=null
8. 子类实例字段
9. 子类实例代码块
10. 子类构造器
```

第 7 步之后的那一行是重点：父类构造器调用 `show()`，按多态分派执行的是子类的版本，但子类的 `name` 要到第 8 步才赋值，所以打印出 `null`。

**追问链**

1. **静态字段的书写顺序会造成什么问题？**
   最典型的是"单例实例写在其他静态字段前面"。下面的代码实测输出 `snapshotTimeout=0, snapshotRetry=3`：

   ```java
   static class Config {
       private static final Config INSTANCE = new Config(); // 先执行
       private static int timeout = 30;                      // 后执行
       private static final int RETRY = 3;                   // 编译期常量
       private final int snapshotTimeout;
       private final int snapshotRetry;
       private Config() {
           snapshotTimeout = timeout; // 此时 timeout 还是默认值 0
           snapshotRetry = RETRY;     // 常量已经在编译时内联，值是 3
       }
   }
   ```

   `timeout` 读到 0，是因为构造器执行时那一行赋值语句还没轮到。`RETRY` 是 `static final` 的编译期常量，编译时就被内联进了使用它的地方，不受顺序影响。类加载各阶段做了什么见[《04 JVM》](04-JVM.md)04-04。
2. **把子类字段声明成 final，父类构造器里还会读到默认值吗？**
   会。`final` 只保证"构造结束后不再变"，不保证"构造过程中别人看不到默认值"。唯一的例外是用常量表达式初始化的 final 字段（如 `final String name = "x"`），它是常量变量，读取处会被编译器直接替换成字面量。
3. **JDK 25 的灵活构造器体怎么解决这个问题？**
   它允许在 `super(...)` 之前写不引用 `this` 的语句，以及给**本类字段赋值**的语句。实测（JDK 25）下面的代码打印 `父类构造器调用子类 show，此时 name=order-service`；同一份代码在 JDK 24 上编译报错，提示这是预览功能：

   ```java
   static class Child extends Parent {
       private final String name;
       Child(String name) {
           if (name == null || name.isBlank()) {
               throw new IllegalArgumentException("name is blank"); // super() 之前先校验
           }
           this.name = name;   // super() 之前给本类字段赋值
           super();
       }
       @Override
       void show() { System.out.println("父类构造器调用子类 show，此时 name=" + name); }
   }
   ```

**生产实践 / 踩坑**

- **模板基类在构造器里调用 `init()` 钩子**：子类重写 `init()` 并使用自己的字段，结果全是 null。做法是把初始化钩子从构造器里拿出来，改成显式的初始化方法，或者由框架的生命周期回调触发（Spring 的 `@PostConstruct`、`InitializingBean`）。
- **Spring Bean 在构造器里使用 `@Autowired` 字段**：字段注入发生在构造器执行之后，构造器里读到的是 null。改用构造器注入，见[《05 Spring》](../02-框架与容器/05-Spring.md)05-06。
- **静态代码块里做重操作**：读配置、连数据库、加载大文件都不应该放在静态初始化里。它失败一次，这个类就永远不可用（之后都是 `NoClassDefFoundError`），而且会拖慢第一次请求。

---

### 01-30 一个类没有无参构造器，还能被框架创建吗？

> ★★ ｜ 资深

**考察意图**　能否定位对象创建究竟依赖哪条路径，避免给所有领域对象加一个可产生非法状态的入口。

**30 秒版回答**

要看谁在创建。源码里的 `new` 和反射都能调用有参构造器。普通类没声明任何构造器时，编译器才会补默认构造器。框架如果按无参构造再填字段，缺少这个入口就会失败。若能指定构造参数，优先让对象在创建时满足约束。

**深入剖析**

| 路径 | 构造器会怎样执行 |
| --- | --- |
| `new Order(id)`、`getDeclaredConstructor(String.class).newInstance(id)` | 都执行对应构造器，反射还要通过访问检查 |
| 一个普通类新增 `Order(String id)` | 原先隐式提供的无参构造器消失，旧二进制调用方见 01-25 |
| `Object.clone()` 的字段复制 | 不重新执行对象构造器，引用字段默认共享，见 01-05 |
| 普通 `Serializable` 类反序列化 | 调用首个不可序列化父类的可访问无参构造器，详见 01-19 |

工厂方法是对创建策略的封装，还可能返回已有实例。排查时先查根异常里的完整构造器签名。`NoSuchMethodException`、`IllegalAccessException` 和构造器内部抛错分别指向签名、权限和业务逻辑。

**追问链**

1. **子类不写 super 会怎样？** 普通构造器没有显式委托时隐式调用 `super()`，父类只有有参构造器就要显式传参。
2. **record 有什么区别？** 常规入口是规范构造器。原生反序列化 record 时也会调用规范构造器，不能套用普通 Serializable 的结论。

---

### 01-24 内部类有哪几种？非静态内部类为什么容易造成内存泄漏？

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否知道内部类在字节码层面多了什么，能否解释"匿名类把外部对象拖住不放"这类泄漏，以及新版本 javac 的变化。

**30 秒版回答**

- 四种：**成员内部类**（非静态）、**静态嵌套类**、**局部类**（定义在方法里）、**匿名类**。
- 非静态的内部类（成员内部类、局部类、匿名类）实例化时，编译器会生成一个隐藏字段 `this$0` 指向外部类实例，并在构造器里多加一个参数来接收它。所以内部类对象**活多久，外部对象就得陪着活多久**。
- 泄漏的场景都是"内部类对象被长寿命的东西引用"：提交给线程池的匿名 `Runnable`、注册到全局监听器列表的匿名监听器、放进静态集合的回调。
- **JDK 18 起 javac 做了优化**：内部类里没有用到外部实例时，不再生成 `this$0`（实测见下表）。但可序列化的内部类仍然保留，为的是不破坏序列化兼容性。
- 实践规则不变：**内部类不需要访问外部实例时，一律声明成 static**。Lambda 不是内部类，不使用 `this` 的 Lambda 不持有外部实例。

**深入剖析**

用反射列出各种写法生成的类里到底有哪些字段，同一份代码分别在 JDK 17 和 JDK 25 上运行（实测）：

| 写法 | JDK 17 | JDK 25 |
| --- | --- | --- |
| 成员内部类，方法里用到了外部字段 | `this$0` | `this$0` |
| 成员内部类，没有用到外部实例 | `this$0` | 无 |
| 静态嵌套类 | 无 | 无 |
| 匿名类，没有用到外部实例 | `this$0` | 无 |
| 匿名类，没有用到外部实例，但实现了 `Serializable` | `this$0` | `this$0` |
| Lambda，不捕获任何东西 | 无 | 无 |
| Lambda，用到了外部字段 | `arg$1`（外部实例） | `arg$1`（外部实例） |

泄漏的引用链长这样：

```mermaid
flowchart TD
    A["线程池（应用存活期间一直存在）"] --> B["工作队列 / 定时任务队列"]
    B --> C["匿名 Runnable 实例"]
    C -->|"隐藏字段 this$0"| D["外部类实例<br/>例如一个请求级的 Service 或页面对象"]
    D --> E["外部实例引用的大对象<br/>缓存、字节数组、查询结果"]
```

倒数第二行最容易被忽略：`new HashMap<>() {{ put("a", 1); }}` 这种"双括号初始化"会创建 `HashMap` 的匿名子类，而 `HashMap` 是可序列化的，所以即使在 JDK 25 上它也带着 `this$0`（实测）。把这样的 Map 返回给调用方或放进缓存，外部对象就被一起拖住了。

**追问链**

1. **内部类里用到的局部变量为什么必须是 effectively final？**
   内部类和 Lambda 捕获的是局部变量**值的拷贝**：局部变量在栈上，方法返回就没了，而内部类对象可能还活着。如果允许任何一方修改，两份拷贝就会不一致。所以语言层面直接规定只能捕获不再变化的变量。确实需要修改时，用 `AtomicInteger` 或长度为 1 的数组，这时被捕获的是不变的引用。
2. **内部类是怎么访问外部类 private 成员的？**
   - JDK 11 之前：编译器在外部类里生成 `access$000` 这样的包级桥方法，内部类调用它；
   - JDK 11 起：引入"嵌套伙伴"（nestmate，JEP 181），class 文件里记录了哪些类属于同一个嵌套组，JVM 直接允许组内互相访问 private 成员，不再生成桥方法。反射访问同一嵌套组的 private 成员也不再需要 `setAccessible`。
3. **怎么确认线上的泄漏是内部类造成的？**
   堆转储里看占用最大的对象的引用链（MAT 的 Path to GC Roots），链上出现 `this$0` 或者 `Xxx$1`、`Xxx$$Lambda` 这样的类名，就是内部类或 Lambda 把外部对象拖住了。排查步骤见[《33 线上问题排查》](../07-工程实践与稳定性/33-线上问题排查.md)33-07。

**生产实践 / 踩坑**

- **在请求级对象里创建匿名任务，提交给定时线程池**：任务周期执行，永远不会被回收，每个请求泄漏一个对象。把任务改成静态嵌套类或独立的类，需要的数据通过构造器传进去。
- **`ThreadLocal.withInitial` 或者 `new ThreadLocal<>() { initialValue() }` 写在实例方法里**，初始化逻辑又用到了外部字段：ThreadLocal 往往是静态的、长寿命的，外部实例跟着泄漏。
- **不要靠 JDK 18 的优化来保证不泄漏**：代码稍微一改（比如加了一行日志用到外部字段），`this$0` 就回来了，而且没有任何编译提示。明确声明 `static` 才是可靠的做法。

---

## 三、异常

### 01-11 异常体系与异常处理的最佳实践

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否有清晰的异常设计原则，是否踩过 finally、异常栈丢失等坑。

**30 秒版回答**

- 体系：`Throwable` 下分 `Error`（JVM 层面的严重问题，如 OOM、StackOverflowError，一般不捕获）和 `Exception`。`Exception` 又分**受检异常**（编译器强制处理，如 IOException）和**非受检异常**（`RuntimeException` 及其子类）。
- 设计原则：
  - 业务异常用非受检异常，配合统一的错误码和全局异常处理器；
  - 不要吞异常，要么处理，要么带上原始异常（cause）往上抛；
  - 不要用异常控制正常流程；
  - 只在能处理的那一层捕获，其他层直接抛出。
- 三个经典的坑：
  - **finally 中 return 会吞掉异常**，也会覆盖 try 中的返回值；
  - try-with-resources 中，close 抛出的异常会作为**被抑制异常**（suppressed）挂在主异常上，打印日志时要能看到；
  - **热点代码中反复抛出的 NPE 等异常会丢失堆栈**（`OmitStackTraceInFastThrow` 默认开启，已核对）。

**深入剖析**

```mermaid
flowchart TB
    T["Throwable"] --> E["Error<br/>OutOfMemoryError · StackOverflowError<br/>一般不捕获"]
    T --> X["Exception"]
    X --> C["受检异常<br/>IOException · SQLException<br/>编译器强制处理"]
    X --> R["RuntimeException<br/>非受检异常"]
    R --> R1["NullPointerException · IllegalArgumentException<br/>IllegalStateException"]
    R --> R2["业务异常 BizException<br/>携带错误码"]
```

**坑 1：finally 中的 return**

```java
int bad() {
    try {
        throw new IllegalStateException("real error");
    } finally {
        return -1;    // 异常被吞掉，调用方拿到 -1，日志里什么都没有
    }
}
```

`javac -Xlint:finally` 会对这种写法给出警告。

**坑 2：线上日志只有一行 `java.lang.NullPointerException`，没有堆栈**

C2 编译器对频繁抛出的隐式异常（NPE、数组越界、类型转换异常、算术异常）做了优化：抛出足够多次之后，直接复用一个预先分配好的、没有堆栈的异常对象。所以日志后期只剩一行异常名。处理方式：

- 往前翻日志，找到最早出现的那几次，那时还有完整堆栈；
- 排查期间加 `-XX:-OmitStackTraceInFastThrow` 关闭这项优化。

**坑 3：异常的性能**

创建异常的主要开销在 `fillInStackTrace()` 抓取调用栈。高频、只用于流程控制的业务异常可以关掉栈抓取：

```java
public class BizException extends RuntimeException {
    private final String errorCode;

    public BizException(String errorCode, String message) {
        this(errorCode, message, null);
    }

    /** 由其他异常转换而来时必须传入 cause，否则根因丢失 */
    public BizException(String errorCode, String message, Throwable cause) {
        // 第三个参数 enableSuppression 保持 true；第四个参数 writableStackTrace = false：不抓取调用栈，大幅降低创建成本
        super(message, cause, true, false);
        this.errorCode = errorCode;
    }

    public String getErrorCode() {
        return errorCode;
    }
}
```

两个布尔参数不要顺手都写成 false：`enableSuppression = false` 时，try-with-resources 关闭资源抛出的异常会被直接丢弃，`getSuppressed()` 拿到的是空数组（实测）。

代价是出问题时没有堆栈可看，所以只适合语义明确的业务校验失败，不要用在系统异常上。cause 自己的堆栈不受影响，仍然会打印出来。

**追问链**

1. **受检异常是不是设计失误？**
   有争议。它的初衷是强制调用方考虑失败情况，但在 Lambda 和 Stream 中很难使用，层层声明 throws 也导致大量"捕获后包装成 RuntimeException"的样板代码。Spring、Kotlin 等都倾向于非受检异常。较为公认的做法是：调用方能合理恢复的情况用受检异常，编程错误和不可恢复的情况用非受检异常。
2. **`catch (Exception e)` 之后 `throw new BizException("xx")` 有什么问题？**
   丢掉了原始异常，排查时找不到根因。必须把 e 作为 cause 传进去。

**代码审查　先看能不能编译，再推演 finally。**

- `catch (Exception e)` 后接 `catch (RuntimeException e)`，后者不可达。先处理具体类型，再到确实能处理的父类型。路径字面量里的反斜杠还可能形成非法转义，优先用 `Path.of` 组织路径。
- 读文件用 try-with-resources，保证读取中途失败也能关闭。空 catch 或仅打印栈后返回成功会让调用方误判。补上文件标识等必要上下文，保留 cause。
- try 正常 return A 或 catch 返回 B 时，若 finally 总是 return C，结果都是 C。finally 抛出异常也会替代之前的返回或异常。若进程被强制结束，或始终没离开 try，不能指望 finally 做完清理。详见 [JLS §14.20.2](https://docs.oracle.com/javase/specs/jls/se25/html/jls-14.html#jls-14.20.2)。
- `final` 约束变量赋值、方法重写或类继承，`finally` 是控制流，`finalize()` 是旧的终结机制，见 01-06。

---

## 四、反射、代理、注解与 SPI

### 01-12 反射的原理与性能，JDK 18 之后有什么变化？

> ★★★ ｜ 资深 ｜ 中频

**考察意图**：是否了解反射调用的实现机制，以及 JDK 9 模块化之后对反射的限制。

**30 秒版回答**

- 反射通过 `Class` 对象拿到类的元数据（字段、方法、构造函数），在运行时访问或调用它们，是 Spring、MyBatis、Jackson 等框架的基础。
- 反射调用的实现经历了两个阶段：
  - **JDK 8 ~ 17**：`Method.invoke` 前 15 次走 native 实现（`NativeMethodAccessorImpl`），超过阈值后用字节码生成一个专门的访问器类（`GeneratedMethodAccessorN`），这个过程叫 inflation（膨胀）。
  - **JDK 18 起**（JEP 416）：核心反射改为基于 MethodHandle 实现。实测 JDK 25 中 `Method.invoke` 的下一层是 `jdk.internal.reflect.DirectMethodHandleAccessor`。
- 反射慢在哪里：参数装箱和数组包装、访问权限检查、难以被 JIT 内联。热点路径上应缓存 `Method` 对象并调用 `setAccessible(true)`，或者改用 `static final MethodHandle`。
- **强封装**：JDK 16 起默认禁止反射访问 JDK 内部的非公开成员（JEP 396），JDK 17 移除了 `--illegal-access` 开关（JEP 403）。访问时会抛 `InaccessibleObjectException`，只能通过 `--add-opens` 显式开放。

**深入剖析**

```mermaid
flowchart TB
    subgraph OLD["JDK 8 ~ 17"]
        direction LR
        A1["Method.invoke"] --> A2["DelegatingMethodAccessorImpl"]
        A2 -->|"前 15 次"| A3["NativeMethodAccessorImpl<br/>JNI 调用"]
        A2 -->|"超过阈值"| A4["GeneratedMethodAccessorN<br/>运行时生成的字节码"]
    end
    subgraph NEW["JDK 18+"]
        direction LR
        B1["Method.invoke"] --> B2["DirectMethodHandleAccessor"]
        B2 --> B3["MethodHandle<br/>可被 JIT 优化"]
    end
    A1 -.->|"JDK 18 重写（JEP 416）"| B1
```

JDK 8 时代的一个生产问题：每个被反射调用的方法都会生成一个 `GeneratedMethodAccessorN` 类，由独立的类加载器加载。大量使用反射的应用（例如反射调用很多不同方法的序列化框架）会出现元空间持续增长。

需要极致性能时，用 `static final` 的 MethodHandle，JIT 可以把它当作常量内联：

```java
private static final MethodHandle GET_NAME;

static {
    try {
        GET_NAME = MethodHandles.lookup()
                .findVirtual(User.class, "getName", MethodType.methodType(String.class));
    } catch (ReflectiveOperationException e) {
        throw new ExceptionInInitializerError(e);
    }
}

static String nameOf(User user) throws Throwable {
    return (String) GET_NAME.invokeExact(user);
}
```

**追问链**

1. **升级到 JDK 17 后，启动报 `InaccessibleObjectException` 怎么办？**
   说明某个库在反射访问 JDK 内部类。优先升级这个库；临时方案是在启动参数里加 `--add-opens java.base/java.lang=ALL-UNNAMED` 这类参数，并记录在案，后续逐步消除。
2. **`sun.misc.Unsafe` 还能用吗？**
   它的内存访问方法在 JDK 23 被标记为待移除（JEP 471），JDK 24 起使用时会打印警告（JEP 498）。替代品是 VarHandle 和 FFM API（`java.lang.foreign`，JDK 22 正式）。
3. **反射能修改 final 字段吗？**
   普通类的实例 final 字段，`setAccessible(true)` 之后可以改；record 和隐藏类的 final 字段不行。这个口子正在收紧：JDK 26 起，用深反射修改 final 字段默认打印警告，将来的版本会直接抛异常（JEP 500），应用可以用 `--enable-final-field-mutation=ALL-UNNAMED` 显式放行。目的是让 JVM 能真正信任 final 并做常量折叠。受影响的主要是反序列化、依赖注入和 Mock 类的库，升级前先用 `--illegal-final-field-mutation=debug` 把调用点全部找出来。

**追问　要给 private 的 String 属性赋新值，反射会破坏封装吗？**

先看是否有合法的业务方法。给普通非 final 字段换一个引用，不会改变原 String 的内容。受控映射场景可以用 `getDeclaredField` 找到字段，`trySetAccessible()` 成功后再 `set`，并校验新值。跨命名模块读写私有字段通常需要目标包向调用模块 `opens`，只 `exports` 不够。反射绕过 setter 会跳过校验，不能用它直接修改受约束的状态，也不要为了省一次检查就全局开放模块。

**追问　Unsafe 和普通反射有什么区别？**

反射按类、字段和方法等元数据访问成员。`sun.misc.Unsafe` 的部分方法直接接受对象加偏移量或本地地址，调用方得自己保证位置、类型和生命周期正确。把内部字段布局或地址当作稳定接口，版本升级后可能读错数据，越界甚至可能导致进程崩溃。

迁移时先按操作分类。字段和数组上的原子更新、可见性控制看 [VarHandle](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/invoke/VarHandle.html)。本地内存访问看 [MemorySegment](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/foreign/MemorySegment.html) 的边界和生命周期。线程停放使用 `LockSupport`。内存访问方法的移除计划不能推广成所有 Unsafe 方法同时失效。

---

### 01-13 JDK 动态代理、CGLIB、ByteBuddy 的区别

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：是否理解代理类的生成方式和限制，能否解释 Spring AOP 失效的根本原因。

**30 秒版回答**

- **JDK 动态代理**：运行时生成一个继承 `java.lang.reflect.Proxy`、实现目标接口的类，所有方法调用都转给 `InvocationHandler.invoke`。**只能代理接口**。
- **CGLIB**：用 ASM 生成目标类的**子类**，重写非 final 方法，调用转给 `MethodInterceptor`。可以代理没有接口的类，但**不能代理 final 类和 final / private / static 方法**。原 CGLIB 项目已停止维护，Spring 内部维护了一份重新打包的版本（`org.springframework.cglib`）。
- **ByteBuddy**：现代的字节码生成库，API 类型安全，持续跟进新版本 JDK。Hibernate、Mockito 都基于它。
- Spring AOP 如何选：Spring Framework 本身对有接口的 Bean 默认用 JDK 代理；**Spring Boot 2.0 起默认 `spring.aop.proxy-target-class=true`，统一用 CGLIB**。
- 无论哪种代理，**同一个类内部的 `this.method()` 调用都不经过代理**，这是 `@Transactional`、`@Async` 自调用失效的根本原因。

**深入剖析**

JDK 动态代理的调用路径：

```mermaid
sequenceDiagram
    participant C as 调用方
    participant P as 代理对象 $Proxy0
    participant H as InvocationHandler
    participant T as 目标对象
    C->>P: orderService.create(order)
    P->>H: invoke(proxy, Method create, args)
    H->>H: 前置增强（开启事务、记录日志）
    H->>T: method.invoke(target, args)
    T->>T: create() 内部调用 this.notify()
    Note over T: this 指向目标对象本身，<br/>notify() 不经过代理，它上面的切面不生效
    T-->>H: 返回结果
    H->>H: 后置增强（提交事务）
    H-->>P: 返回
    P-->>C: 返回
```

| 维度 | JDK 动态代理 | CGLIB | ByteBuddy |
| --- | --- | --- | --- |
| 代理方式 | 实现接口 | 生成子类 | 子类、重定义、插桩均可 |
| 是否需要接口 | 需要 | 不需要 | 不需要 |
| 限制 | 只能代理接口方法 | final 类、final / private / static 方法不可代理 | 取决于使用方式 |
| 方法调用 | 反射调用目标方法 | FastClass 按索引直接调用，避开反射 | 生成直接调用的字节码 |
| 维护状态 | JDK 内置 | 原项目停止维护，Spring 维护内部版本 | 活跃 |
| 典型使用者 | Spring（有接口时）、MyBatis Mapper、RPC 客户端 | Spring Boot 默认 | Hibernate、Mockito |

**追问链**

1. **MyBatis 的 Mapper 接口没有实现类，为什么能调用？**
   `MapperProxy` 实现了 `InvocationHandler`，`SqlSession.getMapper()` 用 JDK 动态代理生成接口的实现，调用时根据"接口全名 + 方法名"找到对应的 SQL 执行。RPC 框架的客户端存根也是同样的思路。
2. **自调用导致切面失效，怎么解决？**
   - 把方法拆到另一个 Bean 中（最推荐，职责也更清晰）；
   - 注入自身的代理（`@Lazy` 注入自己，或者用 `ObjectProvider`）；
   - `AopContext.currentProxy()`（需要开启 `exposeProxy`，侵入性强，不推荐）；
   - 改用 AspectJ 编译期或加载期织入，直接修改目标类的字节码。
3. **JDK 21 之后用 Mockito 有什么变化？**
   JDK 21 起，运行时动态加载 Java Agent 会打印警告（JEP 451），未来会默认禁止。Mockito 的 inline mock maker 依赖动态加载 Agent，需要在测试启动参数中用 `-javaagent` 显式挂载。Maven 项目的写法是：先用 `maven-dependency-plugin` 的 `properties` 目标取得 jar 路径，再在 surefire 的 `argLine` 中加上 `-javaagent:${org.mockito:mockito-core:jar}`。

---

### 01-14 注解的原理：运行期注解和编译期注解处理器

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否知道注解本身没有任何行为，行为来自"读取注解的代码"；能否区分两类注解的工作时机。

**30 秒版回答**

- 注解本质是一个继承了 `java.lang.annotation.Annotation` 的特殊接口。它本身不做任何事，只是元数据，**行为由读取它的代码决定**。
- `@Retention` 决定注解保留到哪个阶段：
  - `SOURCE`：只在源码中，编译后丢弃（如 `@Override`、Lombok 的注解）；
  - `CLASS`：保留到 class 文件，普通反射读不到，字节码工具仍可解析（默认值）；
  - `RUNTIME`：运行时可以通过反射读取（如 Spring 的 `@Component`）。
- 运行期读取：`method.getAnnotation(X.class)` 返回的是 JDK 用**动态代理**生成的注解实例，属性值保存在 `AnnotationInvocationHandler` 的 Map 中。
- 编译期处理：注解处理器（JSR 269，实现 `javax.annotation.processing.Processor`）在 javac 编译过程中运行，可以生成新的源文件。MapStruct、Dagger 用的就是这种标准方式。

**深入剖析**

| 方式 | 时机 | 是否修改已有类 | 代表 |
| --- | --- | --- | --- |
| 运行期反射读取 | 运行时 | 否 | Spring、JUnit |
| 标准注解处理器 | 编译期 | 否，只能生成新文件 | MapStruct、AutoService |
| Lombok | 编译期 | **是**，直接修改 javac 的语法树 | Lombok |
| 字节码插桩 | 编译后或类加载时 | 是 | AspectJ、Java Agent |

Lombok 不在 JSR 269 允许的范围内：它通过 javac 的内部 API 修改语法树。所以每次 JDK 大版本升级，Lombok 都要跟着适配，旧版本 Lombok 在新 JDK 上可能编译失败。升级 JDK 时要同时检查 Lombok 版本。

**追问链**

1. **Spring 的 `@AliasFor`、组合注解是怎么实现的？**
   Java 原生注解不支持继承，也不支持属性别名。Spring 在 `MergedAnnotations` 中自己解析注解层级，把 `@AliasFor` 关联的属性合并起来，这完全是 Spring 的能力，不是 JDK 的。
2. **`@Inherited` 有什么作用？**
   只对类上的注解生效：父类带有 `@Inherited` 修饰的注解时，子类通过 `getAnnotation` 也能获取到。它对接口和方法上的注解不生效。
3. **为什么注解能出现在文档里，反射却取不到？**
   `@Target` 限制注解可以写在哪些位置，`@Documented` 让 Javadoc 默认把注解展示在被标注元素的文档中。两者都不改变保留策略，运行时反射仍要看 `@Retention(RUNTIME)`。

---

### 01-15 SPI 机制是什么？和 Spring、Dubbo 的扩展机制有何不同？

> ★★★ ｜ 架构师 ｜ 中频

**考察意图**：是否理解"面向接口编程 + 运行时发现实现"的扩展点设计，以及 SPI 与双亲委派的关系。

**30 秒版回答**

- SPI（Service Provider Interface）：接口由框架定义，实现由第三方提供；框架在运行时通过 `ServiceLoader` 扫描 classpath 下 `META-INF/services/<接口全限定名>` 文件，按其中列出的类名加载实现。JDBC 驱动加载、SLF4J 2.x 绑定日志实现都基于它（SLF4J 1.x 用的是另一种办法：各实现包提供同名的 `StaticLoggerBinder` 类，已核对 1.7.36 与 2.0.17 的字节码，所以 1.x 的 API 配 2.x 的实现会找不到日志实现）。
- JDK SPI 的不足：不能按名称按需加载，用迭代器遍历时会逐个实例化（JDK 9 起可以用 `ServiceLoader.stream()` 先看 `Provider.type()` 再决定是否实例化）；没有依赖注入；加载失败时只能在遍历时抛异常。
- **Spring Boot** 的自动配置：早期读 `META-INF/spring.factories`，Boot 2.7 起改为 `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`，Boot 3 起自动配置只认后者。它加载的是配置类，再结合 `@Conditional` 决定是否生效。
- **Dubbo SPI**：配置文件是 `key=实现类` 形式，可以按名称按需加载；支持依赖注入、Wrapper 类实现 AOP、`@Adaptive` 根据 URL 参数在运行时选择实现。
- SPI 与类加载：JDK 的 `ServiceLoader.load(Class)` 默认使用**线程上下文类加载器**（TCCL），以便由平台类加载器加载的 `java.sql` 等核心模块能找到应用类路径下的实现类。这就是常说的"SPI 破坏了双亲委派"。

**深入剖析**

JDBC 加载 MySQL 驱动的过程：

```mermaid
sequenceDiagram
    participant APP as 应用代码
    participant DM as DriverManager（java.sql 模块，平台类加载器加载）
    participant SL as ServiceLoader
    participant TCCL as 线程上下文类加载器（应用类加载器）
    participant JAR as mysql-connector-j.jar
    APP->>DM: getConnection(url)
    DM->>SL: ServiceLoader.load(Driver.class)
    SL->>TCCL: 获取当前线程的上下文类加载器
    TCCL->>JAR: 读取 META-INF/services/java.sql.Driver
    JAR-->>SL: com.mysql.cj.jdbc.Driver
    SL->>TCCL: 加载并实例化驱动类
    Note over DM,TCCL: 平台类加载器看不到应用类路径，<br/>只能借助 TCCL 反向加载，这就是"破坏双亲委派"
    DM-->>APP: 返回 Connection
```

| 维度 | JDK SPI | Spring Boot 自动配置 | Dubbo SPI |
| --- | --- | --- | --- |
| 配置文件 | `META-INF/services/接口名` | `AutoConfiguration.imports` | `META-INF/dubbo/接口名` |
| 文件内容 | 实现类全名，每行一个 | 自动配置类全名 | `名称=实现类` |
| 加载方式 | 遍历全部 | 全部读取后按 `@Conditional` 过滤 | 按名称按需加载 |
| 依赖注入 | 无 | 完整的 Spring 容器 | 支持 setter 注入 |
| 扩展能力 | 无 | 条件装配、排序 | Wrapper（AOP）、`@Adaptive` |

**追问链**

1. **JDK 9 模块化之后 SPI 有什么变化？**
   模块可以在 `module-info.java` 中用 `provides 接口 with 实现` 声明服务，用 `uses 接口` 声明依赖，`ServiceLoader` 同时支持模块路径和类路径两种方式。
2. **自己设计一个 SPI 扩展点要注意什么？**
   接口要稳定，并带上版本语义；实现的加载失败要隔离，一个实现出问题不能拖垮整个框架；要有明确的优先级或排序规则；按需加载，避免启动时实例化用不到的实现。

**架构师加分点**

SPI 本质是"依赖倒置 + 运行时绑定"：框架层定义扩展点接口，不依赖任何具体实现。设计中间件或平台型组件时，把易变的部分（序列化方式、注册中心、负载均衡策略）设计成扩展点，核心流程保持稳定，这是 Dubbo 能支持大量协议和注册中心的原因。

**追问　API 与 SPI 的调用方向有何不同？**

业务代码调用 JDBC 的 `DriverManager.getConnection`，这是它使用的 API。驱动厂商实现 `java.sql.Driver`，由框架发现并回调，这个扩展契约是 SPI。判断时看谁写调用、谁交付实现，同一个接口也可以被不同角色以不同方式使用。

---

## 五、函数式编程

### 01-16 Lambda 表达式的底层原理

> ★★★ ｜ 资深 ｜ 中频

**考察意图**：是否知道 Lambda 不是匿名内部类的语法糖，以及由此带来的行为差异。

**30 秒版回答**

- Lambda **不会**编译成匿名内部类的 class 文件。编译器做两件事：
  1. 把 Lambda 体编译成宿主类中的一个私有方法（如 `lambda$main$0`）；
  2. 在 Lambda 出现的位置生成一条 `invokedynamic` 指令，引导方法是 `LambdaMetafactory.metafactory`。
- 第一次执行到这条指令时，`LambdaMetafactory` 在运行时生成一个实现函数式接口的类，并绑定调用点；之后再执行就直接使用已绑定的调用点。
- JDK 15 起这个类是**隐藏类**（Hidden Class，JEP 371），实测 JDK 25 中类名形如 `Facts$$Lambda/0x...`，`isHidden()` 为 true。
- 与匿名内部类的区别：Lambda 中的 `this` 指向外部类实例；不捕获变量的 Lambda 通常会复用同一个实例（实现细节，不要依赖）；不会多出一个 class 文件。

**深入剖析**

```mermaid
sequenceDiagram
    participant CODE as 宿主代码
    participant JVM as JVM
    participant LMF as LambdaMetafactory
    participant HC as 隐藏类 Xxx$$Lambda
    CODE->>JVM: 首次执行 invokedynamic
    JVM->>LMF: 调用引导方法 metafactory
    LMF->>HC: 生成实现函数式接口的隐藏类<br/>其方法体调用 lambda$main$0
    LMF-->>JVM: 返回 CallSite（绑定到工厂方法）
    JVM->>CODE: 得到函数式接口实例
    CODE->>JVM: 再次执行同一位置
    JVM->>CODE: 直接使用已链接的 CallSite，不再引导
```

**追问链**

1. **为什么 Lambda 中引用的局部变量必须是 effectively final？**
   Lambda 捕获的是变量值的拷贝，而不是变量本身（局部变量在栈上，Lambda 可能在另一个线程、方法返回之后才执行）。如果允许修改，外部和 Lambda 内部看到的值就会不一致。所以编译器要求变量在初始化后不再被赋值。
2. **为什么用 invokedynamic 而不是直接生成内部类？**
   把"如何生成实现"推迟到运行时，JDK 可以在不改变已编译字节码的前提下优化实现策略；同时避免了每个 Lambda 都生成一个 class 文件，减小包体积和类加载开销。
3. **方法引用 `String::length` 和 Lambda 有区别吗？**
   底层同样走 `invokedynamic`，区别在于方法引用直接指向已有方法，不需要编译器额外生成 `lambda$xxx` 私有方法。

---

### 01-17 Stream 的执行原理与 Gatherers

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否理解惰性求值、流水线和短路，能否避开 Stream 的性能陷阱。

**30 秒版回答**

- Stream 由**数据源 + 若干中间操作 + 一个终止操作**组成。中间操作是**惰性的**，只记录在流水线上，直到调用终止操作才真正执行。
- 执行时，终止操作把所有中间操作包装成一条 `Sink` 链，然后数据源**逐个元素**推入这条链。每个元素一次走完所有操作，而不是每个操作各遍历一遍集合。
- 中间操作分**无状态**（`filter`、`map`）和**有状态**（`sorted`、`distinct`）。有状态操作需要看到全部元素才能输出，会成为流水线中的"屏障"。
- 短路操作（`findFirst`、`anyMatch`、`limit`）找到结果后会通知上游停止推送数据。
- **Gatherers**（JDK 24 正式，JEP 485）：允许自定义中间操作，例如固定窗口、滑动窗口、带状态的扫描。实测 `Stream.of(1,2,3,4,5).gather(Gatherers.windowFixed(2))` 得到 `[[1, 2], [3, 4], [5]]`。

**深入剖析**

```mermaid
flowchart LR
    SRC["数据源<br/>list.stream()"] --> F["filter<br/>无状态"]
    F --> M["map<br/>无状态"]
    M --> S["sorted<br/>有状态：先收集全部元素"]
    S --> L["limit(10)<br/>短路"]
    L --> T["collect<br/>终止操作，触发执行"]
```

执行顺序（以元素 a、b 为例）：`filter(a) → map(a) → 进入 sorted 缓冲`，`filter(b) → map(b) → 进入 sorted 缓冲`，数据源耗尽后 sorted 排序，再把排好的元素逐个推给 `limit` 和 `collect`。

常见误用：

| 误用 | 问题 | 正确做法 |
| --- | --- | --- |
| 同一个 Stream 用两次 | 抛 `IllegalStateException` | 每次重新调用 `stream()` |
| 在 `map`、`filter` 中修改外部集合 | 结果依赖执行顺序，并行时出错 | 中间操作保持无副作用 |
| `Collectors.toMap` 遇到重复 key | 抛 `IllegalStateException` | 传入合并函数 `(a, b) -> a` |
| `toMap` 的 value 为 null | 抛 `NullPointerException` | 先过滤 null，或者自己用循环构建 Map |
| 对小集合使用 `parallelStream` | 拆分和合并的开销超过收益 | 默认串行，见[《03 Java 并发》](03-Java并发.md)03-21 |

**追问链**

1. **`peek` 适合做什么？**
   主要用于调试。不要在 `peek` 中写业务逻辑：如果终止操作不需要遍历全部元素（例如 JDK 9 起 `count()` 能直接从数据源得到大小时），`peek` 可能根本不会执行。
2. **`collect(Collectors.toList())` 和 `toList()` 能随便互换吗？**
   不能，三种写法的结果并不等价（JDK 21 实测）：

   | 写法 | 实际类型 | 能否修改 | 含 null 元素 |
   | --- | --- | --- | --- |
   | `collect(Collectors.toList())` | `ArrayList`（规范不保证） | 能 | 允许 |
   | `toList()`（JDK 16 起） | 不可变 List | 抛 `UnsupportedOperationException` | **允许** |
   | `collect(Collectors.toUnmodifiableList())` | 不可变 List | 抛 `UnsupportedOperationException` | 抛 `NullPointerException` |

   把老代码批量换成 `toList()` 时要当心：后面如果还有 `add` 或原地 `sort`，编译能通过，运行时才报错。
3. **Stream 一定比 for 循环慢吗？**
   不一定。简单循环中 for 可能略快，但差距通常不在业务代码的瓶颈上。选择依据应该是可读性；真正的热点路径用基准测试（JMH）说话。

---

### 01-18 Optional 怎么用才算正确？

> ★ ｜ 资深 ｜ 中频

**考察意图**：是否理解 Optional 的设计定位（方法返回值），而不是把它当作万能判空工具。

**30 秒版回答**

- Optional 的设计目的是**作为方法返回值**，明确告诉调用方"结果可能不存在"，迫使调用方处理。
- 不推荐的用法：作为类的字段（Optional 不可序列化，还增加内存开销）、作为方法参数（调用方仍可能传 null）、放进集合、用 `isPresent()` + `get()` 写成和判空一样的代码。
- 注意 `orElse` 和 `orElseGet` 的区别：`orElse(createDefault())` 无论是否有值都会执行 `createDefault()`；`orElseGet(this::createDefault)` 只在没有值时执行。默认值的计算有开销或副作用时，必须用 `orElseGet`。

**深入剖析**

```java
// 推荐：链式表达"取值、转换、兜底"
String city = userRepository.findById(id)        // 返回 Optional<User>
        .map(User::getAddress)
        .map(Address::getCity)
        .orElse("UNKNOWN");

// 不存在就是业务错误时，直接抛出带错误码的异常
User user = userRepository.findById(id)
        .orElseThrow(() -> new BizException(ErrorCode.USER_NOT_FOUND, "user not found"));
```

**追问链**

1. **返回集合的方法要不要返回 `Optional<List<T>>`？**
   不要。直接返回空集合即可，空集合本身就能表达"没有结果"。

---

## 六、序列化

### 01-19 Java 序列化机制与反序列化漏洞

> ★★★ ｜ 架构师 ｜ 中频

**考察意图**：是否理解 Java 原生序列化的风险，能否给出系统层面的防护方案。

**30 秒版回答**

- 普通 `Serializable` 类的默认对象流保存非静态、非 `transient` 实例字段。读取时调用首个不可序列化父类的可访问无参构造器，跳过可序列化类自己的构造器。某一层声明了符合签名的私有 `readObject` 时，该层由它负责读取，需要默认字段时在里面调用 `defaultReadObject()`。
- `Externalizable` 让类自己约定读写顺序和类型。读取时先调用该类的 public 无参构造器，再执行 `readExternal`。父类状态也要由这个协议负责，不能只给类加上接口就指望自动保存。
- `serialVersionUID`：普通可序列化类未显式声明时由运行时计算。某些结构变化会改变默认值，导致旧数据无法读回。需要长期兼容的普通类应显式声明它，并验证字段演进。
- 漏洞原理：攻击者构造恶意字节流，让反序列化过程中依次调用一串已有类的 `readObject`、`hashCode`、`compareTo` 等方法（称为 gadget chain，利用链），最终执行任意代码。2015 年的 Apache Commons Collections 利用链影响了大量 Java 应用。
- 防护：
  - **不要反序列化不可信的数据**，这是根本；
  - 使用反序列化过滤器 `ObjectInputFilter`（JEP 290，JDK 9 引入并已向下移植到 8u121），用白名单限制允许的类；JDK 17 起支持按上下文配置过滤器工厂（JEP 415）；
  - 对外接口用 JSON、Protobuf 等不能携带任意类型信息的格式；
  - JSON 库也要限制根据输入选择目标类型的能力。Fastjson2 默认关闭 AutoType，SafeMode 是另一个独立设置，还要核对调用点和自定义处理器。Jackson 不要开启不受限的多态类型处理。

**深入剖析**

```mermaid
flowchart LR
    A["攻击者构造的字节流"] --> B["ObjectInputStream.readObject()"]
    B --> C["恢复 HashMap<br/>调用 key.hashCode()"]
    C --> D["gadget 1<br/>某个类的 hashCode 调用 getValue()"]
    D --> E["gadget 2<br/>Transformer 链式调用"]
    E --> F["反射调用<br/>Runtime.exec(...)"]
    F --> G["服务器执行任意命令"]
    FILTER["ObjectInputFilter 白名单"] -.->|"在第一步就拒绝不认识的类"| B
```

利用链中的每个类都是 classpath 上合法存在的类，单独看都没有问题，组合起来才构成攻击。所以"升级某个依赖修掉漏洞"只能堵住已知的链，**根本措施是不对外暴露 Java 原生反序列化入口**，并配置白名单过滤器。

**追问链**

1. **单例类实现了 Serializable，反序列化会破坏单例吗？**
   会，反序列化会创建新对象。解决办法是实现 `readResolve()` 返回单例实例，或者直接用枚举单例。
2. **`transient` 和 `static` 字段会被序列化吗？** 都不会。
3. **record 的序列化有什么不同？**
   record 反序列化时一定调用规范构造函数，构造函数中的校验不会被绕过，见 01-09。

**架构师加分点**

安全评审时，要把"Java 原生反序列化入口"作为一类高危资产清点出来：RMI、JMX、老版本的 Spring HttpInvoker、自研 RPC 使用的 Java 序列化、缓存中存放的 Java 序列化对象等。能替换格式的替换，不能替换的配置全局白名单过滤器（`-Djdk.serialFilter=...`）。

**追问　历史 Fastjson 反序列化问题，升级后怎样验证防护还有效？**

风险在于允许外部输入影响实际实例化的类。先清点 HTTP、消息和缓存数据各自的解析入口，锁定依赖版本和实际解析配置。外部输入绑定到明确的 DTO，需要多态时只接受业务枚举到允许类型的固定映射。区分旧版 [SafeMode](https://github.com/alibaba/fastjson/wiki/fastjson_safemode) 和 [Fastjson2 的 AutoType 配置](https://github.com/alibaba/fastjson2/blob/main/docs/autotype_cn.md)，还要检查局部解析参数是否放宽了策略。

回归时覆盖合法数据、旧版本字段、未知业务类型和意外的类型元数据，确认未知类型按约定被拒绝或忽略，不能改变实际目标类型。Java 原生对象流的过滤器无法代替 JSON 入口自己的类型校验。

**追问　两个版本写了相同的 serialVersionUID，就能读回原来的对象吗？**

本机 OpenJDK 25 用普通 `Serializable` 类的默认对象流做了两次读取，类名和版本号都不变。旧版只有 `int id`。新版新增 `long limit = 100`，读取旧数据得到的额度是 0，字段初始化表达式没有执行。另一个版本把原来的 `int id` 改为 `long id`，读取时抛出 `InvalidClassException`。

按[对象流版本兼容规则](https://docs.oracle.com/en/java/javase/25/docs/specs/serialization/version.html)判断结构变化，再核对缺省值的业务含义。升级测试保留旧版写出的样本，断言读出的字段值。JSON 接口要单独验证协议，修改这个版本号不会改变 JSON 的绑定规则。

---

## 七、常用 API 的坑

### 01-20 BigDecimal 做金额计算有哪些坑？

> ★★ ｜ 资深 ｜ 高频（金融、电商岗位必问）

**考察意图**：是否有金额处理的实战经验。

**30 秒版回答**（以下结论均已实测）

1. **不要用 `new BigDecimal(double)`**：`new BigDecimal(0.1)` 得到 `0.1000000000000000055511151231257827021181583404541015625`。应使用 `new BigDecimal("0.1")` 或 `BigDecimal.valueOf(0.1)`（结果是 `0.1`）。
2. **比较大小用 `compareTo`，不要用 `equals`**：`equals` 同时比较数值和标度（scale），`new BigDecimal("1.0").equals(new BigDecimal("1.00"))` 为 false，`compareTo` 为 0。这同样影响集合：放进 HashSet 是 2 个元素，放进 TreeSet 是 1 个。
3. **先确定除法是否允许舍入**。`1 ÷ 4` 可精确得到 0.25。`BigDecimal.ONE.divide(BigDecimal.valueOf(3))` 没有有限十进制结果，会抛 `ArithmeticException`。允许近似时按约定指定标度和舍入方式。
4. **舍入方式要按业务约定选择**：`HALF_UP` 是四舍五入（2.5 → 3）；`HALF_EVEN` 是银行家舍入（2.5 → 2），统计大量数据时误差更小。
5. **接口要求普通十进制文本时用 `toPlainString()`**。`new BigDecimal("100").stripTrailingZeros()` 的 `toString()` 是 `1E+2`。若还要求固定两位小数，先按约定设定标度。

**深入剖析**

分摊时先验证金额能精确换算成 long 范围内的分。权重可以为零，不能为负，且至少一份为正。只检查总权重会漏掉负数。例如把 10 元按 -1 和 10 分配，会算出 -1.11 元和 11.11 元。

```java
import java.math.BigDecimal;
import java.util.Comparator;
import java.util.List;
import java.util.stream.IntStream;
import java.util.stream.LongStream;

public final class MoneyUtils {
    /** 金额统一保留 2 位小数 */
    private static final int AMOUNT_SCALE = 2;

    private MoneyUtils() {
    }

    /**
     * 按比例分摊（最大余数法）：先换算成分并全部向下取整，再把剩下的几分钱逐一补给余数最大的几份。
     * 加总一定等于原金额，每一份与理论值的偏差都不到 1 分，也不会出现负数
     */
    public static List<BigDecimal> split(BigDecimal total, List<BigDecimal> weights) {
        if (total.signum() < 0 || weights.stream().anyMatch(w -> w.signum() < 0)) {
            throw new IllegalArgumentException("total and weights must be nonnegative");
        }
        BigDecimal weightSum = weights.stream().reduce(BigDecimal.ZERO, BigDecimal::add);
        if (weightSum.signum() == 0) throw new IllegalArgumentException("no positive weight");
        long centsToSplit = total.movePointRight(AMOUNT_SCALE).longValueExact();
        BigDecimal totalCents = BigDecimal.valueOf(centsToSplit);
        long[] cents = new long[weights.size()];
        BigDecimal[] remainders = new BigDecimal[weights.size()];
        for (int i = 0; i < cents.length; i++) {
            BigDecimal[] quotientAndRemainder = totalCents.multiply(weights.get(i)).divideAndRemainder(weightSum);
            cents[i] = quotientAndRemainder[0].longValueExact();
            remainders[i] = quotientAndRemainder[1];
        }
        long left = centsToSplit - LongStream.of(cents).sum();
        IntStream.range(0, cents.length).boxed()
                .sorted(Comparator.comparing((Integer i) -> remainders[i]).reversed())   // 稳定排序：余数相同时靠前的先分
                .limit(left)
                .forEach(i -> cents[i]++);
        return LongStream.of(cents).mapToObj(c -> BigDecimal.valueOf(c, AMOUNT_SCALE)).toList();
    }
}
```

前面各份独立四舍五入、最后一份用减法兜底，即使只分三份也可能给出负数。比如 0.01 元按权重 1、1、0 分，前两份各 0.005 元，分别舍入到 0.01 元，最后一份就成了 -0.01 元。实测把 0.80 元平均分给 30 个商品：

| 做法 | 前 29 份 | 最后一份 |
| --- | --- | --- |
| 四舍五入 + 最后一份兜底 | 每份 0.03 | **-0.07** |
| 向下取整 + 最后一份兜底 | 每份 0.02 | 0.22 |
| 最大余数法 | 0.02 或 0.03 | 0.02 |

优惠分摊到商品行、退款按行退时，出现负数或明显偏大的一行都会引发客诉。上面的代码用 20 万组随机数据跑过，合计都等于原金额，且没有负数。

**追问链**

1. **金额用 long 存"分"和用 BigDecimal 存"元"，怎么选？**
   long 存分：运算快、没有精度问题，适合只有固定 2 位小数的场景（大多数支付系统）。BigDecimal：适合需要更多小数位的场景（利率、汇率、单价）。数据库中对应用 `BIGINT` 或 `DECIMAL(p, s)`，**不能用 FLOAT / DOUBLE**。
2. **BigDecimal 是线程安全的吗？** 不可变值可以共享。运算不会修改原对象，结果有时会复用已有实例。多线程对共享余额做读取、相加和回写仍需同步。
3. **一笔订单分多次部分退款，每次该退多少优惠？**
   不能每次单独按比例算再舍入，多次的舍入误差会累加，最后退出去的总额可能超过实付。应该按**累计值**算：本次应退 = 按比例算出的累计应退 − 之前已退，最后一笔把剩余的全部退完。这样误差始终不超过 1 分，且总额一定对得上。

**追问　为什么 0.1 存成 double 后，再转十进制会多出一串数字？**

约分后的分母只有质因子 2 时，分数才有有限的二进制小数表示。1/10 的分母还含 5，double 只能存附近的可表示值。`new BigDecimal(double)` 精确保留这个二进制近似值。`BigDecimal.valueOf(double)` 使用可往返转换的十进制字符串，无法挽回之前的运算误差，例如 `BigDecimal.valueOf(0.1 + 0.2)` 仍是 `0.30000000000000004`。金额从原始十进制文本或整数分开始处理。

**追问　收到金额字符串后，如何避免换算成分时静默截断？**

若协议约定最小单位为分且不允许舍入，可先用字符串构造 `BigDecimal`，再调用 `movePointRight(2).longValueExact()`。本机 OpenJDK 25 将 `18.40` 转成 1840，`18.401` 因含不足一分的尾数抛出 `ArithmeticException`。[精确转换](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/math/BigDecimal.html#longValueExact()) 也会拒绝超出 long 范围的值。若协议限制的是输入文本最多两位小数，`18.400` 虽能精确换算，仍需单独校验格式。后续合计同样要防 long 溢出。

---

### 01-21 日期时间 API 的坑与 java.time 的正确用法

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否踩过线程安全、时区、跨年这几类典型问题。

**30 秒版回答**

- `SimpleDateFormat` **不是线程安全的**：它内部用一个共享的 `Calendar` 字段保存中间状态，定义成静态变量在多线程下使用，会得到错乱的日期甚至抛异常。
- 用 java.time（JDK 8，JSR 310）替代：所有类不可变、线程安全；`DateTimeFormatter` 可以定义为常量共享。
- 类的选择：
  - `Instant`：时间线上的一个点（UTC），适合存储和传输；
  - `LocalDate` / `LocalDateTime`：不带时区的日期时间，只适合表达"墙上时钟"（如生日、营业时间）；
  - `ZonedDateTime` / `OffsetDateTime`：带时区或偏移量，用于需要换算时区的场景。
- **`YYYY` 和 `yyyy` 是两回事**：`YYYY` 是"周所在的年"（week-based year）。实测 2025-12-29 用 `YYYY-MM-dd` 格式化得到 `2026-12-29`，`SimpleDateFormat` 和 `DateTimeFormatter` 都是如此。每年年底都有系统因此出现"日期跳到明年"的事故。

**深入剖析**

时间处理的一致性约定（多时区系统尤其重要）：

```mermaid
flowchart LR
    FE["前端<br/>带时区偏移的 ISO 8601 字符串"] --> API["接口层<br/>解析为 Instant / OffsetDateTime"]
    API --> DOMAIN["领域层<br/>统一用 Instant 计算"]
    DOMAIN --> DB["数据库<br/>存 UTC 时间"]
    DOMAIN --> SHOW["展示层<br/>按用户时区转换为本地时间"]
```

```java
public final class DateFormats {
    /** DateTimeFormatter 不可变且线程安全，可以定义为常量 */
    public static final DateTimeFormatter DATE_TIME =
            DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss").withZone(ZoneId.of("Asia/Shanghai"));

    private DateFormats() {
    }
}
```

**追问链**

1. **MySQL 的 DATETIME 和 TIMESTAMP 怎么选？**
   TIMESTAMP 存储时转换为 UTC，读取时按会话时区转回，范围只到 2038 年；DATETIME 原样存储，不做时区转换。多时区系统常用"DATETIME 存 UTC 时间 + 应用层统一时区"的方式，并在连接串中显式配置时区，避免 JDBC 驱动按服务器默认时区转换造成 8 小时偏差。详见[《15 MySQL》](../04-数据存储/15-MySQL.md)。
2. **为什么不推荐用 `LocalDateTime` 表示订单创建时间？**
   它不带时区，类型本身说不清这是哪里的时间。如果 JVM、数据库会话和前端都约定在同一个时区，能正常工作，国内很多系统就是这么做的。隐患在于约定被悄悄打破的时候：容器镜像默认是 UTC、业务扩展到海外、遇到夏令时，同一个值就代表了不同的时刻，还可能出现重复或不存在的时间。新系统直接用 `Instant` 或带偏移量的类型，把时区转换集中在展示层。

---

## 八、版本演进

### 01-22 Java 8 到 27 的关键演进与升级关注点

> ★★ ｜ 架构师 ｜ 高频

**考察意图**：是否持续跟进 Java 的发展，能否主导一次 JDK 升级。

**30 秒版回答**

- LTS 版本：8 → 11 → 17 → 21 → 25。JDK 9 之后每半年发布一个版本；LTS 的间隔最初是三年，从 17 起缩短为两年，下一个预计是 2027 年 9 月的 JDK 29。目前最新的正式版是 JDK 27（2026 年 9 月，非 LTS）。
- 各 LTS 最值得关注的变化：
  - **11**：模块化（9）、`var`（10）、标准 HttpClient、G1 成为默认收集器（9）；
  - **17**：record、sealed、switch 表达式、文本块、强封装 JDK 内部 API；
  - **21**：虚拟线程、switch 模式匹配、record 模式、Sequenced Collections、分代 ZGC；
  - **25**：ScopedValue、紧凑对象头（需显式开启）、模块导入声明、精简的源文件与实例 main 方法、灵活的构造函数体、AOT 启动优化。
- Spring Boot 3 要求 JDK 17+，这是大部分团队从 8 / 11 升级的直接推动力。

**深入剖析**

```mermaid
flowchart LR
    J8["JDK 8<br/>Lambda · Stream<br/>java.time"] --> J11["JDK 11<br/>模块化 · var<br/>HttpClient · G1 默认"]
    J11 --> J17["JDK 17<br/>record · sealed<br/>文本块 · 强封装"]
    J17 --> J21["JDK 21<br/>虚拟线程 · 模式匹配<br/>Sequenced Collections"]
    J21 --> J25["JDK 25<br/>ScopedValue · 紧凑对象头<br/>AOT 优化 · 模块导入"]
```

| 版本 | 特性 | JEP |
| --- | --- | --- |
| 9 | 模块系统、G1 默认、紧凑字符串、字符串拼接 indy 化、集合工厂方法 | 261、248、254、280、269 |
| 10 | 局部变量类型推断 `var` | 286 |
| 11 | 标准 HttpClient、单文件源码直接运行 | 321、330 |
| 14 | switch 表达式、友好的 NPE 信息 | 361、358 |
| 15 | 文本块、隐藏类、ZGC 转正 | 378、371、377 |
| 16 | record、instanceof 模式匹配、默认强封装 | 395、394、396 |
| 17 | sealed、移除 `--illegal-access` | 409、403 |
| 18 | 默认 UTF-8、反射基于 MethodHandle 重写、finalize 标记待移除 | 400、416、421 |
| 21 | 虚拟线程、switch 模式匹配、record 模式、Sequenced Collections、分代 ZGC | 444、441、440、431、439 |
| 22 | 未命名变量与模式 `_`、FFM API 转正 | 456、454 |
| 23 | 分代 ZGC 成为默认模式 | 474 |
| 24 | Stream Gatherers、虚拟线程 synchronized 不再 pin、AOT 类加载与链接、永久禁用 SecurityManager | 485、491、483、486 |
| 25 | ScopedValue、模块导入声明、精简源文件与实例 main、灵活构造函数体、紧凑对象头转正、AOT 参数简化与方法剖析 | 506、511、512、513、519、514、515 |
| 26 | 深反射修改 final 字段默认告警、AOT 对象缓存支持任意 GC、G1 减少写屏障同步、HTTP/3 客户端 | 500、516、522、517 |
| 27 | G1 在所有环境都是默认收集器、紧凑对象头默认开启、TLS 1.3 后量子混合密钥交换 | 523、534、527 |

**追问链**

1. **从 JDK 8 升级到 17 / 21，主要会遇到哪些问题？**
   - **强封装**：反射访问 JDK 内部类的库会报 `InaccessibleObjectException`，要升级依赖或临时加 `--add-opens`；
   - **被移除的模块**：JAXB、JAX-WS、CORBA 等 Java EE 模块在 JDK 11 被移除（JEP 320），需要显式引入依赖；
   - **`javax` 到 `jakarta` 的包名变更**：Spring Boot 3 / Jakarta EE 9+ 要求，影响面最大；
   - **GC 参数变化**：CMS 已在 JDK 14 移除，旧的 GC 日志参数在 JDK 9 改为统一日志 `-Xlog:gc*`；
   - **字节码工具**：Lombok、ASM、ByteBuddy、Mockito 等需要升级到支持目标 JDK 的版本。
2. **JDK 18 默认 UTF-8 有什么影响？**
   在此之前，`new String(bytes)`、`FileReader` 等不指定字符集的 API 使用操作系统默认编码，在 Windows 中文环境下是 GBK。升级后默认变成 UTF-8，依赖平台默认编码读写文件的旧代码可能出现乱码。根治办法是所有读写都显式传入字符集；来不及改时，可以先用 `-Dfile.encoding=COMPAT` 恢复旧行为。注意 `System.out` 用的是另一个属性 `stdout.encoding`，控制台乱码要单独处理。
3. **25 之后的版本，有哪些变化值得提前知道？**（来自 JDK 26、27 官方发行说明，未在本机实测）
   - **没写 `-Xms` 的服务，26 起初始堆变小了**：默认值从物理内存的 1/64 改为最小堆，启动更快，但启动后要多经历几次扩容。线上服务本来就应该显式设置 `-Xms`。
   - **小规格容器的默认收集器，27 起变成 G1**：以前 1 核或内存不足 1792 MB 时会自动选 Serial（JEP 523）。没有显式指定收集器的小容器，升级后要重新压测。
   - **27 默认开启紧凑对象头**（JEP 534）：堆占用会下降，用 JOL 之类的工具算对象大小时结果也会不同。
   - **参数改名**：27 把 `-XX:InitiatingHeapOccupancyPercent` 改名为 `-XX:G1IHOP`，旧名还能用但已弃用。
   - **`Thread.stop` 在 26 被移除**，调用它的旧 class 会抛 `NoSuchMethodError`。
   - 28（计划 2027 年 3 月）会带来值对象的预览（JEP 401）和转正的结构化并发（JEP 543）。

**架构师加分点**

主导 JDK 升级时，建议的路径：先用 `jdeps --jdk-internals` 扫描对 JDK 内部 API 的依赖，再升级构建工具和字节码相关依赖，然后在测试环境中把编译目标保持不变、只换运行时 JDK，跑完回归测试后再切换编译目标。GC 选择和参数要重新压测，不要直接沿用 JDK 8 的参数。

**追问　怎么确认使用的是哪个版本？**

面试中先区分最新正式版、长期支持版和项目运行版。正式版以 [OpenJDK 发布列表](https://jdk.java.net/) 为准，别把 EA 构建当成 GA。项目还要分别核对构建进程用的 `javac -version`、目标 `--release` 和实际容器里的 `java -version`，三者可能不同。

报版本时带上观察日期和发行方。以 2026 年 12 月 25 日的 [Oracle 下载页](https://www.oracle.com/java/technologies/downloads/) 为例，最新正式特性版本是 JDK 27，Oracle JDK 27 的下载包版本为 `27.0.1.1`，最新长期支持版是 25。[Java 27 发布公告](https://www.oracle.com/news/announcement/oracle-releases-java-27-and-strengthens-post-quantum-cryptography-support-2026-09-15/)记录了 2026 年 9 月 15 日正式发布，也提到 JDK 28 的早期访问构建。把下载包的更新号、正式特性版本和下一版预览分开说，升级时再查目标发行方的[支持周期](https://www.oracle.com/java/technologies/java-se-support-roadmap.html)。

**追问　JDK 17 已经能用 switch 表达式，为什么按类型匹配还要开预览？**

[Java 语言特性发布记录](https://docs.oracle.com/en/java/javase/21/language/java-language-changes-release.html)分别记录首次预览和正式发布。局部变量 `var` 在 10 正式引入，编译期仍要确定静态类型。`switch` 表达式从 12 预览，13 改用 `yield`，14 正式发布。例如分支块中的 `yield total;` 给当前 `switch` 表达式提供结果，方法是否返回由外层语句决定。

按首次预览到正式发布的顺序，文本块是 13 到 15，record 和 `instanceof` 类型模式是 14 到 16，sealed 是 15 到 17，模式匹配 `switch` 是 17 到 21。因此以 17 为目标且禁用预览时，可以用 `if (value instanceof String s)`，还不能写 `case String s ->`。

---

### 01-31 升级到 JDK 25 后，main 能省掉哪些部分？怎样兼容旧运行环境？

> ★★ ｜ 资深

**考察意图**　能否区分源文件写法、启动器规则与目标字节码版本。

**30 秒版回答**

兼容 JDK 8、17 或不启用预览的 21，保留 `public static void main(String[] args)`。JDK 25 正式支持实例 main 和无参 main，可以省 public、static 和参数，仍要返回 void，不能是 private。若选中实例方法，启动器还得能创建这个类的实例。

**深入剖析**

把下面的内容存为 `Entry.java`，分别用 JDK 25 的 `java Entry.java` 和 `javac Entry.java`、`java Entry` 观察。

```java
class Entry {
    void main() { System.out.println("zero"); }
    void main(String[] args) { System.out.println("args=" + args.length); }
}
```

本机 OpenJDK 25 编译运行输出

```text
args=0
```

即使没传命令行参数，带 `String[]` 的候选仍优先，参数数组长度为 0。实例入口需要非 private 的无参构造器，抽象类也不能直接实例化。参见 [JLS §12.1.4](https://docs.oracle.com/javase/specs/jls/se25/html/jls-12.html#jls-12.1.4)。

**追问链**

1. **加上 static 能解决低版本启动问题吗？** 还要核对可见性、参数与 class 文件版本。要兼容 21，使用传统签名并用 `javac --release 21` 构建，再在目标运行时验证。
2. **static 还能放在哪里？** 常用在字段、方法、初始化块、成员类和静态导入。静态字段属于定义该类的加载范围，两个独立定义同名类的加载器不会共享一份静态状态。

---

### 01-25 二方包升级后，没有重新编译的调用方会出什么问题？

> ★★★ ｜ 资深 / 架构师 ｜ 中频，区分度高

**考察意图**：有没有维护过公共 jar，能不能说清源码兼容和二进制兼容的区别，知不知道哪些改动看着无害、上线才出事。

**30 秒版回答**

- 改一个对外的 API，要分别问三个问题：
  - **源码兼容**：调用方重新编译能不能通过？
  - **二进制兼容**：调用方**不重新编译**，旧 class 配新 jar 能不能正常链接？
  - **行为兼容**：能编译、能运行，结果变没变？
- 三者互不包含。把参数从 `int` 改成 `long`，源码兼容，二进制不兼容；改一个常量的值，两者都兼容，但没重新编译的调用方**仍然用着旧值**。
- "没有重新编译"很常见：应用依赖 B 包，B 包依赖 C 包；应用只升级了 C，或者被 Maven 的依赖调解选中了 C 的新版本，而 B 包里的 class 还是对着旧版 C 编译的。
- 规避办法：公共 jar 只增不改，破坏性改动升主版本；旧方法标 `@Deprecated` 后至少保留一个大版本；流水线里用 japicmp 或 Revapi 自动比对上一个发布版本。

**深入剖析**

先用 v1 的 jar 编译调用方，再换成 v2 的 jar，对比"直接运行"和"重新编译"（JDK 21 实测）：

| v2 做的改动 | 不重新编译，直接运行 | 重新编译 |
| --- | --- | --- |
| `static final int MAX = 100` 改成 500 | **读到的还是 100，没有任何报错** | 读到 500 |
| `static final Integer MAX = 100` 改成 500 | 读到 500 | 读到 500 |
| 参数从 `int` 改成 `long` | `NoSuchMethodError: 'void sdk.Client.close(int)'` | 通过 |
| 返回类型从 `ArrayList` 改成 `List` | `NoSuchMethodError: 'java.util.ArrayList sdk.Client.tags()'` | 用 `List` 接收能通过，用 `ArrayList` 接收失败 |
| 接口新增抽象方法 | 调到它时抛 `AbstractMethodError` | 失败 |
| 接口新增 `default` 方法 | 正常，走默认实现 | 通过 |
| 枚举新增常量、sealed 接口新增子类型，调用方的 switch 没写 `default` | 走到新值时抛 `MatchException` | 失败 |
| record 新增组件，调用方用 `Point(int x, int y)` 解构 | 正常运行，**悄悄忽略新组件** | 失败 |
| 类改成接口 | `IncompatibleClassChangeError` | 只调用方法的能通过，用了 `new` 或 `extends` 的失败 |

三条规律可以解释整张表：

1. **方法按"名字 + 描述符"链接**，描述符里包含参数类型和**返回类型**。源码层面的自动拓宽、向上转型，对已经编译好的 class 都不起作用。
2. **编译期常量会被内联**：基本类型和 String 的 `static final` 常量，值直接写进调用方的 class，运行时不再读二方包。包装类型不是编译期常量，所以没有这个问题。
3. **穷尽性检查只在编译期做**，编译器在 switch 里留了一个兜底分支，运行时遇到没见过的值就抛 `MatchException`。

```mermaid
flowchart TD
    A["要改一个对外的 API"] --> B{"旧 class 还能链接吗?"}
    B -->|"不能"| M["破坏性变更<br/>升主版本<br/>或新增方法、保留旧方法"]
    B -->|"能"| C{"运行结果会变吗?"}
    C -->|"会，包括改了常量值"| N["写进升级说明<br/>要求调用方重新编译"]
    C -->|"不会"| D["可以随小版本发布"]
```

**追问链**

1. **已经发布的接口必须加一个方法，怎么办？**
   加成 `default` 方法，旧的实现类不受影响。默认实现要么能正确工作，要么抛 `UnsupportedOperationException` 并在文档里写清楚，不要返回 null 蒙混过去。
2. **数值会调整的常量，怎么对外暴露才不会被内联？**
   提供方法（`Limits.maxItems()`），或者放到配置里。只有永远不会变的值（协议魔数、固定格式串）才适合写成 `public static final` 基本类型常量。
3. **线上报 `NoSuchMethodError`，但本地重新编译一切正常，怎么解释？**
   本地是重新编译过的，类路径上又恰好是新版本。线上是旧 class 配了新 jar，或者反过来。先确认这个类实际从哪个 jar 加载（`-Xlog:class+load`），再看依赖树，排查步骤见[《36 Maven · Git · IDEA》](../07-工程实践与稳定性/36-Maven·Git·IDEA.md)36-02。

**架构师加分点**

兼容性问题不只出现在 jar 上。RPC 和 HTTP 接口、MQ 消息体、Redis 中的序列化对象、数据库表结构，在滚动发布期间都会出现"旧代码读新数据、新代码读旧数据"。通用的做法是**先扩后缩**：第一次发布只新增字段或方法，新旧两套同时可用；等所有调用方迁移完，下一次发布再删除旧的。把"能否和上一个版本同时在线"作为评审的固定问题，比事后排查便宜得多。
