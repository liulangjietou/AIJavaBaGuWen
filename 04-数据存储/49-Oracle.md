# 49 · Oracle 数据库

> 适用岗位　Java 资深开发 / 架构师
>
> 版本基线　Oracle Database 19c。迁移对照采用 MySQL 8.4 InnoDB。SQL 为讲解示例，已对照官方文档，未连接 Oracle 实例执行。
>
> 相关分类　[《15 MySQL》](15-MySQL.md) · [《16 分库分表》](16-分库分表.md) · [《42 编程题》](../10-编码与思维/42-编程题.md)

## 题目索引

| 编号 | 题目 | 难度 | 层级 |
| --- | --- | --- | --- |
| [49-01](#49-01-普通视图能加快查询吗和物化视图有什么区别) | 普通视图能加快查询吗？和物化视图有什么区别？ | ★ | 资深 |
| [49-02](#49-02-每个客户取最近两笔支付rownum-和-row_number-能互换吗) | 每个客户取最近两笔支付，ROWNUM 和 ROW_NUMBER() 能互换吗？ | ★★ | 资深 |
| [49-03](#49-03-把支付渠道变成报表列为什么-pivot-会多出几行unpivot-能还原明细吗) | 把支付渠道变成报表列，为什么 PIVOT 会多出几行？UNPIVOT 能还原明细吗？ | ★★ | 资深 |
| [49-04](#49-04-oracle-文档写-b-tree为什么叶块仍能顺序扫描) | Oracle 文档写 B-tree，为什么叶块仍能顺序扫描？ | ★★ | 资深 |
| [49-05](#49-05-自增序列让索引右端写入集中反向键索引怎么缓解代价是什么) | 自增序列让索引右端写入集中，反向键索引怎么缓解？代价是什么？ | ★★★ | 资深 / 架构师 |
| [49-06](#49-06-函数索引位图索引和空间索引怎么按查询选型) | 函数索引、位图索引和空间索引怎么按查询选型？ | ★★★ | 资深 / 架构师 |
| [49-07](#49-07-同一事务里两次查余额会变吗oracle-的隔离级别怎么选) | 同一事务里两次查余额会变吗？Oracle 的隔离级别怎么选？ | ★★★ | 资深 / 架构师 |
| [49-08](#49-08-一次更新十万行什么时候用-sql什么时候用-plsql) | 一次更新十万行，什么时候用 SQL，什么时候用 PL/SQL？ | ★★ | 资深 / 架构师 |
| [49-09](#49-09-oracle-和-mysql-怎么选迁移时优先验证哪些差异) | Oracle 和 MySQL 怎么选？迁移时优先验证哪些差异？ | ★★★ | 架构师 |
| [49-10](#49-10-去-ioe-案例中水平拆分解决了什么团队要接手哪些复杂度) | 去 IOE 案例中，水平拆分解决了什么？团队要接手哪些复杂度？ | ★★★ | 架构师 |

## 知识地图

```mermaid
flowchart LR
    O["Oracle"] --> Q["查询<br/>视图、排名、行列转换"]
    O --> I["访问路径<br/>B 树、反向键<br/>函数、位图、空间"]
    O --> T["事务与程序<br/>一致性读、PL/SQL"]
    O --> M["迁移与选型<br/>兼容性、扩容案例"]
```

---

## 一、查询语义

### 49-01 普通视图能加快查询吗？和物化视图有什么区别？

> ★ ｜ 资深

**考察意图**　能否区分查询接口、数据访问权限和实际存储成本。

**30 秒版回答**

普通视图保存查询定义，适合复用口径、隐藏列和限制访问行。单纯把慢查询包成视图不会自动缓存结果。物化视图实际保存查询结果，以刷新开销和可能的延迟换取读取速度。

**深入剖析**

给客服查询已支付订单，可以只暴露必要字段。示例假设 `orders` 包含订单号、客户、金额、状态和时间。

```sql
CREATE VIEW paid_orders AS
SELECT order_id, customer_id, amount, paid_at
FROM orders
WHERE status = 'PAID'
WITH READ ONLY;
```

只给查询方授予视图需要的权限，同时检查它没有绕过视图访问原表的权限。若查单号慢，仍应检查底表访问路径与实际执行计划。若报表可以容忍延迟，再评估预聚合的物化视图，并明确上次刷新时间、失败补偿和读取一致性。

**追问链**

1. **视图可以更新吗？** 部分简单视图支持更新，聚合等结构会限制更新。本例显式只读。`WITH CHECK OPTION` 用于约束经可更新视图执行的写入仍满足视图条件。
2. **有物化视图就一定发生查询改写吗？** 还需要启用相应能力，并满足等价性、数据新鲜度和成本等条件。用执行计划确认实际访问的对象。

依据见 [CREATE VIEW](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/CREATE-VIEW.html) 和 [CREATE MATERIALIZED VIEW](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/CREATE-MATERIALIZED-VIEW.html)。

---

### 49-02 每个客户取最近两笔支付，ROWNUM 和 ROW_NUMBER() 能互换吗？

> ★★ ｜ 资深

**考察意图**　能否解释先限行再排序的差错，并处理时间并列和空值。

**30 秒版回答**

ROWNUM 按当前查询块选出行的次序编号，同层写 `ROWNUM <= 2` 再 ORDER BY 可能只是把先选中的两行排序。每个客户取前两笔，要用 ROW_NUMBER 按客户分区、按时间和唯一键排序，外层再筛选。若只取全局前两笔，19c 可以在排序后用 FETCH FIRST。

**深入剖析**

假设订单号唯一。对同一个客户，即使三笔订单具有同一个支付时间，下面也会稳定地按订单号选两笔。

```sql
SELECT customer_id, order_id, paid_at
FROM (
    SELECT customer_id, order_id, paid_at,
           ROW_NUMBER() OVER (
               PARTITION BY customer_id
               ORDER BY paid_at DESC NULLS LAST, order_id DESC
           ) AS rn
    FROM paid_orders
)
WHERE rn <= 2
ORDER BY customer_id, rn;
```

分析函数中的排序决定名次，最外层 ORDER BY 决定输出顺序。若要求所有并列第二的订单也出现，先明确第二名是按名次数还是按不同时间数，再选 RANK 或 DENSE_RANK，排名条件里不要再加打破并列的唯一键。

**追问链**

1. **为什么同层 WHERE ROWNUM > 1 取不到第二行？** 每个候选作为第一行都不满足条件，计数无法推进。先在内层分配行号，外层再过滤。
2. **有稳定排序就能避免跨页重复吗？** 每页独立查询时仍可能看到不同快照。连续翻页可用上页末尾的复合排序键，固定报表还要约定一致性时间点。

参考 [ROWNUM](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/ROWNUM-Pseudocolumn.html) 与 [ROW_NUMBER](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/ROW_NUMBER.html)。

---

### 49-03 把支付渠道变成报表列，为什么 PIVOT 会多出几行？UNPIVOT 能还原明细吗？

> ★★ ｜ 资深

**考察意图**　能否先定义报表粒度，再判断行列转换时丢失了什么。

**30 秒版回答**

PIVOT 会对没有参与透视和聚合的输入列隐式分组。如果输入还带着订单号，结果就可能按客户和订单号分别出行。先投影出客户、渠道、金额三列，再按渠道聚合。UNPIVOT 能把列拆回行，恢复不了合计前的每笔明细。

**深入剖析**

假设 `payments(customer_id, channel, amount)` 记录成功支付。客户 7 的两笔 CARD 分别为 10 和 15，一笔 CASH 为 8。预期该客户只有一行，两列分别是 25 和 8。

```sql
SELECT customer_id, card_amt, cash_amt
FROM (SELECT customer_id, channel, amount FROM payments)
PIVOT (
    SUM(amount) FOR channel IN ('CARD' AS card_amt, 'CASH' AS cash_amt)
);
```

若将上述输出保存为 `channel_totals`，可以再按渠道展开。

```sql
SELECT customer_id, channel, amount
FROM channel_totals
UNPIVOT INCLUDE NULLS (
    amount FOR channel IN (card_amt AS 'CARD', cash_amt AS 'CASH')
);
```

这里最多只能看到该客户的两条渠道合计。`INCLUDE NULLS` 保留空值行，默认排除空值。依据见 [SELECT 的 pivot_clause 和 unpivot_clause](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/SELECT.html)。

**追问链**

1. **渠道新增后会自动多一列吗？** 固定 IN 列表不会。若渠道频繁变化，可按客户和渠道 GROUP BY 返回行，由报表层决定列。
2. **空值都能补成零吗？** 没有交易、金额未知和净额为零有不同含义。先保留笔数与有效金额数，按业务口径决定展示。

---

## 二、索引与访问路径

### 49-04 Oracle 文档写 B-tree，为什么叶块仍能顺序扫描？

> ★★ ｜ 资深

**考察意图**　能否从块访问路径说明索引用途，避免只靠树的名称推测实现。

**30 秒版回答**

Oracle 的常规 B-tree 索引用分支块导航，叶块保存有序键值和行定位信息，叶块之间双向相连。等值查找先定位叶块，范围查询还可以沿相邻叶块继续扫描。对普通堆表，若索引没有覆盖所需列，还要按 ROWID 回表。

**深入剖析**

```mermaid
flowchart TD
    R["根和分支块<br/>按键范围导航"] --> A["叶块 1<br/>键 1 到 20"]
    R --> B["叶块 2<br/>键 21 到 40"]
    R --> C["叶块 3<br/>键 41 到 60"]
    A <--> B
    B <--> C
    B -->|ROWID| H["堆表数据块"]
```

示意查询键 18 到 23，先找到 18 的起点，再沿叶块访问到边界。一个分支块可以保存许多分隔键，减少从根走到叶的块访问次数。实际能否选范围扫描，还要看返回比例、聚簇因子和回表代价。参见 [Oracle 索引和索引组织表](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/indexes-and-index-organized-tables.html)。

**追问链**

1. **和 InnoDB 二级索引有哪些区别？** 普通 Oracle 堆表索引常以 ROWID 定位表行。InnoDB 二级索引保存主键值，取非覆盖列通常要再查聚簇索引。Oracle 的索引组织表也有不同的定位机制。
2. **单列 B-tree 能直接找全部 NULL 吗？** 常规 Oracle B-tree 不保存所有索引键列均为空的行。复合索引若还有非空键列则不同，不能归纳成所有 IS NULL 条件都不能用索引。

**追问　反向键、函数、位图、空间索引都是与 B-tree 并列的类型吗？**

先说明分类依据。按[Oracle 的索引分类](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/indexes-and-index-organized-tables.html)，反向键是 B-tree 的一种变体。函数索引说明把什么表达式的结果存进索引，底层可以是 B-tree 或位图。空间查询则要看几何类型和专用操作符。能否并发写入、能否利用原列顺序和查询表达式能否匹配，分别见 49-05、49-06。

---

### 49-05 自增序列让索引右端写入集中，反向键索引怎么缓解？代价是什么？

> ★★★ ｜ 资深 / 架构师

**考察意图**　能否把并发写热点与查询的有序性要求放在一起评估。

**30 秒版回答**

递增键容易让并发插入集中在最右侧叶块。反向键索引反转各索引键列内部的字节，列顺序不变，使原本相邻的键更可能分散。完整键等值查找仍可定位，原先连续的键区间却不再对应连续叶块。

**深入剖析**

例子采用独立的流水表，没有为同一列预先创建其他索引。

```sql
CREATE INDEX ix_log_seq_rev ON payment_log(seq_no) REVERSE;
```

`seq_no = :id` 可按相同变换定位。`seq_no BETWEEN :lo AND :hi` 则通常失去利用原始顺序做连续范围扫描的优势。先用等待事件和热点块定位证明确实是右端叶块争用，再对照插入吞吐、点查和按序号补数的执行计划。依据见 [Reverse Key Indexes](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/indexes-and-index-organized-tables.html)。

**追问链**

1. **与 DESC 索引有何区别？** 降序只是反转逻辑排序，连续值仍相邻，单调写入的热点可能移到另一端。
2. **什么时候不选？** 主要链路需要按流水号增量拉取或按连续序号回放时，先保住有序访问路径。表行锁、序列分配或日志刷盘造成的等待也不能靠反向键解决。

**追问　给姓名建反向键索引，`LIKE '%son'` 就能直接按前缀定位吗？**

不能。`REVERSE` 改变的是索引键的字节排列，原查询仍在对原列做[前导通配符匹配](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/Pattern-matching-Conditions.html)。优化器不会因此自动把条件改成在反转字符串列上查 `'nos%'`。固定查末三位时，可评估为 `SUBSTR(name,-3)` 建函数索引，并在查询中使用相同表达式做等值比较。若后缀长度经常变化，可以在应用侧维护按字符反转的独立搜索列，先统一大小写、字符规范和转义规则，再验证访问路径。

---

### 49-06 函数索引、位图索引和空间索引怎么按查询选型？

> ★★★ ｜ 资深 / 架构师

**考察意图**　能否从谓词、并发写入和数据分布出发，解释各自的收益和代价。

**30 秒版回答**

要按表达式查找，考虑把表达式结果建成函数索引。只读分析里多个维度组合筛选，可评估位图索引。几何包含、相交和邻近检索应看空间索引及对应操作符。三者的分类维度不同，一个索引也可能同时具有函数和位图特征。

**深入剖析**

| 访问模式 | 设计 | 需要验证 |
| --- | --- | --- |
| 按忽略大小写的邮箱查用户 | `CREATE INDEX ix_email ON users(LOWER(email))` | 谓词使用同一表达式，校验大小写语义及统计信息 |
| 仓库里将地区、渠道、状态组合筛选 | 位图按键值表示一组行，可用位运算组合 | 同一位图片段可能涉及多行，高并发更新容易相互等待 |
| 查询配送区域是否覆盖一个坐标 | 对几何列使用空间索引与适用的空间运算符 | 核对坐标参考系、几何有效性和精确判定，包围盒相交只能筛候选 |

维度取值少只是候选信号，写密集订单表上的状态列也可能取值很少。对比索引前后实际读块数与更新等待，再决定是否保留。参考 [CREATE INDEX](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/CREATE-INDEX.html) 与 [空间索引及过滤](https://docs.oracle.com/en/database/oracle/oracle-database/19/spatl/indexing-querying-spatial-data.html)。

**追问链**

1. **函数索引会让写入变贵吗？** 插入和相关列更新要计算表达式并维护索引。若能把时间函数等价改写成原列的半开区间查询，可先评估普通索引。
2. **经纬度各建一棵 B 树能代替空间索引吗？** 可用矩形范围做粗筛，但两列独立排序不表达多边形拓扑关系。还要处理边界、跨经线与距离度量。
3. **空间索引一定按四叉树划分网格吗？** [早期文档](https://docs.oracle.com/html/B14255_01/sdo_intro.htm)提到四叉树，也已推荐 R 树。以 19c 常用的空间 R 树为例，先用最小外接矩形组织和筛选几何对象。两个多边形的外接矩形可能重叠而多边形本身不相交，因此初筛命中后仍要做精确判定。

---

## 三、事务与批处理

### 49-07 同一事务里两次查余额会变吗？Oracle 的隔离级别怎么选？

> ★★★ ｜ 资深 / 架构师

**考察意图**　能否从读取快照和写冲突解释 Oracle 事务行为。

**30 秒版回答**

Oracle 默认 READ COMMITTED，普通一致性查询按语句建立读取视图。SERIALIZABLE 把一致性读的基准放到事务级，更新遇到特定并发冲突可能报 ORA-08177。只读报表需要多条查询看到同一时点时，可以用 READ ONLY 事务。

**深入剖析**

假设余额开始为 100。A 第一次查询后，B 改为 80 并提交，A 再次发起普通查询，期间 A 自己没有修改数据。

| A 的事务模式 | 第二次查询的示例结果 | A 随后写同一行 |
| --- | --- | --- |
| READ COMMITTED | 80 | 使用业务条件保护更新，核对实际影响行数 |
| SERIALIZABLE | 100 | B 在 A 的事务开始之后提交了这行的变更，可能报 ORA-08177 |
| READ ONLY | 100 | 不允许常规写入 |

这是对 [Oracle 数据并发与一致性](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/data-concurrency-and-consistency.html) 的时序推演。READ ONLY 是事务模式。长查询需要的旧版本依赖 undo 保留，旧信息不足可能产生 ORA-01555。

**追问链**

1. **收到 ORA-08177 只重试最后一条 UPDATE 可以吗？** 若决策依赖前面读到的值，回滚后用新事务重新读取和判断，限定重试次数。已对外发出的操作还要做幂等保护。
2. **能照搬 InnoDB 默认 RR 的结论吗？** 不能。Oracle 没有同名 REPEATABLE READ 级别，InnoDB 的快照读、锁定读和范围锁要按各自规则验证，见 <a href="15-MySQL.md#15-08-四种隔离级别与读现象">15-08</a>、<a href="15-MySQL.md#15-09-mvcc-的原理rc-和-rr-的区别在哪里">15-09</a>。

---

### 49-08 一次更新十万行，什么时候用 SQL，什么时候用 PL/SQL？

> ★★ ｜ 资深 / 架构师

**考察意图**　能否区分集合操作、数据库内过程控制和 Java 到数据库的往返。

**30 秒版回答**

能用一条集合 SQL 表达的条件更新，先让数据库成批处理。PL/SQL 给 SQL 加上变量、分支、异常处理和存储过程等能力。确实需要逐组计算或多步控制，再考虑批量取数和绑定，避免逐行在过程引擎与 SQL 引擎之间切换。

**深入剖析**

假设过期规则只看状态和截止时间，可以先评估这一条语句。

```sql
UPDATE reservations
SET status = 'EXPIRED'
WHERE status = 'HELD' AND expires_at < :cutoff;
```

若要先计算每笔不同的调整值，可按稳定键读取，`FETCH ... BULK COLLECT INTO ... LIMIT ...` 限制每批进入集合的行数，`FORALL` 用集合参数批量执行一条 DML。`SAVE EXCEPTIONS` 允许收集多项失败，仍要逐项处理，明确整批回滚还是保留成功项。参见 [Bulk SQL and Bulk Binding](https://docs.oracle.com/en/database/oracle/oracle-database/19/lnpls/bulk-sql-and-bulk-binding.html)。

**追问链**

1. **批量绑定等于分批提交吗？** 两者独立。擅自按批提交会改变业务原子性，失败恢复要有进度点和重放规则。
2. **什么时候留在 Java？** 需要调用多个外部服务、跨库协调或依赖应用发布流程时，把编排放在应用层，数据库保留条件更新和约束。不要持有数据库事务等待远程请求。

---

## 四、选型与架构演进

### 49-09 Oracle 和 MySQL 怎么选？迁移时优先验证哪些差异？

> ★★★ ｜ 架构师

**考察意图**　能否把产品选择落实为可以验收的查询、事务和运维行为。

**30 秒版回答**

先列出关键业务约束、负载模型和恢复目标。已有系统重度依赖 PL/SQL、物化视图或专用索引，替换要计算重写和运维成本。新业务若团队熟悉 MySQL、依赖集中在常规关系查询，可用真实数据验证 InnoDB 是否能覆盖。单次压测的 QPS 不够决定迁移。

**深入剖析**

| 检查点 | 验收用例 |
| --- | --- |
| 字符和空值 | Oracle 19c 把零长度字符串视作 NULL，MySQL 区分两者。用空串、NULL、空格分别测试计数、条件判断与唯一约束 |
| 隔离与锁 | Oracle 默认 RC、InnoDB 默认 RR。双连接重放并发扣款、重复读取、范围更新和死锁重试 |
| SQL 与类型 | 对照 NUMBER 的精度和取整、日期时间、空值排序、序列和分页，逐行核对主键与金额 |
| 运维与成本 | 回放峰值流量，验证备份还原、故障切换、增量追平与回切演练，再计入许可及维护成本 |

参考 [Oracle 空值语义](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/Nulls.html) 和 [MySQL 8.4 事务隔离](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)。

**追问链**

1. **两边总行数一样就能切吗？** 不能。按稳定主键区间对齐同一截止位点，核对缺行、重行、字段差异及业务汇总。校验期间发生的增量要单独追平。
2. **切到新库后怎么回滚？** 写入前可以撤销读流量。新库已接受写入后必须明确反向同步、冲突处理和停写窗口，旧库追平并校验后才能恢复写入。

**追问　Oracle RAC 和 MySQL 异步主从都用了多台机器，迁移时能直接对等替换吗？**

[Oracle RAC](https://docs.oracle.com/en/database/oracle/oracle-database/19/racad/introduction-to-oracle-rac.html) 的多个实例访问同一数据库。MySQL 异步主从各有自己的数据副本，复制有延迟。若应用写入后立即在另一条连接读回，迁移到读写分离架构后，新连接恰好路由到落后副本就可能读不到。测试时固定一个业务请求，在刚提交、复制积压、切换主节点三个时点分别核对可见性、重试和数据恢复目标。

---

### 49-10 去 IOE 案例中，水平拆分解决了什么？团队要接手哪些复杂度？

> ★★★ ｜ 架构师

**考察意图**　能否区分公开的历史背景和针对当前业务的架构判断。

**30 秒版回答**

按阿里云对淘宝数据库演进的公开回顾，业务增长带来扩展压力，去 IOE 的目标包括减少对 IBM、Oracle 和 EMC 的依赖。TDDL 与基于 MySQL 的数据库方案通过分片分摊容量和请求。这个案例说明了扩容方向，不能推出所有团队换数据库都能降本提速。

**深入剖析**

**公开资料能确认的部分**

[阿里云 PolarDB-X 的历史回顾](https://www.alibabacloud.com/help/en/polardb/polardb-for-xscale/industry-trends-and-background) 讲述了淘宝从单机 MySQL 到 Oracle、再逐步通过分布式架构扩展的过程。这里不据此推算迁移节省比例，也不把历史选型解释为某一产品的绝对性能上限。

**面试中的设计推演**

若订单按买家 ID 分片，买家订单查询可路由到一个分片，商家列表却可能需要单独的读模型。热点商家、全局唯一性、跨片事务和扩容迁移都要有人负责。先估计单库的容量增长、访问倾斜与跨片比例，再依次验证分片键、路由策略和迁移方案。详见 <a href="16-分库分表.md#16-03-分片键怎么选">16-03</a>、<a href="16-分库分表.md#16-05-分片后非分片键的查询怎么办">16-05</a>、<a href="16-分库分表.md#16-11-如何不停机地扩容和迁移数据">16-11</a>。

**追问链**

1. **把 Oracle 换成一台 MySQL 就解决扩展问题了吗？** 没有改变单点容量模型。水平扩展的收益来自可路由的负载和足够均匀的数据分布，热点单键还要单独治理。
2. **什么情况下应先推迟分片？** 瓶颈来自缺失索引、慢报表或冷数据占用时，先做查询治理、读写分离或归档，按相同压测条件确认是否仍有容量缺口。
