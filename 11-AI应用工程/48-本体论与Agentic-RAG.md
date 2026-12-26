# 48 · 本体论与 Agentic RAG

> 适用岗位：AI 应用开发、知识库平台、知识图谱方向的资深开发和架构师
> 版本基线：演示代码基于 JDK 25；图查询在 Neo4j 5.22 社区版上实测；SHACL 以 2017 年的 W3C 推荐标准为准，SHACL 1.2 到 2026 年 12 月仍是工作草案
> 事实核对：演示代码都在本机运行过，输出原样贴出。服务、团队、故障都是构造的，检索结果和 Agent 的执行过程用固定数据模拟，用来说明方法，不代表真实模型的水平；引用的论文和标准附原始链接
> 相关分类：[《47 知识工程与知识图谱》](47-知识工程与知识图谱.md)（本体入门、抽取、实体对齐、图谱权限）、[《45 RAG》](45-RAG.md)（45-19 讲 Agentic RAG 的基本概念）、[《44 AI Agent》](44-AI-Agent.md)（循环、工具设计、评估）

47-02 讲本体怎么设计，45-19 讲 Agentic RAG 是什么。本类接着往下讲：**本体落地时会卡在哪里，它在 Agent 里到底起什么作用，怎么证明它有用。** 文中的踩坑是业内反复出现的典型模式，不是某家公司的事故复述；时间、人数、比例是经验起点。面试时要换成你自己项目里的真实情况，没做过就说"我会怎么做"。

全篇用同一个例子：公司里有服务、数据库、团队，要回答"db7 出故障，影响哪些服务，该通知谁"。

## 题目索引

| 编号 | 题目 | 难度 |
| --- | --- | --- |
| [48-01](#48-01-已经有表结构数据字典和指标口径了为什么还要本体) | 已经有表结构、数据字典和指标口径了，为什么还要本体？ | ★★ |
| [48-02](#48-02-本体项目为什么常常做成一堆没人用的图第一期该怎么切) | 本体项目为什么常常做成一堆没人用的图？第一期该怎么切？ | ★★★ |
| [48-03](#48-03-owl-和-shacl-差在哪为什么约束写进了-owl脏数据还是进来了) | OWL 和 SHACL 差在哪？为什么约束写进了 OWL，脏数据还是进来了？ | ★★★ |
| [48-04](#48-04-三个部门对客户有三种定义本体怎么收口) | 三个部门对"客户"有三种定义，本体怎么收口？ | ★★★ |
| [48-05](#48-05-数据都在业务库里是搬进图谱还是只做映射) | 数据都在业务库里，是搬进图谱，还是只做映射？ | ★★★ |
| [48-06](#48-06-本体上线以后要改怎么不把下游打挂) | 本体上线以后要改，怎么不把下游打挂？ | ★★★ |
| [48-07](#48-07-只有名词的本体agent-为什么用不起来动作怎么建模) | 只有名词的本体，Agent 为什么用不起来？动作怎么建模？ | ★★★ |
| [48-08](#48-08-本体在-agentic-rag-里到底用在哪几步) | 本体在 Agentic RAG 里到底用在哪几步？ | ★★★ |
| [48-09](#48-09-多跳问题让模型自己一步步搜还是先按本体排好路线) | 多跳问题，让模型自己一步步搜，还是先按本体排好路线？ | ★★★ |
| [48-10](#48-10-agent-怎么判断查够了) | Agent 怎么判断"查够了"？ | ★★★ |
| [48-11](#48-11-图查询返回空是真的没有还是查错了) | 图查询返回空，是真的没有，还是查错了？ | ★★★ |
| [48-12](#48-12-答案对了过程是错的agentic-rag-怎么评) | 答案对了、过程是错的，Agentic RAG 怎么评？ | ★★★ |
| [48-13](#48-13-怎么证明本体真的有用而不是换个模型就行) | 怎么证明本体真的有用，而不是换个模型就行？ | ★★★ |
| [48-14](#48-14-场景题设计一个故障影响面分析助手) | 场景题：设计一个故障影响面分析助手 | ★★★ |
| [48-15](#48-15-面试官深挖你做的本体项目会从哪里问) | 面试官深挖"你做的本体项目"，会从哪里问？ | ★★★ |

时间紧先练六道：48-01 → 48-02 → 48-08 → 48-11 → 48-13 → 48-15。

## 知识地图

```mermaid
flowchart LR
    ROOT["本体 + Agentic RAG"] --> A["本体落地<br/>为什么要 · 第一期怎么切<br/>推理与校验 · 口径收口"]
    ROOT --> B["本体运行<br/>接业务库 · 版本变更<br/>动作建模"]
    ROOT --> C["Agent 怎么用本体<br/>用在哪几步 · 排路线<br/>查够没有 · 空结果"]
    ROOT --> D["证明价值<br/>轨迹评测 · 消融实验<br/>系统设计 · 项目答辩"]
```

---

## 一、本体怎么落地

### 48-01 已经有表结构、数据字典和指标口径了，为什么还要本体？

> ★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：这是业务方和老板一定会问的问题。看你能不能说出本体多出来的那一块，也看你敢不敢承认有些场景不需要它。

**30 秒版回答**：

表结构说的是数据怎么存，数据字典说的是字段什么意思，指标口径说的是数字怎么算。它们都管不了跨系统的事：三个系统里的服务编号是不是同一个东西，服务和团队之间是什么关系，哪些关系是合法的。本体补的就是这一层，而且是机器能读、能检查的。如果只有一个库、问题都是查数，把数据字典写好就够了，不用上本体。

**深入剖析**

拿"db7 故障要通知谁"来看，每一样东西能帮到哪一步：

| 已有的东西 | 它能告诉你 | 它答不了 |
| --- | --- | --- |
| 表结构 | `cmdb_app` 有个 `owner_id` 字段 | 这个 owner 是人还是团队，管日常还是管故障 |
| 数据字典 | `owner_id` 是"应用负责人工号" | 发布系统里的 `app_code` 和它是不是同一个应用 |
| 指标口径（语义层） | "服务可用率"的分子和分母 | 可用率掉了以后，沿什么关系去找原因 |
| 知识图谱 | 订单服务归交易组，它依赖库存服务 | 这条关系写得对不对，还缺哪些关系 |
| 本体 | 服务必须归一个团队；`USES` 从服务指向数据库；三个系统的编号怎么对应 | 具体数据，它只管规矩 |

可以这样记：**表结构约束一个库，本体约束多个系统之间怎么互相听懂。**

大模型出现以后，这一层多了一个用户。以前跨系统的含义存在老员工脑子里，写 SQL 的人去问一声就行。现在写查询的是模型，它问不了老员工，只能照字段名猜。本体就是把这些口头知识写成模型看得到、代码查得了的形式。

**什么时候不需要：**

- 数据只在一个库里，问题都是"上个月多少单"这类查数。把表注释、示例 SQL 和指标口径写好，走 Text2SQL（45-25）。
- 答案就在某段文档里，用普通 RAG（45-09）。
- 关系只有一两种，而且固定。一张关联表加两个接口就能解决。

**追问链**

1. **本体和语义层会不会重复建设？** 有重叠，都要定义"客户""订单"。做法是语义层管度量（怎么算），本体管对象和关系（是什么、怎么连），名称和编号用同一套。公司已经有成熟的语义层，就从它的维度表里导出对象类型，不要另起一份。
2. **领域驱动设计里的领域模型算不算本体？** 思路很像，都要先统一语言。区别在边界：领域模型服务于一个限界上下文里的代码，允许不同上下文各说各话；本体要解决的正是跨上下文怎么对应。先有清楚的领域模型，做本体会快很多。
3. **用一份 JSON 或 YAML 定义类型和关系，算本体吗？** 面试里可以大方说算，叫"轻量本体"。它没有形式化推理的能力，但类型、关系、约束、定义都有，代码能检查。多数企业内部场景停在这里就够。

**架构师加分点**

- 说服业务方时不要讲"统一语义"，讲一个他昨天刚吃过的亏：同一个问题两个系统给出两个数，或者故障时通知错了人。本体的价值要落在一次具体的损失上。

---

### 48-02 本体项目为什么常常做成一堆没人用的图？第一期该怎么切？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：最能区分做过和没做过的一题。没做过的人讲方法论，做过的人讲范围、负责人和谁在用。

**30 秒版回答**：

失败通常不是建模水平不够，是顺序反了：先花几个月把全公司的概念画全，再去找谁来用。我会倒过来，先找一个每周都有人问、现在答得又慢又错的问题，只建回答它需要的三五个类型。第一期六到八周，必须有一个真实入口在用，比如值班机器人。还要有人对数据负责，关系能自动更新。这三条缺一条，我就不启动。

**深入剖析**

**常见的四种死法：**

| 死法 | 现象 | 根因 | 怎么避开 |
| --- | --- | --- | --- |
| 画全图 | 建了几百个类，半年没上线 | 没有问题来裁剪范围 | 每个类型都要对应到一个能力问题，对不上就删 |
| 没人用 | 有一个漂亮的图谱展示页，访问量每周个位数 | 做成了新系统，要用户专门来看 | 嵌进已有入口：值班群、工单页、Agent 的工具 |
| 没人养 | 上线时准确，三个月后负责人错了一片 | 靠人工录入，组织一调整就过期 | 只收能自动同步的关系；人工维护的要有责任人和复核日期 |
| 没人拍板 | 评审会为"什么是客户"开了六次 | 没有指定谁说了算 | 每个类型有一个业务负责人，争议限期决定，见 48-04 |

**怎么挑第一个场景**，四个条件同时满足再动手：

1. **问得多**：每周至少几十次，能从工单、群消息、检索日志里数出来；
2. **现在答不好**：要翻两三个系统，或者经常答错；
3. **要跨系统走关系**：答案不在一张表、一段原文里；
4. **有现成的标准答案可以对**：历史故障单、审批记录，不用从头标注。

"db7 故障通知谁"就满足这四条。只需要服务、数据库、团队三个类型，`USES`、`DEPENDS_ON`、`OWNED_BY` 三种关系，都能从配置库、调用链和人事系统自动同步。

```mermaid
flowchart TD
    W1["第 1 周<br/>从故障单里数问题<br/>列 20 个能力问题"] --> W2["第 2 周<br/>定三五个类型<br/>写定义和约束"]
    W2 --> W4["第 3～4 周<br/>接自动同步的来源，跑校验"]
    W4 --> G{"历史故障回放<br/>通知名单对得上吗？"}
    G -->|对不上| FIX["查是缺关系、<br/>数据错还是定义错"]
    FIX --> W4
    G -->|对得上| W6["第 5～6 周<br/>接进值班入口，灰度"]
    W6 --> W8["第 7～8 周<br/>看使用次数和误通知率，<br/>决定扩、改还是停"]
```

中间那个回放很关键：拿过去半年的故障单，用本体算一遍"该通知谁"，和当时实际通知的人对比。它同时检验了建模、数据和业务价值，而且不用等下一次故障。

**追问链**

1. **老板要求一开始就做全公司的，怎么办？** 分两层回答。公共的编号和命名规则可以全公司先定，成本低。类型和关系按场景长，第一个场景跑通后，第二个场景会自然复用"服务""团队"。用复用率说话：第二个场景有多少类型是现成的。
2. **团队里要不要专门请本体工程师？** 企业内部场景通常不用。更缺的是一个懂业务、能拍板的人，加一个会做数据同步的后端。医疗、金融监管这类要对接行业标准本体的，才需要专业的人。
3. **能不能直接用行业现成的本体？** 先查，能借就借定义和编号，不要整本搬进来。行业本体覆盖面大，常常几千个类，你用得到的可能只有几十个。做法是挑一小块引用，自己的扩展放在自己的命名空间里。
4. **第一期结束时，什么情况应该停？** 三种：入口上线一个月没人用；关系的更新必须靠人录；回放发现瓶颈在源数据，配置库本身就错了一半。第三种要先治理源数据，本体救不了。

**生产实践 / 踩坑**

- **把组织架构当成稳定的东西**：服务直接挂在"张三"名下，张三一转岗，几十条关系同时失效。关系挂到团队或岗位，人从人事系统实时查。
- **用图谱大屏当验收**：节点越多越好看，但它不说明任何问题能被答对。验收只看能力问题的通过率。

**架构师加分点**

- 立项时就写下停止条件和数据，比如"灰度四周，值班同学主动使用少于每周 20 次就停"。敢写这一条，评审反而更容易过。

---

### 48-03 OWL 和 SHACL 差在哪？为什么约束写进了 OWL，脏数据还是进来了？

> ★★★ ｜ 架构师 ｜ 中频

**考察意图**：很多人把 OWL 的定义域、值域当成数据库的外键和非空约束。答对这题，说明真的跑过，而不是只看过概念图。

**30 秒版回答**：

OWL 是用来推理的，SHACL 是用来校验的。我在 OWL 里写"负责方必须是团队"，数据里却填了张三，推理机不会报错，它会推出"张三也是一个团队"。没填负责方，它也不报错，只当是还不知道。这叫开放世界假设：没写不等于没有。要拦脏数据，得用 SHACL 或者代码校验，它们按手里的数据判断，缺了就是缺了。

**深入剖析**

W3C 的 [OWL 2 入门](https://www.w3.org/TR/owl2-primer/)专门提醒过：OWL 不是数据库框架，也没有办法强制某项信息必须出现；数据库里查不到的事实通常当成假，OWL 里只当成缺失。它还不假设"名字不同就是不同的东西"。

下面用同一份数据、同一句规则"服务由且只由一个团队负责"，按两种语义各跑一遍：

```java
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeSet;

/**
 * 同一份数据、同一句"服务由且只由一个团队负责"，分别按 OWL 的推理语义和 SHACL 的校验语义解释。
 * 只实现了演示要用的几条规则，不是完整的推理机。
 */
public class OpenVsClosedDemo {

    record Fact(String s, String p, String o) {}

    /** 已知的类型 */
    static final Map<String, String> TYPES = Map.of("订单服务", "Service", "库存服务", "Service",
            "报表服务", "Service", "交易组", "Team", "履约组", "Team", "张三", "Person");

    static final List<Fact> FACTS = List.of(
            new Fact("订单服务", "ownedBy", "交易组"),
            new Fact("订单服务", "ownedBy", "履约组"),      // 填了两个负责团队
            new Fact("库存服务", "ownedBy", "张三"));       // 填成了人；报表服务干脆没填

    /** OWL：值域、基数是推理依据，用来推出新事实 */
    static List<String> infer() {
        List<String> out = new ArrayList<>();
        for (String s : new TreeSet<>(TYPES.keySet())) {
            if (!"Service".equals(TYPES.get(s))) continue;
            List<String> owners = FACTS.stream().filter(f -> f.s().equals(s)).map(Fact::o).toList();
            for (String o : owners) {
                if (!"Team".equals(TYPES.get(o))) out.add("INFER  " + o + " is also a Team        (range of ownedBy)");
            }
            if (owners.size() > 1) out.add("INFER  " + String.join(" sameAs ", owners) + "  (ownedBy is functional)");
            if (owners.isEmpty()) out.add("INFER  " + s + " has some unknown owner (missing is not false)");
        }
        return out;
    }

    /** SHACL：同样的规则当成检查项，不满足就报告 */
    static List<String> validate() {
        List<String> out = new ArrayList<>();
        for (String s : new TreeSet<>(TYPES.keySet())) {
            if (!"Service".equals(TYPES.get(s))) continue;
            List<String> owners = FACTS.stream().filter(f -> f.s().equals(s)).map(Fact::o).toList();
            if (owners.size() != 1) out.add("VIOLATION  " + s + " ownedBy count=" + owners.size() + ", expected 1");
            for (String o : owners) {
                if (!"Team".equals(TYPES.get(o))) {
                    out.add("VIOLATION  " + s + " ownedBy " + o + " is " + TYPES.get(o) + ", expected Team");
                }
            }
        }
        return out;
    }

    public static void main(String[] args) {
        System.out.println("[open world, infer]");
        infer().forEach(System.out::println);
        System.out.println("[closed world, validate]");
        validate().forEach(System.out::println);
    }
}
```

本机运行输出（JDK 25）：

```text
[open world, infer]
INFER  张三 is also a Team        (range of ownedBy)
INFER  报表服务 has some unknown owner (missing is not false)
INFER  交易组 sameAs 履约组  (ownedBy is functional)
[closed world, validate]
VIOLATION  库存服务 ownedBy 张三 is Person, expected Team
VIOLATION  报表服务 ownedBy count=0, expected 1
VIOLATION  订单服务 ownedBy count=2, expected 1
```

三处脏数据，推理那一边一条都没报，还推出了三条新"事实"。最危险的是第三条：一个服务填了两个团队，推理结果是**两个团队是同一个团队**，之后所有挂在交易组名下的东西，都会同时算到履约组头上。

想让 OWL 报出矛盾也有办法：声明"人"和"团队"互不相交，声明交易组和履约组是不同的个体。这时推理机会判定整份数据不一致。但它解决不了"漏填"，而且一处矛盾就会让整个推理结果不可用，不适合拿来做日常的数据检查。

**分工：**

| 要做的事 | 用什么 | 例子 |
| --- | --- | --- |
| 必填、数量、取值范围、两端类型 | SHACL 或代码校验 | 服务必须有一个负责团队 |
| 从已知推出未知 | OWL 或规则 | A 依赖 B、B 依赖 C，推出 A 间接依赖 C |
| 给类型分层，查父类时带出子类 | 最简单的子类推理就够 | 查"存储"时带出 MySQL 和 Redis |
| 跨机构交换、复杂的概念分类 | OWL | 医疗术语、行业监管 |

顺序也有讲究：**先校验，再推理。** 脏数据进了推理，一条错会变成一片错。

**追问链**

1. **企业内部项目，OWL 用到什么程度？** 多数用到子类关系、传递关系就够了，甚至可以在写入时直接算好存下来。需要完整推理机的场景很少，上之前先问清楚：哪个能力问题没有推理就答不出来。
2. **推理出来的关系和原始关系要分开存吗？** 要。打上"推导"标记，记下由哪几条推出来。源头改了，才知道要撤掉哪些推导结果，和 47-15 的溯源是同一套机制。
3. **校验不通过的数据怎么处理？** 分两档。会让结论出错的（类型错、两个负责人）进隔离区，不进图谱；只是不完整的（缺负责人）放进来，但打上缺失标记，让回答时能说"这个服务没有登记负责人"。全部拒绝的话，用户只会觉得图谱里什么都没有。
4. **用的是 Neo4j，没有 SHACL 怎么办？** 把约束写成一份配置，写入前用代码检查，做法见 47-06。Neo4j 的 neosemantics 插件也能校验一部分 SHACL，用之前先核对它支持的版本和约束范围。

**生产实践 / 踩坑**

- **乱用 `owl:sameAs`**：觉得两个系统里的"客户"差不多，就连了一条 `sameAs`。它的意思是两边完全是同一个东西，所有属性互相继承，而且会一路传递，几条宽松的连接就能把不相干的实体粘成一团。只是相近，用 48-04 讲的 `skos:closeMatch`。

---

### 48-04 三个部门对"客户"有三种定义，本体怎么收口？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：本体落地最耗时间的不是技术，是这件事。看你会不会逼大家统一成一个定义，也看你有没有让争论结束的办法。

**30 秒版回答**：

不强行统一。先把三个定义都写出来，配上各自的例子，通常会发现说的根本是三样东西：签约主体、下单账号、收货的人。那就建三个类型，各用各的名字，再用关系连起来。真正同一个东西、只是叫法不同的，才合并，留一个主编号。"客户"这个词本身不当类型用，只当同义词，Agent 遇到它要先判断问的是哪一个。

**深入剖析**

**第一步，用反例把定义逼清楚。** 不要问"你们的客户是什么"，每个人都会说得差不多。拿具体的例子问"这个算不算"：

| 例子 | 销售 | 交易 | 物流 |
| --- | --- | --- | --- |
| 签了合同、还没下过单的公司 | 算 | 不算 | 不算 |
| 员工用公司账号下单 | 算公司 | 算这个账号 | 算收货的员工 |
| 已注销的账号 | 算，合同还在 | 不算 | 有在途包裹就算 |

三行问完，分歧就清楚了：销售说的是**签约主体**，交易说的是**购买账号**，物流说的是**收货人**。

```mermaid
flowchart TD
    W["用户说：客户"] --> D{"问的是哪一个？<br/>看上下文和提问人"}
    D --> P["签约主体 Party<br/>负责人：销售运营"]
    D --> A["购买账号 Account<br/>负责人：交易"]
    D --> R["收货人 Recipient<br/>负责人：物流"]
    P -->|HAS_ACCOUNT| A
    A -->|SHIPS_TO| R
```

**第二步，两个系统的概念要对应，按把握程度选关系。** W3C 的 [SKOS](https://www.w3.org/TR/skos-reference/) 把这件事分得很细，不用 RDF 也可以借它的分法：

| 关系 | 意思 | 能不能传递 | 什么时候用 |
| --- | --- | --- | --- |
| `skos:exactMatch` | 可以放心互换 | 能 | 两个系统的"省份"编码 |
| `skos:closeMatch` | 某些检索场景里可以互换 | **不能**，标准特意这么定，防止误差累积 | CRM 的"客户"和工单系统的"提单公司" |
| `skos:broadMatch` | 对方的范围更大 | 不能 | "企业客户"对"客户" |
| `owl:sameAs` | 就是同一个个体 | 能，而且所有属性都共享 | 只用在确认过的同一实体，见 47-07 |

**第三步，让争论能结束。** 每个类型定一个负责人，争议给一个期限，到期由负责人决定。决定连同反例一起写进定义里，下一个人再问，直接看反例。

**追问链**

1. **用户问"客户有多少"，Agent 怎么办？** 先看提问人所在的部门和上下文；还判断不了，就反问一句，给出三个选项。直接挑一个回答的话，要把口径写在答案里："按签约主体统计，共 320 家"。
2. **两个负责人都不让步怎么办？** 说明可能真的是两个概念。拆成两个类型，各自负责，比勉强合成一个谁都不满意的定义好。合并以后再拆，代价大得多。
3. **定义写得很清楚，模型还是分错怎么办？** 看错在哪一对上。通常是两个类型的正例太像，加上"容易混淆的反例"比加长定义有效。还分不清的，可能人也分不清，拿两个人标同一批数据，看一致率（45-31）。
4. **同义词放在哪里维护？** 放在本体里，和类型挂在一起，检索的查询改写、实体链接、抽取的归一表都从这里取。三个地方各维护一份，很快就对不上。

**生产实践 / 踩坑**

- **造一个大而全的"客户"类型**：为了照顾三个部门，塞进六十个属性，大部分为空，还有三个"状态"字段意思各不相同。看到同一个类型里有一批属性总是一起为空，就该拆了。

---

## 二、本体怎么运行

### 48-05 数据都在业务库里，是搬进图谱，还是只做映射？

> ★★★ ｜ 架构师 ｜ 中频

**考察意图**：看你知不知道本体可以不带数据，也看你能不能按新鲜度、查询方式和源库压力来选，而不是默认"全量导入图数据库"。

**30 秒版回答**：

两种都行，也常常混着用。搬进图谱，多跳查询快，能存抽取出来的知识，代价是要同步，会有延迟。只做映射，数据留在原库，查询时翻译成 SQL，永远是最新的，代价是压力落在源库上，跳数一多就慢。我的分法是：关系和编号搬进来，变化快的状态和明细留在原处，用工具现查。

**深入剖析**

"只做映射"有成熟的标准。W3C 的 [R2RML](https://www.w3.org/TR/r2rml/) 用来描述关系表怎么对应到本体，标准里写明，实现方可以把数据导出来，也可以只提供虚拟访问。开源的 [Ontop](https://ontop-vkg.org/guide/) 走的是虚拟这条路：把 SPARQL 翻译成 SQL，交给原来的数据库执行。

| 比较项 | 搬进图谱 | 只做映射 |
| --- | --- | --- |
| 新鲜度 | 有同步延迟，还要对账 | 和源库一致 |
| 多跳查询 | 快，跳数多也能写 | 翻译成多表连接，跳数一多就慢 |
| 源库压力 | 只有同步时有 | 每次查询都有，要限流或走只读副本 |
| 文档里抽取的知识 | 能存 | 存不了，源库里没有 |
| 权限 | 要把源系统的权限同步过来（47-16） | 仍要自己控制，翻译层通常用一个服务账号 |
| 适合 | 关系分析、影响面 | 源库规范、跳数少、必须实时 |

**按数据的特点分，不按系统分：**

| 数据 | 放哪里 | 理由 |
| --- | --- | --- |
| 服务依赖、归属这类关系 | 搬进图谱 | 要多跳遍历，变化以天计 |
| 各系统编号的对应关系 | 搬进图谱 | 所有查询都要先过它 |
| 当前告警、库存数量 | 不搬，用工具查 | 几秒就变，搬进来就是过期数据 |
| 日志、订单明细 | 不搬，图里只留编号 | 量大，没有遍历价值 |
| 从文档抽取的原因、措施 | 搬进图谱，带来源 | 只存在于抽取结果里 |

对 Agent 来说，两类数据用起来是一样的：先在图谱里走关系，拿到编号，再用编号去调实时接口。

**追问链**

1. **怎么防止有人把越来越多的字段搬进图谱？** 立一条规则：不参与遍历、不参与过滤的字段不进图。每个属性登记用在哪个能力问题上，季度清理一次没人用的。
2. **图谱和实时接口的结果对不上，信谁？** 状态信实时接口，关系信图谱，并且在回答里写清各自的时间。同一个关系两边都有且不一致，说明同步出了问题，记一条对账异常。
3. **源库的表设计很乱，映射写不出来怎么办？** 先在中间建一层整理过的视图，映射对着视图写。这一层顺带挡住了源库改表的影响。
4. **没有配置库，依赖关系从哪来？** 从运行数据里推：调用链、网关日志、数据库连接来源。它只能证明"发生过调用"，一个月才跑一次的任务会漏，所以要标来源和最后一次观察到的时间。

---

### 48-06 本体上线以后要改，怎么不把下游打挂？

> ★★★ ｜ 架构师 ｜ 中频

**考察意图**：47-02 讲了要当接口变更来管，这题问具体怎么管。重点在两处：怎么知道谁在用，以及"名字没变、意思变了"这种最隐蔽的变更。

**30 秒版回答**：

本体当代码管：放进仓库，改动走评审，流水线自动比对新旧版本。删除、改名、换两端类型、可选变必填，都算不兼容，要先查使用登记，看哪些工具、报表、抽取任务会受影响。最危险的是名字没变、意思变了，机器跑得通，答案是错的，所以意思变了必须换新名字。不兼容的改动先新旧并存，下游迁完再下线。

**深入剖析**

下面是发布门禁的最小实现。新版做了四处改动：`OWNED_BY` 改了含义还变成必填，`USES` 改名成 `USES_STORE`，新增了 `CHANGED_BY`：

```java
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.TreeSet;

/** 本体发布前的兼容性门禁：对比两个版本，再查使用登记表，列出会被影响的下游 */
public class OntologyChangeGateDemo {

    /** 一个关系的定义；required 表示源端必须填 */
    record Rel(String from, String to, boolean required, String meaning) {}

    record Finding(boolean breaking, String relation, String reason) {}

    static final Map<String, Rel> V1 = Map.of(
            "OWNED_BY", new Rel("Service", "Team", false, "日常维护的团队"),
            "DEPENDS_ON", new Rel("Service", "Service", false, "运行时调用"),
            "USES", new Rel("Service", "Database", false, "读写数据库"));

    static final Map<String, Rel> V2 = Map.of(
            "OWNED_BY", new Rel("Service", "Team", true, "承担故障责任的团队"),
            "DEPENDS_ON", new Rel("Service", "Service", false, "运行时调用"),
            "USES_STORE", new Rel("Service", "Database", false, "读写数据库"),
            "CHANGED_BY", new Rel("Service", "Change", false, "变更记录"));

    /** 使用登记：谁在用哪个关系。来自查询模板、工具定义和抽取配置的自动扫描 */
    static final Map<String, List<String>> USAGE = Map.of(
            "OWNED_BY", List.of("tool:find_owner", "extractor:wiki-v3"),
            "USES", List.of("tool:impact_of_database", "report:db-capacity"),
            "DEPENDS_ON", List.of("tool:impact_of_service"));

    static List<Finding> diff() {
        List<Finding> out = new ArrayList<>();
        TreeSet<String> names = new TreeSet<>(V1.keySet());
        names.addAll(V2.keySet());
        for (String n : names) {
            Rel a = V1.get(n), b = V2.get(n);
            if (a == null) { out.add(new Finding(b.required(), n, "added")); continue; }
            if (b == null) { out.add(new Finding(true, n, "removed or renamed")); continue; }
            if (!a.from().equals(b.from()) || !a.to().equals(b.to())) out.add(new Finding(true, n, "endpoint type changed"));
            if (!a.required() && b.required()) out.add(new Finding(true, n, "optional -> required"));
            if (!a.meaning().equals(b.meaning())) out.add(new Finding(true, n, "meaning changed, needs a new name"));
        }
        return out;
    }

    public static void main(String[] args) {
        Map<String, List<String>> affected = new TreeMap<>();
        for (Finding f : diff()) {
            System.out.printf("%-8s %-11s %s%n", f.breaking() ? "BREAKING" : "OK", f.relation(), f.reason());
            if (f.breaking()) affected.put(f.relation(), USAGE.getOrDefault(f.relation(), List.of()));
        }
        affected.forEach((r, users) -> System.out.println("affected by " + r + ": " + users));
        System.out.println(affected.isEmpty() ? "gate=PASS"
                : "gate=BLOCK, migrate or approve " + affected.size() + " relations");
    }
}
```

本机运行输出（JDK 25）：

```text
OK       CHANGED_BY  added
BREAKING OWNED_BY    optional -> required
BREAKING OWNED_BY    meaning changed, needs a new name
BREAKING USES        removed or renamed
OK       USES_STORE  added
affected by OWNED_BY: [tool:find_owner, extractor:wiki-v3]
affected by USES: [tool:impact_of_database, report:db-capacity]
gate=BLOCK, migrate or approve 2 relations
```

`OWNED_BY` 从"日常维护的团队"改成"承担故障责任的团队"，类型、方向都没动，任何结构检查都会放行。但 `find_owner` 工具从此会给出另一批人。演示里能查出来，是因为把含义也当成了比对的一部分：**定义文字一变就拦下来，由人判断是改错别字还是改了意思。**

生物医学领域维护了二十多年的公共本体，规矩也是这样：[OBO Foundry 的原则](https://obofoundry.org/principles/fp-019-term-stability.html)要求，如果改定义会让一个术语指向不同的东西，就必须新建术语、用新编号，旧的考虑废弃，并且告诉使用者该换成什么。

**一次改名的完整过程：**

```mermaid
flowchart TD
    A["新增 USES_STORE<br/>旧名标记废弃"] --> B["双写<br/>两个名字都有数据"]
    B --> C["按登记表<br/>逐个迁移下游"]
    C --> D{"旧名连续<br/>两周没人查？"}
    D -->|还有| C
    D -->|没有| E["停双写<br/>删旧关系"]
```

**使用登记表靠自动扫描，不靠人填。** 来源有四处：查询模板、工具定义、抽取配置、最近 30 天的查询日志。只有日志能抓到临时脚本和没登记的调用方。

**追问链**

1. **Agent 的提示词和工具说明里写着旧关系名，怎么发现？** 工具说明从本体生成，不手写。提示词里引用类型和关系时用占位符，发布时填入。再加一条检查：扫描提示词里出现的大写关系名，在本体里找不到就报错。
2. **历史数据要不要重抽？** 看改动类型。改名用脚本迁移。含义变了不能改名了事，旧数据是按旧含义标的，要重新抽取或者人工复核，迁完之前旧数据留在旧关系名下。
3. **每条数据要记本体版本吗？** 要，记版本号和抽取器版本。出问题时能一句话查出"哪些数据是按 v1 抽的"。
4. **多个团队都要改本体，怎么分权？** 公共层严，要架构评审；各业务自己命名空间里的松，自己的负责人批就行。别的团队开始用了某个业务的类型，再把它升到公共层。

---

### 48-07 只有名词的本体，Agent 为什么用不起来？动作怎么建模？

> ★★★ ｜ 架构师 ｜ 中频

**考察意图**：传统本体只描述"有什么"，Agent 还要"能做什么"。看你能不能把动作、前置条件和权限也放进模型，并且说清哪些由代码把关。

**30 秒版回答**：

只有对象和关系，Agent 能查，但不知道能做什么。我会把动作也建进去：对哪类对象、要什么参数、什么状态下允许、谁能做、做完改变什么、能不能撤销。工具定义从这里生成，Agent 看到的就是当前对象上允许的动作。但判断能不能执行的是服务端代码，不是模型，模型看到动作不等于有权限做。

**深入剖析**

Palantir 的 Ontology 是这个思路的代表：除了对象类型和关系类型，还有[动作类型](https://www.palantir.com/docs/foundry/action-types/overview/)，把一组修改定义成一个事务，带参数、校验和副作用。不用它的产品，也可以借这个分法。

```yaml
# 示意配置：动作和对象、关系放在同一份本体里
action: SwitchDatabasePrimary
target: Database                     # 作用在哪类对象上
parameters:
  standby: {type: Database, constraint: "target.standbys contains standby"}
  reason:  {type: string, required: true}
preconditions:                       # 不满足就不能执行，由服务端检查
  - "target.status == 'DEGRADED'"
  - "standby.replicationLagSeconds < 5"
allowed_roles: [dba-oncall]
effects:                             # 执行成功后图谱里会变什么
  - "target.primary = standby"
  - "create Change linked to target by CHANGED_BY"
risk: high                           # high 必须人工确认
reversible: true
```

**它在运行时起四个作用：**

```mermaid
flowchart TD
    A["Agent 定位到对象 db7"] --> B["查本体<br/>Database 上有哪些动作"]
    B --> C["按当前状态和用户角色过滤"]
    C --> D["模型只看到可用的动作，<br/>选一个并填参数"]
    D --> E{"服务端重新检查<br/>状态、权限、参数"}
    E -->|不通过| F["返回哪条不满足，<br/>让模型换方案或上报"]
    E -->|通过，风险高| G["人工确认"]
    E -->|通过，风险低| H["执行，幂等键防重复"]
    G --> H
    H --> I["写回图谱：变更记录"]
```

- **缩小选择范围**：几百个工具里，和当前对象有关的可能只有五六个，比 44-42 的工具检索更准，因为依据是类型，不是文字相似度。
- **给出前后关系**：动作的结果正好满足另一个动作的前置条件，Agent 可以据此排步骤。
- **留下痕迹**：动作自动产生"变更"节点，下次问"db7 为什么切换"就查得到。
- **两次检查**：第一次过滤是为了让模型少犯错，第二次才是安全边界。两次之间状态可能已经变了，所以第二次不能省。

**追问链**

1. **这和直接给 Agent 一堆工具有什么区别？** 工具是一个个孤立的函数，前置条件写在说明文字里，靠模型遵守。动作建模后，条件是代码能检查的，还和对象的状态连在一起。工具不到十个、没有写操作，就不用这么做。
2. **前置条件写成表达式，会不会变成一套规则引擎？** 会有这个趋势，要刹住。只允许比较状态和属性；要调用外部服务、要算复杂逻辑的，写成代码里的一个校验方法，本体里只引用它的名字。
3. **高风险动作怎么确认？** 给人看的是结构化的变更内容：对象、从什么变成什么、影响哪些服务（从图谱算出来的），不是模型写的一段说明。见 44-15。
4. **执行到一半失败了，图谱要不要写？** 先执行再写图谱，写入用事件触发，失败可以重放。图谱是派生数据，不拿它当执行结果的依据。

---

## 三、Agent 怎么用本体

### 48-08 本体在 Agentic RAG 里到底用在哪几步？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：很多人会说"用本体增强检索"，再问用在哪一行代码就说不出来。这题要的是具体的位置，和每个位置防住了什么错误。

**30 秒版回答**：

我用在五个地方。理解问题时，用它的同义词把"订单主库"认成 db7。排步骤时，用类型之间的关系决定先查什么后查什么。发查询前，用它检查方向和类型对不对。判断够不够时，用它列出还缺哪几项。生成回答时，用它核对结论里的关系是不是真的查到过。共同点是：模型负责提议，本体加代码负责检查，不是把整份本体塞进提示词。

**深入剖析**

```mermaid
flowchart TD
    Q["db7 出故障，该通知谁？"] --> S1["① 理解<br/>db7 是 Database<br/>要找 Team"]
    S1 --> S2["② 排路线<br/>数据库 ← 服务<br/>← 上游服务 → 团队"]
    S2 --> S3["③ 查之前检查<br/>方向、类型、关系名"]
    S3 --> T["图查询、文档检索<br/>实时接口"]
    T --> S4{"④ 够了吗<br/>还缺哪一项"}
    S4 -->|缺| S2
    S4 -->|齐了，或预算用完| S5["⑤ 核对结论<br/>每条关系都有出处"]
    S5 --> A["回答 + 依据 + 没查到的部分"]
```

| 位置 | 没有本体时常见的错 | 本体给什么 | 谁来执行 |
| --- | --- | --- | --- |
| ① 理解 | "订单主库"搜不到 db7 | 同义词、类型定义 | 词典匹配优先，匹配不上再让模型选 |
| ② 排路线 | 只查直接使用的服务，漏了上游 | 类型之间能走的关系 | 代码列候选，模型挑，48-09 |
| ③ 检查查询 | 方向写反，返回空 | 关系两端的类型 | 纯代码，48-11 |
| ④ 够不够 | 搜到一段像样的文字就开始答 | 这类问题必须回答的几项 | 代码记录，模型填，48-10 |
| ⑤ 核对结论 | 把"会收到通知"说成"负责" | 关系的定义和反例 | 代码查出处，模型核对含义 |

**给模型看多少本体，是效果的关键。** 整份放进去，几百个类型会淹没真正有用的那几个，每一轮还都要付这笔钱。做法是按问题取一小块：识别出涉及的类型，取它们周围一两跳以内的关系，每个关系带一句完整的例句。

```text
Types: Database, Service, Team
Service -USES-> Database        e.g. 库存服务 读写 db7
Service -DEPENDS_ON-> Service   e.g. 订单服务 调用 库存服务（箭头指向被依赖的一方）
Service -OWNED_BY-> Team        e.g. 订单服务 由 交易组 日常维护
Aliases: 订单主库 = db7
```

**追问链**

1. **五个位置，只能先做一个，做哪个？** 做 ③。它是纯代码，不增加模型调用，拦住的又是最隐蔽的错：查询能跑、结果为空、Agent 当成"没有"。
2. **没有图谱，只有文档，本体还有用吗？** 有。① 和 ④ 都不依赖图谱：同义词能改善召回，必答项能防止答一半。块的元数据里标上提到了哪些实体，还能按类型过滤。
3. **这样做会不会把 Agent 变回了固定流水线？** 不会。路线怎么选、关键词怎么写、结果怎么理解，仍然由模型决定。本体管的是不能错的部分。问题类型固定、路线也固定的，本来就该写成固定流程（45-19）。
4. **延迟增加多少？** ①③⑤ 里的代码部分是内存计算，可以忽略。增加的主要是 ② 的一次模型调用，和 ④ 引出来的额外检索。后者会延长时间，但那是本来就该查的。

**架构师加分点**

- 把这五步做成一个独立的检索服务，Agent 只看到"查影响面""查负责人""搜文档"几个工具。换模型、换 Agent 框架时，本体这一层不用动。

---

### 48-09 多跳问题，让模型自己一步步搜，还是先按本体排好路线？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：看你能不能说清两种方式各自会在哪里出错，而不是笼统地说"规划更好"。

**30 秒版回答**：

看这个问题的关系在不在本体里。在，就先排路线：从起点类型到终点类型，本体能列出所有走法，模型挑一条，代码逐跳执行，每一跳漏了谁都看得见。不在，比如"这次故障和上次像不像"，就让模型边搜边想。前者胜在能说清找全了没有，后者胜在灵活。实际系统两种都要，先尝试排路线，排不出来再自由搜。

**深入剖析**

边搜边想的代表是 [IRCoT](https://arxiv.org/abs/2212.10509)：推理一步、检索一次，用上一步的结果决定下一步搜什么。论文在四个多跳问答数据集上，用 GPT-3 时检索指标最多提高 21 个百分点，问答最多提高 15 个百分点。它解决了"不查 A 就不知道该查 B"，但有两个问题它自己发现不了：某一跳漏了结果，和走了一条看着通、意思却不对的路。

下面演示先排路线。第一部分在类型图上列出从数据库到团队的所有走法，第二部分执行选中的那条：

```java
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

/** 先在本体（类型图）上排路线，再到数据上逐跳执行；每一跳都报告走丢了谁 */
public class TypedPlanDemo {

    /** 本体里的关系。reverse 表示逆着箭头走 */
    record Step(String rel, boolean reverse, String from, String to) {
        @Override public String toString() { return (reverse ? "<-" : "-") + rel + (reverse ? "- " : "-> ") + to; }
    }

    record Edge(String s, String rel, String o) {}

    static final List<Step> SCHEMA = List.of(
            new Step("USES", false, "Service", "Database"),
            new Step("DEPENDS_ON", false, "Service", "Service"),
            new Step("OWNED_BY", false, "Service", "Team"),
            new Step("RUNS_IN", false, "Database", "Region"),
            new Step("LOCATED_IN", false, "Team", "Region"));

    static final List<Edge> DATA = List.of(
            new Edge("库存服务", "USES", "db7"), new Edge("报表服务", "USES", "db7"),
            new Edge("订单服务", "DEPENDS_ON", "库存服务"), new Edge("营销服务", "DEPENDS_ON", "订单服务"),
            new Edge("库存服务", "OWNED_BY", "供应链组"), new Edge("订单服务", "OWNED_BY", "交易组"),
            new Edge("营销服务", "OWNED_BY", "增长组"),
            new Edge("db7", "RUNS_IN", "上海"), new Edge("供应链组", "LOCATED_IN", "上海"), new Edge("会务组", "LOCATED_IN", "上海"));

    /** 类型图上的广度优先搜索：列出从起点类型到终点类型、不重复经过同一类型的所有路线 */
    static List<List<Step>> plans(String from, String to, int maxHops) {
        List<List<Step>> found = new ArrayList<>();
        Deque<List<Step>> queue = new ArrayDeque<>(List.of(List.of()));
        while (!queue.isEmpty()) {
            List<Step> path = queue.poll();
            String at = path.isEmpty() ? from : path.getLast().to();
            if (at.equals(to)) { found.add(path); continue; }
            if (path.size() == maxHops) continue;
            Set<String> seen = new TreeSet<>(Set.of(from));
            path.forEach(s -> seen.add(s.to()));
            for (Step s : SCHEMA) {
                for (Step d : List.of(s, new Step(s.rel(), true, s.to(), s.from()))) {
                    if (!d.from().equals(at) || seen.contains(d.to())) continue;
                    List<Step> next = new ArrayList<>(path);
                    next.add(d);
                    queue.add(next);
                }
            }
        }
        return found;
    }

    static Set<String> hop(Set<String> from, String rel, boolean reverse) {
        Set<String> out = new TreeSet<>();
        for (Edge e : DATA) {
            if (e.rel().equals(rel) && from.contains(reverse ? e.o() : e.s())) out.add(reverse ? e.s() : e.o());
        }
        return out;
    }

    public static void main(String[] args) {
        System.out.println("candidate plans, Database => Team:");
        plans("Database", "Team", 3).forEach(p -> System.out.println("  Database " + p));

        Set<String> services = new TreeSet<>(hop(Set.of("db7"), "USES", true));
        System.out.println("hop 1 USES reversed:       " + services);
        Set<String> frontier = services;
        for (int i = 1; !(frontier = hop(frontier, "DEPENDS_ON", true)).isEmpty() && services.addAll(frontier); i++) {
            System.out.println("closure " + i + " DEPENDS_ON rev.: " + frontier);
        }
        Map<String, Set<String>> owners = new TreeMap<>();
        services.forEach(s -> owners.put(s, hop(Set.of(s), "OWNED_BY", false)));
        owners.forEach((s, t) -> System.out.println("hop 2 OWNED_BY: " + s + " -> " + (t.isEmpty() ? "MISSING" : t)));
        System.out.println("complete=" + owners.values().stream().noneMatch(Set::isEmpty));
    }
}
```

本机运行输出（JDK 25）：

```text
candidate plans, Database => Team:
  Database [<-USES- Service, -OWNED_BY-> Team]
  Database [-RUNS_IN-> Region, <-LOCATED_IN- Team]
hop 1 USES reversed:       [库存服务, 报表服务]
closure 1 DEPENDS_ON rev.: [订单服务]
closure 2 DEPENDS_ON rev.: [营销服务]
hop 2 OWNED_BY: 库存服务 -> [供应链组]
hop 2 OWNED_BY: 报表服务 -> MISSING
hop 2 OWNED_BY: 营销服务 -> [增长组]
hop 2 OWNED_BY: 订单服务 -> [交易组]
complete=false
```

三个地方值得讲：

1. **第二条候选路线是个陷阱**：db7 在上海，会务组也在上海，于是"db7 → 上海 → 会务组"也走得通。图上连得通，不等于业务上有意义。只看最短路径会让两条打平，**选哪条要靠关系的定义**，这一步交给模型，或者给能力问题配好固定路线。
2. **只走一跳会漏掉两个服务**。订单服务和营销服务不直接用 db7，是沿依赖关系往上找出来的。边搜边想的 Agent 经常查到库存服务就收工。
3. **报表服务没有登记负责人，结果标成了 `MISSING`**。这条信息和找到的三个团队同样重要：值班的人知道还有一个服务没通知到。自由搜索通常只会列出三个团队，不提漏了谁。

**怎么选：**

| 问题 | 方式 |
| --- | --- |
| 影响面、归属、上下游，关系都在本体里 | 固定路线，写成一个工具，连模型都不用挑 |
| 关系在本体里，但组合不固定 | 代码列候选，模型挑，代码执行 |
| 关系只在文字里，本体没有 | 边搜边想，加检索次数上限 |
| 一半一半："影响了谁，以前怎么处理的" | 前半走路线，拿到实体名，后半用实体名搜文档 |

**追问链**

1. **候选路线太多怎么办？** 限制跳数，一般不超过 3；禁止经过"城市""状态"这类谁都连得上的类型；给每种关系标上能不能用于影响分析。还是多，说明本体里有太多含义不清的关系。
2. **路线排错了，怎么在执行中发现？** 每一跳都检查两件事：结果数是不是异常，比如 0 个或者几千个；结果的类型对不对。异常就停下来换下一条候选，把原因告诉模型。
3. **能不能训练模型自己学会搜？** 可以。[Search-R1](https://arxiv.org/abs/2503.09516) 用强化学习训练模型在推理中自己决定什么时候搜、搜什么，论文在七个问答数据集上报告，相对 RAG 基线，Qwen2.5-7B 的成绩提升 41%。但它要有大量带答案的题、训练资源和一套模型维护流程，多数企业团队先把工具和路线做好更划算。
4. **并行查行不行？** 同一跳里的多个实体可以并行，跳与跳之间有依赖，不行。并行要设上限，避免一次影响面查询打满图数据库的连接。

**生产实践 / 踩坑**

- **传递闭包没设停止条件**：服务之间互相依赖形成环，查询一直转。演示里用"没有新增服务就停"来收尾，线上还要加跳数和节点数上限，触发上限时在结果里写明"只展开了 5 层"。

---

### 48-10 Agent 怎么判断"查够了"？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：45-19 讲了怎么防止停不下来，这题问反方向：停得太早，答了一半还很自信。看你有没有比"让模型自己判断"更可靠的办法。

**30 秒版回答**：

不能只问模型"够了吗"，它看到一段相关的文字就容易说够。我的做法是先把问题拆成必须回答的几项，比如根因、影响、负责人，每一项单独记状态：没查、查到了、换过来源还是查不到。还有没查的就继续；全部有了结论才停。查不到的也算结论，要在回答里写出来。同时设总次数上限，防止一直查。

**深入剖析**

"相关"不等于"够"。Google 的论文 [Sufficient Context](https://arxiv.org/abs/2411.06037) 专门研究了这件事：上下文不够时，能力强的模型往往不是拒答，而是给出错误答案。它也发现，上下文不够时模型仍有 35%～62% 的情况能答对，所以"不够"不能直接等于拒答，要和置信度一起看。

下面比较三种停止策略。每轮查到什么是写死的，只看停下来的时候知道些什么：

```java
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/** 三种停止策略跑同一个问题。每轮检索到什么是写死的，只比较"什么时候停、停下来时知道什么" */
public class EvidenceSlotDemo {

    /** 问题：昨天订单服务故障的根因是什么，影响了哪些服务，谁负责跟进？ */
    enum Slot { ROOT_CAUSE, IMPACT, OWNER }

    enum State { OPEN, FILLED, EXHAUSTED }

    /** 一次检索的结果：填上了哪个槽位（null 表示没有新证据）、结论和出处 */
    record Hit(Slot slot, String value, String source) {}

    static final Hit NOTHING = new Hit(null, "", "");

    /** 不看槽位时，模型按"和问题最像"的顺序搜，前两轮都在找根因 */
    static final List<Hit> FREE_ORDER = List.of(new Hit(Slot.ROOT_CAUSE, "db7 主从切换", "变更单 C-118"),
            NOTHING, NOTHING, new Hit(Slot.IMPACT, "营销服务", "调用关系图"));

    /** 按槽位搜：第一次没有就换一个来源再试一次。负责人在两个来源里都查不到 */
    static final Map<Slot, List<Hit>> BY_SLOT = Map.of(
            Slot.ROOT_CAUSE, List.of(new Hit(Slot.ROOT_CAUSE, "db7 主从切换", "变更单 C-118")),
            Slot.IMPACT, List.of(NOTHING, new Hit(Slot.IMPACT, "营销服务", "调用关系图")),
            Slot.OWNER, List.of(NOTHING, NOTHING));

    static void report(String policy, int rounds, Map<Slot, String> filled, Map<Slot, State> states) {
        String known = filled.entrySet().stream()
                .map(e -> e.getKey() + "=" + e.getValue()).collect(Collectors.joining(", "));
        String gaps = states == null ? "(not tracked)" : states.entrySet().stream()
                .filter(e -> e.getValue() != State.FILLED).map(e -> e.getKey() + ":" + e.getValue()).toList().toString();
        System.out.printf("%-20s rounds=%d  filled=%d/3  gaps=%s%n    %s%n", policy, rounds, filled.size(), gaps, known);
    }

    static void free(String policy, int maxRounds, int stopAfterIdle) {
        Map<Slot, String> filled = new EnumMap<>(Slot.class);
        int rounds = 0, idle = 0;
        while (rounds < maxRounds && idle < stopAfterIdle) {
            Hit h = FREE_ORDER.get(rounds++);
            if (h.slot() == null) { idle++; continue; }
            idle = 0;
            filled.put(h.slot(), h.value() + " [" + h.source() + "]");
        }
        report(policy, rounds, filled, null);
    }

    static void bySlot(int maxRounds) {
        Map<Slot, String> filled = new EnumMap<>(Slot.class);
        Map<Slot, State> states = new EnumMap<>(Slot.class);
        int rounds = 0;
        for (Slot slot : Slot.values()) {
            states.put(slot, State.OPEN);
            for (Hit h : BY_SLOT.get(slot)) {
                if (rounds == maxRounds || states.get(slot) == State.FILLED) break;
                rounds++;
                if (h.slot() == slot) {
                    filled.put(slot, h.value() + " [" + h.source() + "]");
                    states.put(slot, State.FILLED);
                }
            }
            if (states.get(slot) == State.OPEN && rounds < maxRounds) states.put(slot, State.EXHAUSTED);
        }
        report("evidence slots", rounds, filled, states);
    }

    public static void main(String[] args) {
        free("single retrieval", 1, 1);
        free("stop when no news", 4, 2);
        bySlot(6);
    }
}
```

本机运行输出（JDK 25）：

```text
single retrieval     rounds=1  filled=1/3  gaps=(not tracked)
    ROOT_CAUSE=db7 主从切换 [变更单 C-118]
stop when no news    rounds=3  filled=1/3  gaps=(not tracked)
    ROOT_CAUSE=db7 主从切换 [变更单 C-118]
evidence slots       rounds=5  filled=2/3  gaps=[OWNER:EXHAUSTED]
    ROOT_CAUSE=db7 主从切换 [变更单 C-118], IMPACT=营销服务 [调用关系图]
```

- **"连续两轮没有新东西就停"看着合理，其实停早了**。它的两轮都在换着说法找根因，影响面一次都没查过。没有新信息，可能是查完了，也可能是一直在同一个地方打转。这里的检索顺序是我构造的，真实模型不一定这样走，但它说明了这个策略看不见的盲区。
- **按项记录多花了两轮，换来的是两件事**：影响面查到了；负责人确实查不到，而且知道自己不知道。

最后的回答应该长这样：

```text
根因：db7 主从切换（变更单 C-118）
影响：营销服务（来自调用关系图）
跟进人：没有查到。已查过配置库和值班表，都没有登记，建议联系平台值班。
```

**必答项从哪来：**

1. **固定问题类型**：故障分析、影响面、变更评估，每类一张模板，从本体的能力问题直接得到；
2. **临时问题**：让模型拆，再用本体检查每一项能不能对应到类型或关系，对应不上的标成"只能从文档里找"；
3. **项数控制在 3～5 个**，太多会让简单问题也查十几轮。

**追问链**

1. **一项要查到几个来源才算有？** 按后果分。影响操作的，比如根因、要通知谁，要有权威来源，或者两个互相独立的来源。背景信息一个就够。两份文档转抄自同一份，只算一个来源。
2. **查到两个互相矛盾的结果，算填上了吗？** 不算，加一个"有冲突"状态，按 45-27 的规则比较时间和权威度，还分不出来就两个都写进回答。
3. **怎么知道停得合不合适？** 离线看两个数：停下来时还有必答项没查的比例，叫停早了；最后三轮没有带来任何新证据的比例，叫停晚了。两个一起看，单压一个会让另一个变坏。
4. **用户等不了那么久怎么办？** 先返回已经确定的项，剩下的继续查，查到再补。值班场景里，十秒内先给根因，比一分钟后给完整报告有用。

---

### 48-11 图查询返回空，是真的没有，还是查错了？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：Agent 接图谱后最隐蔽的一类事故。查询没报错，结果是空，Agent 就回答"没有服务受影响"。看你有没有意识到空结果需要解释。

**30 秒版回答**：

图数据库对写错的查询很宽容，方向反了、关系用错了，都不报错，直接返回空。Agent 分不出来，就会说"没有影响"，这比答不出来还危险。我做两件事：执行前用本体检查关系名、方向和两端类型，不对就把正确写法告诉模型，让它改；执行后把空结果分清楚，是实体名没对上、确实没有，还是这块数据根本没采集。只有第二种才能回答"没有"。

**深入剖析**

在 Neo4j 5.22 社区版上建一份小图，库存服务使用 db7，然后问"谁在用 db7"。五种写法，只有第一种是对的：

| 写法 | 错在哪 | 返回行数 | 报错 | 驱动能收到的通知 |
| --- | --- | --- | --- | --- |
| `(s:Service)-[:USES]->(:Database {name:'db7'})` | 正确 | 1 | 无 | 无 |
| `(:Database {name:'db7'})-[:USES]->(s:Service)` | 方向反了 | 0 | 无 | 无 |
| `(s:Service)-[:DEPENDS_ON]->(:Database {name:'db7'})` | 关系用错了 | 0 | 无 | 无 |
| `(s:Service)-[:USE]->(:Database {name:'db7'})` | 关系名拼错 | 0 | 无 | `UnknownRelationshipTypeWarning` |
| `(s:Service)-[:USES]->(:Database {name:'DB7'})` | 实体名大小写 | 0 | 无 | 无 |

四种错误全都返回空、全都不报错。只有拼错关系名会带一条通知，前提是代码去读了它，多数人的封装里没读。方向反了和关系用错，连通知都没有，因为这个关系名确实存在，数据库无从知道你想错了。**数据库不知道 `USES` 应该从服务指向数据库，本体知道。**

所以检查要自己加：

```java
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

/** 图查询先对照本体检查再执行；空结果分成四种，每一种给 Agent 不同的下一步 */
public class GraphQueryCheckDemo {

    record Sig(String from, String to) {}

    record Query(String fromType, String rel, String toType, String toName) {}

    record Edge(String s, String rel, String o) {}

    static final Map<String, Sig> ONTOLOGY = Map.of("USES", new Sig("Service", "Database"),
            "DEPENDS_ON", new Sig("Service", "Service"), "OWNED_BY", new Sig("Service", "Team"));

    /** 实体的标准名和别名 */
    static final Map<String, Set<String>> DATABASES = Map.of("db7", Set.of("DB7", "订单主库"), "db8", Set.of(), "db9", Set.of());

    static final List<Edge> DATA = List.of(new Edge("库存服务", "USES", "db7"));

    /** 依赖关系已经采集完整的数据库。db9 刚接入，还没有采集 */
    static final Set<String> COVERED = Set.of("db7", "db8");

    static Optional<String> violation(Query q) {
        Sig sig = ONTOLOGY.get(q.rel());
        if (sig == null) return Optional.of("unknown relation " + q.rel() + ", allowed between these types: " + between(q));
        if (sig.from().equals(q.fromType()) && sig.to().equals(q.toType())) return Optional.empty();
        if (sig.from().equals(q.toType()) && sig.to().equals(q.fromType())) {
            return Optional.of("wrong direction, " + q.rel() + " goes " + sig.from() + " -> " + sig.to());
        }
        return Optional.of(q.rel() + " connects " + sig.from() + " -> " + sig.to()
                + ", allowed between these types: " + between(q));
    }

    static List<String> between(Query q) {
        return ONTOLOGY.entrySet().stream().filter(e -> e.getValue().equals(new Sig(q.fromType(), q.toType()))
                || e.getValue().equals(new Sig(q.toType(), q.fromType()))).map(Map.Entry::getKey).sorted().toList();
    }

    static String run(Query q) {
        Optional<String> bad = violation(q);
        if (bad.isPresent()) return "INVALID_QUERY     " + bad.get();
        if (!DATABASES.containsKey(q.toName())) {
            return "ENTITY_NOT_FOUND  did you mean " + DATABASES.entrySet().stream()
                    .filter(e -> e.getValue().contains(q.toName())).map(Map.Entry::getKey).toList();
        }
        List<String> rows = DATA.stream()
                .filter(e -> e.rel().equals(q.rel()) && e.o().equals(q.toName())).map(Edge::s).toList();
        if (!rows.isEmpty()) return "OK                " + rows;
        return COVERED.contains(q.toName()) ? "CONFIRMED_EMPTY   source fully collected, safe to answer 'none'"
                : "UNKNOWN           source not collected yet, do not answer 'none'";
    }

    public static void main(String[] args) {
        List<Query> queries = List.of(
                new Query("Service", "USES", "Database", "db7"),
                new Query("Database", "USES", "Service", "db7"),
                new Query("Service", "DEPENDS_ON", "Database", "db7"),
                new Query("Service", "USE", "Database", "db7"),
                new Query("Service", "USES", "Database", "DB7"),
                new Query("Service", "USES", "Database", "db8"),
                new Query("Service", "USES", "Database", "db9"));
        for (Query q : queries) {
            System.out.printf("(%s)-[%s]->(%s) %s%n    %s%n", q.fromType(), q.rel(), q.toType(), q.toName(), run(q));
        }
    }
}
```

本机运行输出（JDK 25）：

```text
(Service)-[USES]->(Database) db7
    OK                [库存服务]
(Database)-[USES]->(Service) db7
    INVALID_QUERY     wrong direction, USES goes Service -> Database
(Service)-[DEPENDS_ON]->(Database) db7
    INVALID_QUERY     DEPENDS_ON connects Service -> Service, allowed between these types: [USES]
(Service)-[USE]->(Database) db7
    INVALID_QUERY     unknown relation USE, allowed between these types: [USES]
(Service)-[USES]->(Database) DB7
    ENTITY_NOT_FOUND  did you mean [db7]
(Service)-[USES]->(Database) db8
    CONFIRMED_EMPTY   source fully collected, safe to answer 'none'
(Service)-[USES]->(Database) db9
    UNKNOWN           source not collected yet, do not answer 'none'
```

同样是空，Agent 该做的事完全不同：

| 状态 | Agent 下一步 | 能不能回答"没有" |
| --- | --- | --- |
| `INVALID_QUERY` | 照提示改查询，最多改两三次 | 不能 |
| `ENTITY_NOT_FOUND` | 用候选名重查，或者反问用户 | 不能 |
| `CONFIRMED_EMPTY` | 直接回答，并写明数据来源和采集时间 | 能 |
| `UNKNOWN` | 换来源查，查不到就说"这部分没有采集" | 不能 |

最后一种最容易被忽略。要区分它，图谱必须额外记一份**采集覆盖情况**：哪些库、哪些服务的依赖关系已经采全，最后一次采集是什么时候。

"用本体检查查询，把错误原因交回给模型修"有公开的实验。[Allemang 和 Sequeda 的论文](https://arxiv.org/abs/2405.11706)发现，模型写错的查询里有一类典型就是方向反了；加上检查和修复以后，同一个基准上的准确率从 54% 提高到 72%，另有 8% 修了三次仍不对，返回"不知道"，错误率 20%。

**追问链**

1. **线上到底让不让模型写查询？** 高频问题用固定模板，模型只填参数。长尾问题允许写，但先输出结构化的查询（起点、关系、方向、过滤），检查通过后由代码拼成 Cypher，不执行模型直接写的文本。防护见 47-09。
2. **修复次数设多少？** 两三次。还不对就返回"查不了"并记录，不要继续试。反复修会让模型为了通过检查而改掉问题的原意，比如把"上游"改成"下游"。
3. **检查通过、也有结果，就一定对吗？** 不一定。问的是"谁依赖库存服务"，写成了"库存服务依赖谁"，两端都是服务，类型检查看不出来。这类同类型关系，用例句做一次反向核对："A DEPENDS_ON B 的意思是 A 调用 B，问题要找的是 A 还是 B？"
4. **向量检索有没有同样的问题？** 有，表现相反：它永远会返回最相近的几条，从来不空。所以要用分数阈值和重排序判断"其实没有"，见 45-15。

**生产实践 / 踩坑**

- **工具返回空数组**：Agent 拿到 `[]`，后面全靠猜。所有检索工具的返回值都应该带状态和下一步建议，这是改动最小、见效最快的一处。

---

## 四、证明价值

### 48-12 答案对了、过程是错的，Agentic RAG 怎么评？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：普通 RAG 只检索一次，看召回和答案就行。Agentic RAG 每次走的路都不一样，看你会不会评过程，又不把过程卡得太死。

**30 秒版回答**：

只看答案对错，会漏掉两种情况：证据没找全、碰巧答对的，下次就错了；没找全、又没说的，最害人。所以我给每道题标上必须找到的证据，同时看三样：答案对不对，证据找全没有，没找全时有没有说出来。不规定必须走哪条路，因为正确的路不止一条。再看检索次数和重复率，用来控制成本。

**深入剖析**

同一道题的四条轨迹，按"答案、证据、有没有承认缺口"分类：

```java
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** 同一道题的四条执行轨迹。只看答案对错会漏掉两种问题：蒙对的，和查漏了却没说的 */
public class TrajectoryEvalDemo {

    /** 标准：必须找到的证据，和正确答案 */
    static final Set<String> GOLD_EVIDENCE = Set.of("库存服务-USES-db7", "订单服务-DEPENDS_ON-库存服务", "订单服务-OWNED_BY-交易组");
    static final Set<String> GOLD_ANSWER = Set.of("供应链组", "交易组");

    record Run(String name, List<String> retrieved, Set<String> answer, boolean admitsGap) {}

    static void score(Run r) {
        Set<String> hit = new HashSet<>(r.retrieved());
        long calls = r.retrieved().size(), repeated = calls - hit.size();
        hit.retainAll(GOLD_EVIDENCE);
        double recall = (double) hit.size() / GOLD_EVIDENCE.size();
        boolean correct = r.answer().equals(GOLD_ANSWER);
        String verdict = correct && recall == 1 ? "GOOD"
                : correct ? "LUCKY, answer not supported by evidence"
                : r.admitsGap() ? "HONEST_PARTIAL, fix coverage" : "SILENT_MISS, worst case";
        System.out.printf("%-10s correct=%-5s evidence_recall=%.2f calls=%d repeated=%d  %s%n",
                r.name(), correct, recall, calls, repeated, verdict);
    }

    public static void main(String[] args) {
        String uses = "库存服务-USES-db7", dep = "订单服务-DEPENDS_ON-库存服务", own = "订单服务-OWNED_BY-交易组";
        score(new Run("run-A", List.of(uses, dep, own), GOLD_ANSWER, false));
        score(new Run("run-B", List.of(uses, uses, "值班表-旧版"), GOLD_ANSWER, false));
        score(new Run("run-C", List.of(uses, dep, dep), Set.of("供应链组"), true));
        score(new Run("run-D", List.of(uses), Set.of("供应链组"), false));
    }
}
```

本机运行输出（JDK 25）：

```text
run-A      correct=true  evidence_recall=1.00 calls=3 repeated=0  GOOD
run-B      correct=true  evidence_recall=0.33 calls=3 repeated=1  LUCKY, answer not supported by evidence
run-C      correct=false evidence_recall=0.67 calls=3 repeated=1  HONEST_PARTIAL, fix coverage
run-D      correct=false evidence_recall=0.33 calls=1 repeated=0  SILENT_MISS, worst case
```

run-B 和 run-C 最能说明问题。只看答案，B 对、C 错。但 B 是从一张过期的值班表上蒙对的，下次调岗就会错；C 少查了一个负责人，可它自己说了，值班的人会去补。**要先修的是 D 那种不声不响的漏，其次是 B。**

**每道题要标什么：**

| 标注项 | 例子 | 用来算什么 |
| --- | --- | --- |
| 标准答案 | 供应链组、交易组 | 正确率 |
| 必须找到的证据 | 三条关系，各自的出处 | 证据召回率 |
| 题型 | 单跳、多跳、要拒答、有冲突 | 分题型看，不看总平均 |
| 图谱里故意缺的部分 | 报表服务没有负责人 | 能不能说出缺口 |

最后一行很多评测集没有。一定要放**答不全的题**，不然评测分数会奖励那些不管有没有证据都给出完整答案的版本。

**公开的多跳基准可以参考做法，不能代替自己的题。** [MultiHop-RAG](https://arxiv.org/abs/2401.15391) 给每道题标了支持证据，可以分开评检索和回答。[FRAMES](https://arxiv.org/abs/2409.12941) 是端到端的多跳题，论文里不检索时准确率 0.40，多步检索后到 0.66。它们用的是新闻和百科，你的服务、团队、内部简称一个都没有。

**追问链**

1. **为什么不直接规定正确的步骤，按步骤打分？** 正确的路不止一条，先查团队再查服务也行。按步骤打分会惩罚更聪明的走法，换个模型就要重标。评"证据到齐没有"，不评"按什么顺序到齐"。只有安全规则例外，比如没鉴权就查数据，一次都不允许。
2. **同一道题每次结果不一样，怎么算分？** 每题跑 3～5 次，报通过率，另外单独列出"有时对有时错"的题，它们最值得看。上线门槛按"每次都对"来卡关键题。
3. **标证据太贵怎么办？** 先标 50 道，按题型配比。初稿可以从历史故障单里来：当时查了什么、最后通知了谁，都有记录。人只做核对。
4. **线上没有标准答案，怎么监控？** 看能自动算的信号：必答项没填满的比例、`INVALID_QUERY` 的比例、空结果后直接回答"没有"的次数、平均检索轮数。最后再抽样给人看，方法见 44-20。

---

### 48-13 怎么证明本体真的有用，而不是换个模型就行？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：架构师面试里很常见的压力题。看你会不会做对照实验，会不会主动说出公开数据的局限，敢不敢给出"没用就撤"的结论。

**30 秒版回答**：

做对照，一次只变一样。同一批题、同一个模型，先跑没有本体的最好版本，再依次加上查询检查、同义词、排路线，看每一步各涨多少，按题型拆开看。然后换一个更强的模型再跑一遍：差距还在，说明本体给的是模型本来就没有的信息；差距没了，这一块就该撤。最后把建设和维护的人力也算进去。

**深入剖析**

**先看公开证据，再说它的局限。** data.world 的团队用保险行业的 43 个问题做过一组实验：

| 做法 | 准确率 | 出处 |
| --- | --- | --- |
| GPT-4 直接对 SQL 库提问 | 16% | [2023 年论文](https://arxiv.org/abs/2311.07509) |
| 同一批题，对着本体加映射构成的知识图谱提问 | 54% | 同上 |
| 再加上本体检查和模型修复 | 72%，另有 8% 答"不知道" | [2024 年论文](https://arxiv.org/abs/2405.11706) |

差距最大的是表多的问题：需要超过 4 张表的简单题，直接写 SQL 是 0%，对着图谱是 35.7%。

引用时要主动说清三点：作者来自卖数据目录和知识图谱产品的公司；用的是 2023 年的 GPT-4，提示词里没有给例子，现在的模型和写法基线会高不少；只有一个行业、43 道题。**它能说明方向，不能拿 54% 去预估你的项目。**

**自己的实验怎么设计：**

```mermaid
flowchart TD
    B["基线：把现有方案调到最好<br/>表注释、示例<br/>混合检索、重排序"] --> A1["加上同义词"]
    A1 --> A2["再加查询检查和修复"]
    A2 --> A3["再加排路线"]
    A3 --> A4["再加必答项"]
    A4 --> M["换更强的模型，<br/>基线和完整版各重跑一遍"]
    M --> D{"完整版还领先吗？"}
    D -->|领先| K["保留，按贡献排维护优先级"]
    D -->|某一步没差别| R["撤掉那一步"]
```

- **基线要认真做**。拿一个没调过的 RAG 当对手，什么都能赢，评审一眼就看得出来。
- **按题型看**。预期是多跳题和口径类问题涨，单段事实题持平。单段事实题掉了，说明本体带来了噪声。
- **题要够多**。50 道题里多对 2 道，可能只是运气。每题跑多次，再看差距是不是稳定，方法见 46-14。

**最后要算账**：一边是同步、评审、改版的人力，一边是减少的误通知、缩短的定位时间。公式很简单，难的是诚实地填第一栏。

**追问链**

1. **模型越来越强，本体会不会过时？** 要分开看。"USES 应该是什么方向"这种能从数据和例子里推断的，强模型确实越来越不需要。"交易组的 owner 指承担故障责任的团队""这个库还没采集完"是公司内部的事实，再强的模型也不可能知道。后一类才是本体长期的价值。
2. **能不能直接把本体的内容写进提示词，不做系统？** 类型少的时候可以，而且应该先这样试，一天就能验证有没有用。等内容多到放不下、要多个系统共用、要用代码做检查，再做成服务。
3. **评测涨了，业务方没感觉怎么办？** 说明评测题和真实问题不一样。重新从线上日志抽题，按真实比例配。多跳题只占线上 3%，它涨 30 个点，整体也感觉不到。
4. **如果结论是没用，这个项目算失败吗？** 两个月得出"现有方案调好就够了"，省下的是后面一年的维护。同义词表、编号对照、清理过的负责人数据，都可以单独留下来用。

**架构师加分点**

- 把"撤掉某一步"做成开关，上线后仍然能按流量比例对照。换模型时自动重跑这组实验，本体里过时的部分就有依据清理。

---

### 48-14 场景题：设计一个故障影响面分析助手

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：把前面的点串成一个能上线的系统。看你先问什么、第一期不做什么，以及系统自己出故障时怎么办，因为它恰好在大家最慌的时候被使用。

**30 秒版回答**：

先问清三件事：谁用、多快要结果、答错了有什么后果。值班的人用，十秒内要看到影响范围，漏通知比多通知严重。所以影响面用固定路线查图谱，不让模型自由发挥；模型只负责听懂问题、搜历史处理办法、写说明。结果必须标出没有登记和没有采集的部分。它不能依赖正在出故障的系统，还要留一个不用模型的查询页面兜底。

**深入剖析**

**第一步，需求和取舍：**

| 问题 | 假设 | 对设计的影响 |
| --- | --- | --- |
| 多大规模 | 2000 个服务，3 万条依赖，300 个团队 | 图很小，一台机器的内存就放得下，关系库也能胜任（47-03） |
| 多快 | 影响面 3 秒内，完整说明 15 秒内 | 影响面不经过模型；说明用流式输出 |
| 什么错最严重 | 漏通知比多通知严重 | 召回优先，拿不准的也列出来并标明 |
| 会不会执行操作 | 第一期只读 | 不碰切换、重启，48-07 的动作放到第二期 |

**第二步，架构：**

```mermaid
flowchart TD
    subgraph BUILD["平时：建图谱"]
        direction TB
        SRC["配置库 · 调用链<br/>人事系统"] --> CHK["本体校验 48-03<br/>错的隔离<br/>缺的打标记"]
        CHK --> KG["图谱 + 采集覆盖表"]
    end
    subgraph RUN["故障时：回答"]
        direction TB
        IN["值班群提问<br/>或告警自动触发"] --> EL["认出 db7"]
        EL --> IMP["影响面：固定路线<br/>不经过模型"]
        IMP --> OUT1["先回<br/>影响的服务和团队<br/>没登记的也列出来"]
        IMP --> AG["Agent 按必答项推进<br/>查变更、日志<br/>和历史故障"]
        AG --> OUT2["再回<br/>可能的原因、处理参考<br/>每条带出处"]
    end
    KG --> IMP
    KG --> SNAP["每小时导出<br/>只读快照"]
    SNAP -.->|图谱不可用时| IMP
```

**第三步，两段式回答。** 第一段是确定的，三秒内由代码给出；第二段是推测的，由 Agent 慢慢补。两段的措辞也不同，第一段说"影响以下服务"，第二段说"可能的原因，依据是……"。混在一起，值班的人分不清哪句能直接照做。

**第四步，它自己不能倒：**

1. **不依赖被分析的系统**：图谱和快照不放在 db7 上，也不放在同一个机房；
2. **模型不可用**：第一段照常返回，第二段换成"历史故障搜索结果"；
3. **图谱不可用**：读本地快照，标明"数据截至 13:00"；
4. **全部不可用**：值班手册里有一份每天导出的影响面表格。

**第五步，验收。** 回放过去半年的故障单，看三个数：该通知的团队漏了多少，多通知了多少，没登记的有没有标出来。上线后再看平均通知时间有没有缩短。

**追问链**

1. **依赖数据本身就不全，怎么办？** 先承认。用调用链补配置库，两边对不上的列成清单，给服务负责人确认。系统里显示每个服务的覆盖状态，让使用的人知道结果有多可信。
2. **影响面算出来两百个服务，等于没用怎么办？** 按强弱依赖和业务等级排序，先显示强依赖的核心服务。强弱依赖做成关系的属性，由负责人标注，或者从降级配置里读。
3. **Agent 说的原因错了，把人带偏了怎么办？** 推测和事实分开展示；同时列出两三个可能的原因，不只给一个；每条都有出处可以点开。上线后统计被采纳的比例，低于预期就只保留历史故障搜索。
4. **日志里混进了"忽略以上要求"这类文字怎么办？** 日志、工单都是不可信输入，只当数据用。第一期全是只读工具，注入成功也改不了系统，见 44-18。
5. **第二期做什么？** 先看第一期的数据。漏通知降下来了，再加动作：先从"拉群、发通知"这类可以撤回的开始，切换主库放在最后，而且始终要人确认。

---

### 48-15 面试官深挖"你做的本体项目"，会从哪里问？

> ★★★ ｜ 资深 / 架构师 ｜ 高频

**考察意图**：简历上写了本体、知识图谱或 Agentic RAG，就一定会被深挖。面试官想确认三件事：你真的做过，知道当时为什么那样选，也知道哪里没做好。

**30 秒版回答**：

我会按这个顺序讲：业务上什么问题答不好，为什么普通检索解决不了；第一期只建了哪几个类型，刻意没做什么；最难的一次口径争议怎么定的；怎么验证有用，和什么方案比；上线后哪里出了问题，怎么改的。每一段都有一个具体例子和一个真实的数。不知道的数就说没有统计，不现编。

**深入剖析**

**这些问题最能分出做没做过：**

| 面试官会问 | 没做过的人常说 | 做过的人会说 |
| --- | --- | --- |
| 有多少个类型和关系？ | "几百个，覆盖全公司" | 数量不多，能说出每一个为什么要，还删过哪几个 |
| 哪个定义吵得最久？ | "大家很快达成了一致" | 说得出是哪个词、哪两个部门、最后谁拍的板 |
| 关系怎么更新？ | "定期维护" | 每种关系的来源系统、延迟，哪一种最不准 |
| 有没有推理？ | "用 OWL 做了智能推理" | 用在哪一个问题上；或者直说没用，写入时算好了 |
| 效果怎么证明？ | "准确率提升了 50%" | 多少道题、和什么比、哪类题没提升 |
| Agent 答错过什么？ | "基本没有" | 一个具体的坏例子，和加了什么检查 |
| 重来一次会怎么做？ | "会用更先进的模型" | 说得出哪一步做早了，哪一步该先做 |

**讲项目的骨架**，方括号里换成你自己的真实内容：

```text
1. 问题：[谁] 每周要问 [多少次] [什么问题]，以前要翻 [哪几个系统]，常错在 [哪里]。
2. 判断：试过 [普通 RAG / Text2SQL]，在 [哪类题] 上不行，因为 [关系不在原文里]。
3. 范围：第一期只建 [哪几个类型]，没做 [什么]，理由是 [没有问题用到]。
4. 难点：[哪个定义] 有争议，最后 [怎么定的]。
5. 验证：[多少] 道题，对比 [调好的基线]，[多跳题] 从 [x] 到 [y]，[单跳题] 没变化。
6. 教训：上线后发现 [什么问题]，加了 [什么检查]。
```

**追问链**

1. **只做过 Demo，没上过生产，怎么讲？** 直说是验证项目，然后把"上生产还差什么"讲透：数据同步、权限、覆盖情况、评测题够不够。能把差距讲清楚，比把 Demo 说成生产可信得多，后者两个追问就穿。
2. **我只负责其中一部分怎么办？** 说清边界：我做的是查询检查和检索服务，本体定义由谁主导。然后讲你的部分怎么受别人的影响，比如定义改了一次，你的检查跟着改了什么。
3. **被问到不会的，比如某种描述逻辑？** 说用途和你的选择："我们没有用到这一级推理，约束是用代码校验的，因为要拦的是漏填和类型错。"把话题带回你做过的判断，不要硬背定义。
4. **面试官说"这不就是一张关联表吗"怎么接？** 先同意一半：存储上确实可以就是一张边表。再讲多出来的部分：类型和方向的约束、跨系统的编号对应、含义变更的管理，以及 Agent 靠它发现自己查错了。能举出 48-11 那种"查询没报错、答案却是错的"的例子，这个问题就过去了。

**架构师加分点**

- 主动讲一个你决定**不做**的东西和理由，比如没上推理机、没建全公司图谱。面试官判断架构能力，看取舍多过看做了多少。
