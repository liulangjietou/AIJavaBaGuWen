# 15 · MySQL 进阶面试题 · B+ 树与索引

> Java 资深开发 / 架构师 · MySQL 8.4 LTS · InnoDB 普通 B+ 树索引
>
> 基础概念见[《15 MySQL》](15-MySQL.md)的 15-01～15-06。这里用同一张订单表练习从索引顺序推导执行过程。可从[共用题干](#共用题干)建表，再按[复现实验](#复现实验)生成数据。实测以 MySQL 8.4.13 为基线，在 9.7.4 上复跑了订单表的执行计划和双会话读视图实验，估算题另列假设。

**开场题**　两个租户各有 1 万笔订单，待支付订单各占 1%。用同一个时间索引查询最近 20 笔待支付订单，一个租户要检查 9,920 行，另一个只要 20 行。索引、数据量和命中比例都一样，差别在哪里？

先画出两棵树的叶子顺序，再看 [15-38](#15-38-同样取最新-20-条为什么一个租户慢得多)。如果只有十分钟，接着练 [15-34](#15-34-二级索引自带主键什么时候还值得显式写-id)、[15-35](#15-35--和-in-都显示-range为什么扫描区间不同)、[15-40](#15-40-时间戳重复时怎么翻页两个等价条件为何性能不同) 和 [15-43](#15-43-锁定查询返回空集为什么还能挡住插入)。

## 题目索引

| 编号 | 面试官会怎么问 | 难度 |
| --- | --- | --- |
| [15-30](#15-30-一页有几百条记录找一条要从头遍历吗) | 一页有几百条记录，找一条要从头遍历吗？ | ★★ |
| [15-31](#15-31-三层-b-树能存多少行查一行读几次磁盘) | 三层 B+ 树能存多少行？查一行读几次磁盘？ | ★★★ |
| [15-32](#15-32-主键顺序递增为什么写入仍会触发页分裂) | 主键顺序递增，为什么写入仍会触发页分裂？ | ★★★ |
| [15-33](#15-33-明明显示-using-index还有可能访问聚簇索引吗) | 明明显示 `Using index`，还有可能访问聚簇索引吗？ | ★★★ |
| [15-34](#15-34-二级索引自带主键什么时候还值得显式写-id) | 二级索引自带主键，什么时候还值得显式写 `id`？ | ★★★ |
| [15-35](#15-35--和-in-都显示-range为什么扫描区间不同) | `>` 和 `IN` 都显示 `range`，为什么扫描区间不同？ | ★★★ |
| [15-36](#15-36-开启索引下推减少了扫描量还是回表量) | 开启索引下推，减少了扫描量还是回表量？ | ★★★ |
| [15-37](#15-37-缺联合索引中间列为什么还能跳着查) | 缺联合索引中间列，为什么还能跳着查？ | ★★★ |
| [15-38](#15-38-同样取最新-20-条为什么一个租户慢得多) | 同样取最新 20 条，为什么一个租户慢得多？ | ★★★ |
| [15-39](#15-39-单状态查询很快改成两个状态为什么要排序) | 单状态查询很快，改成两个状态为什么要排序？ | ★★★ |
| [15-40](#15-40-时间戳重复时怎么翻页两个等价条件为何性能不同) | 时间戳重复时怎么翻页？两个等价条件为何性能不同？ | ★★★ |
| [15-41](#15-41-rows100-loops2-怎么读什么时候该更新统计信息) | `rows=100 loops=2` 怎么读？什么时候该更新统计信息？ | ★★★ |
| [15-42](#15-42-key-有值就说明时间条件用上了索引吗) | `key` 有值就说明时间条件用上了索引吗？ | ★★ |
| [15-43](#15-43-锁定查询返回空集为什么还能挡住插入) | 锁定查询返回空集，为什么还能挡住插入？ | ★★★ |
| [15-44](#15-44-长索引包含短索引的前缀就能直接删短索引吗) | 长索引包含短索引的前缀，就能直接删短索引吗？ | ★★★ |

## 共用题干

订单按租户隔离。`status=1` 表示待支付，`status=2` 表示已支付，`amount` 以分为单位。每个租户每秒产生 10 笔订单，允许多笔订单的创建时间相同。以下列均为 `NOT NULL`，索引均按升序定义。

```sql
CREATE TABLE orders_lab (
    id         BIGINT       NOT NULL PRIMARY KEY,
    tenant_id  INT          NOT NULL,
    status     TINYINT      NOT NULL,
    created_at DATETIME     NOT NULL,
    amount     INT          NOT NULL,
    KEY k_time (tenant_id, created_at),
    KEY k_status_time (tenant_id, status, created_at)
) ENGINE=InnoDB;
```

把主键补到普通二级索引末尾，就能读出实际比较顺序。按从左到右的顺序比较，遇到第一个不同的值就能确定先后。

```text
PRIMARY        id → 行记录
k_time         tenant_id → created_at → id
k_status_time  tenant_id → status → created_at → id
```

回答每道 SQL 题时依次说明四件事。**从哪个键读到哪个键？能在索引里排除哪些记录？哪些记录需要取整行？能否按目标顺序读够就停？**

**读计划时先选格式**　[MySQL 9.5 起](https://dev.mysql.com/doc/relnotes/mysql/9.7/en/news-9-5-0.html)，`EXPLAIN` 默认输出树形计划。要对照下文的 `type`、`key_len` 和 `Extra`，在 `SELECT` 前加 `EXPLAIN FORMAT=TRADITIONAL`。要看各节点实际输出的行数，换成 `EXPLAIN ANALYZE`，它会执行查询，[不能加 `FORMAT=TRADITIONAL`](https://dev.mysql.com/doc/refman/9.7/en/explain.html#explain-analyze)。

## 一、从页到树

<a id="q30"></a>

### 15-30 一页有几百条记录，找一条要从头遍历吗？

> ★★ ｜ 资深 ｜ 页内查找与跨页扫描

**30 秒版回答**

以查主键为例，先用内部页上的分隔键选子页，直到叶子页。普通页内查找先对页目录做二分，缩小到一小组记录，再沿记录的下一条指针逐条比较。页目录为一组记录存一个槽，所以页内既有链表，也能用二分查找。

**深入剖析**

![三层聚簇索引、父子页指向及相邻叶子页](assets/15-01-bplus-tree.svg)

- **点查 `id=168`**。按图中的范围，根页选以 100 开始的子树，下一层选以 150 开始的叶子页，在页内找 168。图中数字表示示例范围，真实主键可以有空洞。
- **范围查 `id BETWEEN 148 AND 152`**。先定位第一条不小于 148 的记录，读到当前页末尾后沿同层叶子页的链接向右走，遇到大于 152 的键即可结束。无需为每条记录重新从根定位。
- **页内和页间分开说**。单页里的用户记录按键顺序单向链接，同层相邻页有前后链接。键顺序相邻的页在文件里未必相邻。

**追问链**

1. **为什么不直接对记录地址二分？** 记录长度可以不同，页内的物理偏移也未必按键递增。目录槽大小固定且有序，适合二分。
2. **每组一定有 8 条吗？** 普通中间组通常管理 4～8 条记录，首尾槽有特殊规则。源码可从 [B+ 树逐层查找](https://github.com/mysql/mysql-server/blob/mysql-8.4.0/storage/innobase/btr/btr0cur.cc#L570)、[页内二分和线性查找](https://github.com/mysql/mysql-server/blob/mysql-8.4.0/storage/innobase/page/page0cur.cc#L386-L514)及[目录槽常量](https://github.com/mysql/mysql-server/blob/mysql-8.4.0/storage/innobase/include/page0page.h#L65-L66)核对。

<a id="q31"></a>

### 15-31 三层 B+ 树能存多少行？查一行读几次磁盘？

> ★★★ ｜ 资深 ｜ 容量估算与缓存

**30 秒版回答**

三层树有两层分支。先估根页能指向多少个内部页，再乘每个内部页能指向的叶子页数、每个叶子页的平均行数。树高描述沿普通查找路径访问的索引页数。页命中 Buffer Pool 就不用为它发起磁盘读，查二级索引后取整行还要考虑聚簇索引和页外数据。

**白板推导**

假设默认 16 KiB 页、单列 `BIGINT` 主键、紧凑格式记录。内部记录只看键、子页号和固定记录头就已有 `8 + 4 + 5 = 17` 字节。还要留出页头、页尾、目录和空闲空间。假设每个内部页平均能放 800 个分支，根页也按 800 估算。

| 假设 | 计算 | 结果 |
| --- | --- | --- |
| 叶子页平均放 14 行 | 800 × 800 × 14 | 896 万行 |
| 行变窄，平均放 28 行 | 800 × 800 × 28 | 1,792 万行 |
| 主键变宽，假设平均只剩 550 个分支，叶子页放 14 行 | 550 × 550 × 14 | 423.5 万行 |

这里的 800、550、14、28 都是演算输入。真实页利用率、根页占用、行格式和删除历史会改变结果。内部记录的 4 字节子页号与无合适聚簇键时生成的 6 字节隐藏行 ID 用途不同。参见 [InnoDB 记录常量](https://dev.mysql.com/doc/dev/mysql-server/8.4.13/rec_8h.html)、[聚簇键选择](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html)。

**追问链**

1. **两棵树都是三层，二级索引唯一命中再取整行，磁盘读就是六次吗？** 按两次普通树查找可画出六次路径上的逻辑页访问。若这些页都已缓存，且无需读旧版本和页外列，数据页物理读可以为零。多条记录还可能落在同一聚簇页。参见 [Buffer Pool](https://dev.mysql.com/doc/refman/8.4/en/innodb-buffer-pool.html) 与[页外存储](https://dev.mysql.com/doc/refman/8.4/en/innodb-row-format.html)。
2. **两千万行就要分表吗？** 先看业务是否已超过延迟和吞吐目标，再量化热点页能否驻留、每次请求的扫描量、写入与备份恢复成本。先验证改索引或归档能解决多少问题，不能用固定行数推导分表时机。

<a id="q32"></a>

### 15-32 主键顺序递增，为什么写入仍会触发页分裂？

> ★★★ ｜ 资深 / 架构师 ｜ 写入成本

**30 秒版回答**

递增主键让新行倾向于写入聚簇索引的右端。右端页也会写满，而且每棵二级索引按自己的键排序。新订单可能追加在主键树末尾，同时插入到某个租户的待支付记录中间。

**深入剖析**

假设订单 10099 支付成功。聚簇记录的 `status` 从 1 变成 2。`k_time` 的键没变，`k_status_time` 则要把旧键标记删除，插入新键。即使主键从未更新，支付回调也会在状态索引上产生写入。

当目标页整理后仍放不下新记录时，可能分配新页、调整记录分布并更新父页。父页空间不足时继续向上处理，根分裂才会增加树高。删除记录需要等旧版本不再被读事务需要，后台清理后才可能回收空间。低于合并阈值时会尝试合并，能否成功还取决于邻页空间。参见[索引物理结构](https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html)和[分裂实现](https://github.com/mysql/mysql-server/blob/mysql-8.4.0/storage/innobase/btr/btr0btr.cc#L2116)。

**追问链**

1. **从 `BIGINT` 换成 `BINARY(16)` 有多大影响？** 假设 1 亿行、4 个都需附带完整主键的二级索引，仅二级叶子记录里的主键就多出 `8 × 4 × 1 亿 = 32 亿` 字节，约 2.98 GiB。还没算内部页和聚簇索引。键宽影响页容量，键值是否随机影响写入位置，要分开讨论。
2. **普通二级索引的写入都能用 Change Buffer 吗？** 先用 `SELECT @@innodb_change_buffering;` 查实例配置。[MySQL 8.4](https://dev.mysql.com/doc/refman/8.4/en/innodb-change-buffer.html) 默认是 `none`，[9.5 起](https://dev.mysql.com/doc/relnotes/mysql/9.7/en/news-9-5-0.html)默认改回 `all`，9.7.4 实测也是 `all`。这里的 `all` 指插入、标记删除和清理三类操作。即使设为 `all`，目标页已在缓冲池时，InnoDB 也会直接修改该页。唯一二级索引通常还要当场检查键值冲突。

## 二、联合索引到底用了哪几列

<a id="q33"></a>

### 15-33 明明显示 `Using index`，还有可能访问聚簇索引吗？

> ★★★ ｜ 资深 ｜ 覆盖索引与 MVCC

**30 秒版回答**

可能。覆盖描述的是查询所需的列能从这棵索引取得。普通一致性读还要判断当前事务能看见哪个版本。二级索引记录没有聚簇记录那样的事务 ID 和回滚指针。若记录带有删除标记，或二级索引页被当前快照之后的事务修改，InnoDB 可能还要访问聚簇记录，必要时用 undo 重建旧版本。

**现场推演**

```sql
SELECT COUNT(*) FROM orders_lab FORCE INDEX (k_status_time)
WHERE tenant_id = 1 AND status = 1;
```

在独立实验库先执行文末造数脚本。两条连接使用同一张表，B 开启自动提交。

| 步骤 | 会话 A（REPEATABLE READ） | 会话 B |
| --- | --- | --- |
| 1 | `START TRANSACTION WITH CONSISTENT SNAPSHOT;`，执行上面的统计，得到 100 | |
| 2 | 保持事务 | `UPDATE orders_lab SET status = 2 WHERE id = 10099;` |
| 3 | 在原事务再次统计，仍为 100 | 执行相同统计，得到 99 |
| 4 | `ROLLBACK;` | `UPDATE orders_lab SET status = 1 WHERE id = 10099;` 恢复样本 |

**追问链**

1. **这能证明回表了多少次吗？** 实测的 100、99、100 只能证明两个读视图看到的版本不同。访问聚簇记录的条件来自 [InnoDB 多版本机制](https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html)，`EXPLAIN` 的 `Using index` 无法给出实际访问聚簇记录的次数。
2. **换成 `SELECT id ... FOR UPDATE` 呢？** 这是锁定读。通过二级索引给记录加排他锁时，InnoDB 还会取得相应聚簇记录并对其加锁。不能按普通快照读推断锁范围。参见[不同 SQL 的加锁规则](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html)。

<a id="q34"></a>

### 15-34 二级索引自带主键，什么时候还值得显式写 `id`？

> ★★★ ｜ 资深 / 架构师 ｜ 索引扩展与排序

**30 秒版回答**

先把隐含的主键列补出来。`k_status_time` 已经按 `(tenant_id, status, created_at, id)` 排列。在这个结构末尾重复声明 `id` 通常没有收益。如果还想把金额放进索引实现覆盖，`id` 放在金额前面就可能决定能否按要求有序输出。

```sql
SELECT id, created_at, amount FROM orders_lab
WHERE tenant_id = 1 AND status = 1
ORDER BY created_at DESC, id DESC LIMIT 20;
```

**深入剖析**

固定租户和状态后，只看剩余列的顺序。按[文末实验](#复现实验)分别指定三种索引，比较有序性与覆盖能力。

| 索引在等值列之后的显式部分 | 实际比较顺序 | 实测 `Extra` | 代价 |
| --- | --- | --- | --- |
| `created_at` | `created_at, id` | `Backward index scan` | 按序读，取金额要回表 |
| `created_at, amount` | `created_at, amount, id` | `Using index; Using filesort` | 覆盖了金额，同一时间内却先按金额排 |
| `created_at, id, amount` | `created_at, id, amount` | `Backward index scan; Using index` | 能覆盖且有序，索引更宽，金额修改也要维护它 |

**追问链**

1. **只取 20 笔，还要为金额建宽索引吗？** 若窄索引能直接按顺序找到 20 笔，先测取这 20 行的成本，再与所有订单写入和修改金额的维护成本比较。只凭 `Using index` 无法做决定。
2. **改成 `created_at DESC, id ASC` 呢？** 全升序索引反向扫描会同时反转两列。要用同一棵树直接输出混合方向，排序段的方向要与要求一致或整体相反。参见[索引扩展](https://dev.mysql.com/doc/refman/8.4/en/index-extensions.html)和 [ORDER BY 优化](https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html)。

<a id="q35"></a>

### 15-35 `>` 和 `IN` 都显示 `range`，为什么扫描区间不同？

> ★★★ ｜ 资深 ｜ 最左前缀与范围边界

**30 秒版回答**

`range` 可以表示一个或多个索引区间。`status > 0` 给出一个范围，后面的时间条件无法替每个状态单独确定起点。`status IN (1,2)` 则可以展开成两个等值前缀，每个前缀再用时间确定下界。

```sql
EXPLAIN ANALYZE
SELECT id, amount
FROM orders_lab FORCE INDEX (k_status_time)
WHERE tenant_id = 1 AND status > 0
  AND created_at >= '2026-01-01 00:16:39';
```

把 `status > 0` 换成 `status IN (1,2)`，分别用 `EXPLAIN FORMAT=TRADITIONAL` 看 `key_len`，用 `EXPLAIN ANALYZE` 看 `over (...)` 中的范围。为比较同一棵树，实验明确指定了索引。

| 条件 | 本例的索引区间 | 实测 `key_len` |
| --- | --- | --- |
| `tenant_id = 1 AND status > 0`，再过滤时间 | 租户 1 下从第一个正状态到该租户末尾 | 5 字节，`INT + TINYINT` |
| `tenant_id = 1 AND status IN (1,2)`，再限制时间 | 各自从 `(1,1,00:16:39)` 和 `(1,2,00:16:39)` 扫到对应状态末尾 | 10 字节，再加 `DATETIME(0)` |

**追问链**

1. **结果一样，可以把 `> 0` 都改成 `IN (1,2)` 吗？** 只有业务保证所有正状态恰好是 1、2 时才等价。增加退款状态 3 后就会漏数据。面试先说清这个前提。
2. **`key_len=10` 能证明每个区间的所有行都满足条件吗？** 它表示使用的最大键前缀字节数，可能还含可空标志、变长字段开销。看实际区间及残余条件，别从一个数字反推全部过滤过程。参见[多列索引范围优化](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)。

<a id="q36"></a>

### 15-36 开启索引下推，减少了扫描量还是回表量？

> ★★★ ｜ 资深 ｜ ICP 与覆盖的区别

**30 秒版回答**

沿用上一题的 `status > 0`。给定相同的范围，索引条件下推（ICP）允许 InnoDB 在二级索引记录上先检查时间，只对通过的记录取金额。缩小扫描区间靠键的排列和范围边界，ICP 主要减少取整行的工作。

**深入剖析**

本例租户 1 的 10,000 条记录都满足 `status > 0`，只有最后 10 条满足时间条件。保持索引和扫描方向相同，在独立会话里对照执行。

```sql
SET @saved_switch = @@SESSION.optimizer_switch;
SET SESSION optimizer_switch = 'index_condition_pushdown=off';
EXPLAIN ANALYZE
SELECT id, amount
FROM orders_lab FORCE INDEX (k_status_time)
WHERE tenant_id = 1 AND status > 0
  AND created_at >= '2026-01-01 00:16:39';
SET SESSION optimizer_switch = @saved_switch;
```

| 实测计划 | 范围扫描节点交给上层的行数 | 最终行数 |
| --- | ---: | ---: |
| 默认开启 ICP，取 `amount` | 10，节点包含 `with index condition` | 10 |
| 关闭 ICP，取 `amount` | 10,000，上层 `Filter` 再过滤 | 10 |
| 默认设置，改取 `id, created_at` | 10,000，覆盖扫描后过滤，无需为金额取行 | 10 |

**追问链**

1. **看到扫描节点 `rows=10` 就说只检查了 10 个叶子条目，错在哪？** 节点输出发生在引擎内部过滤之后。对比 15-35 的范围就能发现，第一种计划仍要检查整个区间。
2. **为什么聚簇索引不用 ICP？** 扫描聚簇索引时已经读到了行记录，没有额外的回表步骤可以省去。另有适用条件限制，例如 InnoDB 虚拟生成列上的二级索引不支持 ICP。参见[索引条件下推](https://dev.mysql.com/doc/refman/8.4/en/index-condition-pushdown-optimization.html)。

<a id="q37"></a>

### 15-37 缺联合索引中间列，为什么还能跳着查？

> ★★★ ｜ 资深 ｜ Skip Scan 与 Index Merge

**30 秒版回答**

给定租户，`k_status_time` 内部仍然先按状态分组，每组里的时间有序。优化器可以枚举不同的状态，为每个状态单独查时间范围，这就是跳跃扫描（Skip Scan）。状态种类多了，反复定位的开销也会增加。

```sql
EXPLAIN FORMAT=TRADITIONAL
SELECT tenant_id, status, created_at
FROM orders_lab FORCE INDEX (k_status_time)
WHERE tenant_id = 1 AND created_at >= '2026-01-01 00:16:39';
```

**追问链**

1. **把投影改成 `id, amount` 会怎样？** 本次原查询出现 `Using index for skip scan`。金额不在索引内，改写后只按租户定位，再用 ICP 过滤。MySQL 8.4 的跳跃扫描要求单表、所需列被索引覆盖、后续列有范围条件，不含 `GROUP BY` 或 `DISTINCT` 等，满足条件后还要比较成本。参见[跳跃扫描适用条件](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html#range-access-skip-scan)。
2. **去掉 `FORCE INDEX` 会怎样？** 本例实际选了 `k_time`，租户和时间能直接界定一个连续区间。指定某棵树是为了观察候选路径，日常查询优先验证优化器的自然选择。
3. **两个单列索引合起来能替代联合索引吗？** Index Merge 合并同一张表上多个索引扫描产生的行标识，可能求交集或并集。它要付出多路扫描和合并的代价，也不能据此推断结果满足指定排序。高频固定组合先比较联合索引能否一次定位并按序输出。参见 [Index Merge](https://dev.mysql.com/doc/refman/8.4/en/index-merge-optimization.html)。

## 三、订单列表的执行计划

<a id="q38"></a>

### 15-38 同样取最新 20 条，为什么一个租户慢得多？

> ★★★ ｜ 资深 / 架构师 ｜ 数据倾斜与提前停止

**30 秒版回答**

两个租户的待支付订单都占 1%，但在时间轴上的位置不同。按时间倒序找，找到第 20 笔待支付订单才能停。租户 1 的待支付订单全在最早的 100 笔里，要跳过最近的 9,900 笔。租户 2 的全在最新的 100 笔里，读 20 笔就够。

```sql
EXPLAIN ANALYZE
SELECT id, created_at
FROM orders_lab FORCE INDEX (k_time)
WHERE tenant_id = 1 AND status = 1
ORDER BY created_at DESC, id DESC
LIMIT 20;
```

**深入剖析**

分别替换租户编号和索引名。四次查询的 `LIMIT` 都返回 20 行，区别在下层索引访问节点。下图从左到右表示读取方向。

```text
时间倒序      最新                                           最早
租户 1        已支付 × 9,900  →  待支付 × 20  | 停止 |  待支付 × 80
租户 2        待支付 × 20  | 停止 |  待支付 × 80  →  已支付 × 9,900
```

| 实测访问路径 | 租户 1 的索引节点输出 | 租户 2 的索引节点输出 | 原因 |
| --- | ---: | ---: | --- |
| `k_time` | 9,920 | 20 | 只能固定租户，要取行检查状态 |
| `k_status_time` | 20 | 20 | 固定租户和状态后，直接倒序读取对应分组 |

租户 1 的计划节选，省略估算和耗时。`loops` 都是 1。

```text
Limit                                              rows=20
  Filter: status = 1                               rows=20
    Index lookup using k_time (tenant_id=1) reverse rows=9920

Limit                                              rows=20
  Covering index lookup using k_status_time
    (tenant_id=1, status=1) reverse                rows=20
```

**追问链**

1. **能说“优化器选错了，换索引快 496 倍”吗？** 不能。9,920 ÷ 20 是这次两个索引节点输出行数的比值。拿掉提示后，本次租户 1 已自然选中 `k_status_time`。延迟还要在相同负载和缓存条件下测。
2. **为什么保留 `k_time`？** 另一个入口要看所有状态的最新订单，`k_status_time` 的状态列会把时间顺序切成多段。先统计这两个入口的流量、尾延迟与写入代价再定。
3. **如果完全没有待支付订单呢？** `k_time` 可能要验证该租户的全部记录才能返回空集，`k_status_time` 可直接定位到空区间。做回归时别漏掉无结果的参数。参见 [LIMIT 优化](https://dev.mysql.com/doc/refman/8.4/en/limit-optimization.html)。

<a id="q39"></a>

### 15-39 单状态查询很快，改成两个状态为什么要排序？

> ★★★ ｜ 资深 ｜ 分组有序与全局有序

**30 秒版回答**

`status = 1` 固定了分组，组内的 `created_at, id` 可以直接倒序读取。`status IN (1,2)` 形成两个分组，即使每组内部都按时间排好，拼接后也无法保证全局时间顺序。在上一题中指定 `k_status_time`，再把等值条件改为 `status IN (1,2)`，树形计划会多一个 `Sort` 节点，表格计划的 `Extra` 里出现 `Using filesort`。这表明需要额外排序，无法单凭这个标记判断是否落盘。

**现场改题**

本例只有两种状态。如果业务保证这两种状态涵盖全部订单，直接用 `k_time` 查租户最新订单即可。如果线上有多种状态，只想从少数指定状态取最新 20 条，可比较以下候选方案。

```sql
SELECT id, created_at
FROM (
    (SELECT id, created_at FROM orders_lab
     WHERE tenant_id = 1 AND status = 1
     ORDER BY created_at DESC, id DESC LIMIT 20)
    UNION ALL
    (SELECT id, created_at FROM orders_lab
     WHERE tenant_id = 1 AND status = 2
     ORDER BY created_at DESC, id DESC LIMIT 20)
) AS candidates
ORDER BY created_at DESC, id DESC LIMIT 20;
```

**追问链**

1. **各取 20 条为什么不漏？** 任一分组第 21 条之前，已有该组 20 条排得更靠前，它不可能进入全局前 20。前提是各分支沿用完全相同的确定性排序和业务过滤，且两个状态互斥。实测外层只收到 40 条候选。
2. **什么时候这个改写划不来？** 目标状态在最近订单里很密集时，按时间读可能很快凑够。状态数量多时，分支数和候选集都会变大。还要看每个分支是否真正有序、能否提前停止。用真实分布比较。
3. **为什么不用 `UNION`？** 同一订单只有一个当前状态，且投影包含唯一的 `id`，两个分支不会重复。这里可以省去去重工作。若分支条件有交集，先明确重复行的业务语义。

<a id="q40"></a>

### 15-40 时间戳重复时怎么翻页？两个等价条件为何性能不同？

> ★★★ ｜ 资深 ｜ 游标分页与范围优化

**30 秒版回答**

按 `created_at DESC, id DESC` 排出唯一顺序，把上一页最后一行的时间和主键一起作为游标。下一页要取更早的记录，以及同一时刻主键更小的记录。只传时间会漏掉同一秒的剩余记录，直接使用 `<=` 又会带回已经读过的行。

假设上一页最后一行是 `(2026-01-01 00:00:08, 10085)`。

```sql
SELECT id, created_at
FROM orders_lab
WHERE tenant_id = 1 AND status = 1
  AND (created_at < '2026-01-01 00:00:08'
       OR (created_at = '2026-01-01 00:00:08' AND id < 10085))
ORDER BY created_at DESC, id DESC
LIMIT 5;
```

**深入剖析**

两种谓词在本例等价，实测都返回 10084、10083、10082、10081、10080。在语句前分别加上 `EXPLAIN FORMAT=TRADITIONAL` 和 `EXPLAIN ANALYZE` 比较。

| 游标条件 | 访问方式 | `key_len` | 索引节点输出 |
| --- | --- | ---: | ---: |
| `(created_at, id) < ('2026-01-01 00:00:08', 10085)` | `ref`，只按租户和状态定位，再过滤 | 5 | 20 |
| 上面展开的 `OR` 条件 | `range`，边界包含时间与主键 | 18 | 5 |

行构造器只覆盖了索引后缀，优化器未必能把它和前面的等值条件组成完整范围。写法是否需要展开，看具体版本和计划。参见[行构造器优化](https://dev.mysql.com/doc/refman/8.4/en/row-constructor-optimization.html)。

**追问链**

1. **为什么不直接 `LIMIT 100000, 5`？** 有序扫描也得先跳过十万条符合条件的记录。延迟关联可减少取整行的次数，仍有跳过记录的成本。游标可以定位边界，代价是无法直接按任意页码跳转。
2. **这样能保证导出不重不漏吗？** 唯一排序解决同值顺序，游标解决从哪继续。跨请求期间若状态变化、排序列被更新或发生补录，结果集合仍会变化。严格的时点导出要另外确定一致性快照或固定待导出的记录集合，并评估长事务对清理旧版本的影响。

<a id="q41"></a>

### 15-41 `rows=100 loops=2` 怎么读？什么时候该更新统计信息？

> ★★★ ｜ 资深 ｜ 执行计划排查

**30 秒版回答**

普通 `EXPLAIN` 的 `rows` 是估算。`EXPLAIN ANALYZE` 中 `actual` 后面的 `rows` 是每次循环平均交给上层的行数，乘 `loops` 才得到该节点大致的总输出。先自底向上找工作量异常的位置，再看是估算失准、重复执行过多，还是已经能按序提前结束。

```sql
EXPLAIN ANALYZE
SELECT o.id, o.created_at
FROM (SELECT 1 AS t UNION ALL SELECT 2) AS u
STRAIGHT_JOIN orders_lab AS o ON o.tenant_id = u.t
WHERE o.status = 1;
```

**深入剖析**

这里用 `STRAIGHT_JOIN` 固定两个租户在外层，方便观察循环。实测内层 `k_status_time` 查找节点显示 `rows=100 loops=2`，每个租户各返回 100 笔，合计 200 笔。`actual time=a..b` 分别表示拿到首行和完成该节点的平均毫秒数。父节点时间包含子节点，逐行相加会重复计算。参见 [EXPLAIN ANALYZE](https://dev.mysql.com/doc/refman/8.4/en/explain.html#explain-analyze)。

**生产实践**

| 先看到的现象 | 接下来验证什么 |
| --- | --- |
| 估计 100 行，实际取了 20 行，上层有 `LIMIT 20` | 是否提前结束。没把区间读完，不能断言基数估错 |
| 已读完整个区间，估算与实际仍相差很大 | 先核对实际绑定参数、数据分布、采样和最近批量变更。必要时在合适窗口用 `ANALYZE TABLE` 刷新统计，再比计划 |
| 状态总体占比很准，个别租户仍很慢 | 检查状态与租户、时间的相关性。单列直方图无法描述这种联合分布，能用范围估算时优化器还会优先采用范围估算 |
| 单次内层访问很少，循环次数却很大 | 回看外层是否提前过滤、连接键是否唯一，定位重复访问来自哪个业务入口 |

**追问链**

1. **能直接把生产慢 SQL 放进 `EXPLAIN ANALYZE` 吗？** 它会实际执行。先看普通计划，再在可控副本或实验库里用有代表性的参数复现，控制数据量和执行时间。
2. **什么时候用 `FORCE INDEX`？** 先保留自然计划，再把候选索引当作对照实验。MySQL 8.4 对符合特定条件的单索引强制提示可能跳过索引探测，估算成本也会改变。对照实际输出、耗时和结果一致性。参见[统计信息](https://dev.mysql.com/doc/refman/8.4/en/optimizer-statistics.html)和[范围估算](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)。

<a id="q42"></a>

### 15-42 `key` 有值就说明时间条件用上了索引吗？

> ★★ ｜ 资深 ｜ 函数与类型转换

**30 秒版回答**

先分清用哪个索引、用哪些列定位。即使 `key=k_time`，也可能只按租户定位，逐条计算日期。直接比较原始时间列的左右边界，才有机会跳到目标日期。下面故意查询没有订单的一天，区别更容易看清。

```sql
EXPLAIN ANALYZE
SELECT id, created_at FROM orders_lab FORCE INDEX (k_time)
WHERE tenant_id = 1 AND DATE(created_at) = '2026-01-02';

EXPLAIN ANALYZE
SELECT id, created_at FROM orders_lab FORCE INDEX (k_time)
WHERE tenant_id = 1 AND created_at >= '2026-01-02 00:00:00'
                    AND created_at <  '2026-01-03 00:00:00';
```

两次都返回空集，都是覆盖查询。将两条语句的 `EXPLAIN ANALYZE` 换成 `EXPLAIN FORMAT=TRADITIONAL`，再对照两种输出。第一条实测 `key_len=4`，索引节点输出该租户的 10,000 行再过滤。第二条 `key_len=9`，按租户和时间划定范围，索引节点输出 0 行。空结果也要定位边界，不能据此推出零次页访问。

**追问链**

1. **为什么用左闭右开？** 不必猜最后一秒的小数精度。若按业务时区统计，把当天和次日的零点分别换算到存储口径，再绑定边界参数。
2. **Java 里把字符串订单号绑定成 `long` 会怎样？** 若库里是 `VARCHAR`，按数字比较可能令 `'0012'` 和 `'12'` 同时命中，还无法按原字符串键直接点查。先核对字段定义和 JDBC 绑定类型，保留订单号的字符串语义。参见[类型转换](https://dev.mysql.com/doc/refman/8.4/en/type-conversion.html)。

## 四、并发与索引变更

<a id="q43"></a>

### 15-43 锁定查询返回空集，为什么还能挡住插入？

> ★★★ ｜ 资深 ｜ 索引间隙与事务隔离

**30 秒版回答**

看事务隔离级别、实际搜索的索引和键是否存在。可重复读下，通过主键唯一等值命中已有记录，通常只锁该记录。若要锁的键不存在，InnoDB 可锁住它应该落入的间隙。相邻键是 10 和 20，查 15 时，另一个事务插入 12 也在这个间隙里。

**双会话实验**

在空的实验库准备一次。

```sql
CREATE TABLE gap_lab (id INT PRIMARY KEY) ENGINE=InnoDB;
INSERT INTO gap_lab VALUES (10), (20);
```

**会话 A** 执行后保留事务。

```sql
SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;
START TRANSACTION;
SELECT id FROM gap_lab WHERE id = 15 FOR UPDATE;
```

**会话 B** 依次执行，第二句等待时切回 A。

```sql
START TRANSACTION;
INSERT INTO gap_lab VALUES (12);
```

**会话 A** 查询锁，再释放阻塞。

```sql
SELECT index_name, lock_mode, lock_status, lock_data
FROM performance_schema.data_locks
WHERE object_schema = DATABASE()
  AND object_name = 'gap_lab' AND lock_type = 'RECORD';
ROLLBACK;
```

**会话 B** 等插入完成后执行 `ROLLBACK;`，恢复初始数据。两边都使用专门的实验连接，结束后断开。

**追问链**

1. **为什么锁信息写的是 20？** 本次实测 A 在 `PRIMARY` 上持有 `X,GAP`，`LOCK_DATA=20` 标识右侧相邻记录，被保护的是 20 之前的间隙 `(10,20)`。B 请求 `X,GAP,INSERT_INTENTION` 并等待。还可用 `performance_schema.data_lock_waits` 确认谁阻塞了谁。
2. **A 改成 `READ COMMITTED` 呢？** 用新事务重做，实测 B 可以立即插入。该级别下一般搜索不锁间隙，外键检查和重复键检查有例外。普通一致性读也不能套用此处 `FOR UPDATE` 的结论。
3. **`UNIQUE(tenant_id, order_no)` 只查租户，能按唯一点查推断吗？** 只给出前缀无法唯一确定一条记录，要看实际扫描的范围。参见 [InnoDB 锁](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html)和[隔离级别](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)。

<a id="q44"></a>

### 15-44 长索引包含短索引的前缀，就能直接删短索引吗？

> ★★★ ｜ 资深 / 架构师 ｜ 冗余索引与上线验证

**30 秒版回答**

先把隐含主键补齐，再比较过滤、排序、覆盖、唯一约束和实际开销。`(tenant_id)` 与 `(tenant_id, created_at)` 都能查一个租户，但前者在同一租户内按 `id` 排序，后者先按时间排序。查询编号最大的五笔订单时，两者的访问成本可能完全不同。

```sql
ALTER TABLE orders_lab ADD INDEX k_tenant (tenant_id);
EXPLAIN ANALYZE
SELECT id FROM orders_lab FORCE INDEX (k_tenant)
WHERE tenant_id = 1 ORDER BY id DESC LIMIT 5;
EXPLAIN ANALYZE
SELECT id FROM orders_lab FORCE INDEX (k_time)
WHERE tenant_id = 1 ORDER BY id DESC LIMIT 5;
```

本次指定 `k_tenant` 后倒序读出 5 行，指定 `k_time` 后输出 10,000 行再排序。两者都覆盖查询。去掉提示还可能选择按主键逆序扫描。是否值得保留短索引要结合自然计划和真实业务参数。

**生产实践**

1. **查依赖**。核对唯一性、外键依赖、显式索引提示、报表和低频定时任务。实例重启或统计窗口太短，都会让「未使用」的证据失真。
2. **先做可逆验证**。在实验库把候选索引设为不可见，对比不带提示的原始查询。线上变更还要评估元数据锁等待、慢查询和回退窗口。

```sql
ALTER TABLE orders_lab ALTER INDEX k_tenant INVISIBLE;
EXPLAIN ANALYZE
SELECT id FROM orders_lab
WHERE tenant_id = 1 ORDER BY id DESC LIMIT 5;
ALTER TABLE orders_lab ALTER INDEX k_tenant VISIBLE;
```

3. **看完整业务周期**。追踪关键查询的 P95、P99、扫描行数、排序和错误率。不可见期间索引依然被写入维护，唯一约束依然生效。这个实验能评估读路径依赖，不能量出真正删除后的写入收益。参见[不可见索引](https://dev.mysql.com/doc/refman/8.4/en/invisible-indexes.html)。

**追问链**

**有更长的唯一索引就能删短唯一索引吗？** `UNIQUE(tenant_id, order_no, status)` 允许同一租户和订单号出现不同状态的两行，`UNIQUE(tenant_id, order_no)` 会拒绝。先核对业务唯一性，性能对比不能替代约束检查。

## 复现实验

在独立的空数据库中执行[共用题干](#共用题干)的 `CREATE TABLE orders_lab`，然后运行下面的 SQL。每个租户 10,000 行，时间从 2026 年 1 月 1 日 00:00:00 到 00:16:39。租户 1 的前 100 笔和租户 2 的后 100 笔为待支付。

```sql
INSERT INTO orders_lab (id, tenant_id, status, created_at, amount)
WITH d AS (
    SELECT 0 AS i UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3
    UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7
    UNION ALL SELECT 8 UNION ALL SELECT 9
), seq AS (
    SELECT a.i + 10*b.i + 100*c.i + 1000*e.i AS n
    FROM d a CROSS JOIN d b CROSS JOIN d c CROSS JOIN d e
), tenants AS (SELECT 1 AS t UNION ALL SELECT 2)
SELECT t * 10000 + n, t,
       IF((t = 1 AND n < 100) OR (t = 2 AND n >= 9900), 1, 2),
       TIMESTAMPADD(SECOND, n DIV 10, '2026-01-01 00:00:00'), 100 + n
FROM tenants CROSS JOIN seq
ORDER BY t, n;

ANALYZE TABLE orders_lab;

SELECT tenant_id, status, COUNT(*), MIN(created_at), MAX(created_at)
FROM orders_lab
GROUP BY tenant_id, status
ORDER BY tenant_id, status;
```

**核对结果**　两个租户的状态 1 都有 100 行，状态 2 都有 9,900 行。状态 1 的时间范围分别为 00:00:00～00:00:09 和 00:16:30～00:16:39。

**复现 15-34 的宽索引对照**　以下两个新索引默认不可见，只在当前实验会话启用。把下面的查询执行三次，`FORCE INDEX` 括号里依次填 `k_status_time`、`k_wide`、`k_ordered`，比较 `Extra`，完成后恢复会话设置。

```sql
ALTER TABLE orders_lab
    ADD KEY k_wide (tenant_id, status, created_at, amount) INVISIBLE,
    ADD KEY k_ordered (tenant_id, status, created_at, id, amount) INVISIBLE;
SET @old_switch = @@SESSION.optimizer_switch;
SET SESSION optimizer_switch = 'use_invisible_indexes=on';

EXPLAIN FORMAT=TRADITIONAL
SELECT id, created_at, amount FROM orders_lab FORCE INDEX (k_status_time)
WHERE tenant_id = 1 AND status = 1
ORDER BY created_at DESC, id DESC LIMIT 20;

SET SESSION optimizer_switch = @old_switch;
```

**实验边界**　文中 GitHub 源码链接固定在 8.4.0 标签。8.4.13 基线实验使用 16 KiB 页，初始隔离级别为 `REPEATABLE READ`。9.7.4 复跑 15-34～15-42 和 15-44 时，表中列出的访问路径和索引节点实际输出行数与基线一致。例如 15-38 指定 `k_time` 时两个租户仍分别输出 9,920 行和 20 行。估算行数、成本和耗时会变化，换数据或改配置后要重新看计划。
