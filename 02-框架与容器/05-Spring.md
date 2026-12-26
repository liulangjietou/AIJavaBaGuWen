# 05 · Spring

> 适用岗位：Java 资深开发 / 架构师
> 版本基线：Spring Framework 6.x / 7.x，Spring Boot 3.x / 4.x（最新为 2026 年 11 月发布的 Framework 7.1 和 Boot 4.2）
> 事实核对：标「已核对」「实测」的结论来自本机 Maven 仓库中 Spring Framework 7.0.6、Spring Boot 4.0.4 的源码和运行结果；7.1、4.1、4.2 的变化来自官方发行说明，未在本机运行
> 相关分类：[《01 Java 基础》](../01-Java核心/01-Java基础.md)（动态代理、注解、SPI）、[《12 Spring Cloud》](../03-分布式与微服务/12-SpringCloud.md)、[《15 MySQL》](../04-数据存储/15-MySQL.md)（事务隔离级别）、[《30 设计模式》](../07-工程实践与稳定性/30-设计模式.md)

## 题目索引

| 编号 | 题目 | 难度 | 层级 |
| --- | --- | --- | --- |
| [05-01](#05-01-ioc-和-di-的本质是什么beanfactory-和-applicationcontext-有什么区别) | IoC 和 DI 的本质是什么？BeanFactory 和 ApplicationContext 有什么区别？ | ★ | 资深 |
| [05-02](#05-02-applicationcontext-的启动流程refresh-方法) | ApplicationContext 的启动流程（refresh 方法） | ★★★ | 资深 |
| [05-03](#05-03-bean-的生命周期) | Bean 的生命周期 | ★★★ | 资深 |
| [05-04](#05-04-beanfactorypostprocessor-和-beanpostprocessor-有什么区别各自的典型应用) | BeanFactoryPostProcessor 和 BeanPostProcessor 有什么区别？各自的典型应用？ | ★★★ | 资深 / 架构师 |
| [05-05](#05-05-spring-如何解决循环依赖为什么需要三级缓存) | Spring 如何解决循环依赖？为什么需要三级缓存？ | ★★★ | 资深 |
| [05-06](#05-06-为什么推荐构造器注入autowired-和-resource-有什么区别) | 为什么推荐构造器注入？@Autowired 和 @Resource 有什么区别？ | ★★ | 资深 |
| [05-25](#05-25-怎样让某个-bean-先初始化orderdependson-和构造器注入怎么选) | 怎样让某个 Bean 先初始化？@Order、@DependsOn 和构造器注入怎么选？ | ★★ | 资深 |
| [05-26](#05-26-注入一组-channel-时map-的键从哪里来如何按环境切换实现) | 注入一组 Channel 时，Map 的键从哪里来？如何按环境切换实现？ | ★★ | 资深 |
| [05-07](#05-07-bean-的作用域与线程安全单例-bean-中如何使用原型-bean) | Bean 的作用域与线程安全；单例 Bean 中如何使用原型 Bean？ | ★★ | 资深 |
| [05-08](#05-08-factorybean-是什么configuration-的-proxybeanmethods-有什么作用) | FactoryBean 是什么？@Configuration 的 proxyBeanMethods 有什么作用？ | ★★ | 资深 |
| [05-09](#05-09-spring-aop-的实现原理) | Spring AOP 的实现原理 | ★★★ | 资深 |
| [05-10](#05-10-transactional-的实现原理) | @Transactional 的实现原理 | ★★★ | 资深 |
| [05-11](#05-11-事务传播行为有哪些怎么用) | 事务传播行为有哪些？怎么用？ | ★★ | 资深 |
| [05-12](#05-12-transactional-失效的常见场景) | @Transactional 失效的常见场景 | ★★★ | 资深 |
| [05-13](#05-13-事务中发-mq调远程接口如何保证一致性) | 事务中发 MQ、调远程接口，如何保证一致性？ | ★★★ | 架构师 |
| [05-14](#05-14-spring-mvc-的请求处理流程) | Spring MVC 的请求处理流程 | ★★ | 资深 |
| [05-22](#05-22-全局异常处理是怎么实现的filter拦截器aop-里抛的异常它都能接住吗) | 全局异常处理是怎么实现的？Filter、拦截器、AOP 里抛的异常它都能接住吗？ | ★★ | 资深 |
| [05-23](#05-23-参数校验怎么做valid-和-validated-有什么区别校验为什么会不生效) | 参数校验怎么做？`@Valid` 和 `@Validated` 有什么区别？校验为什么会不生效？ | ★★ | 资深 |
| [05-24](#05-24-webflux-和-spring-mvc-有什么区别有了虚拟线程还需要响应式吗) | WebFlux 和 Spring MVC 有什么区别？有了虚拟线程，还需要响应式吗？ | ★★★ | 资深 / 架构师 |
| [05-27](#05-27-spring-mvc-怎么逐条推送结果客户端断开后谁停掉上游) | Spring MVC 怎么逐条推送结果？客户端断开后谁停掉上游？ | ★★ | 资深 / 架构师 |
| [05-15](#05-15-spring-boot-自动配置的原理) | Spring Boot 自动配置的原理 | ★★★ | 资深 |
| [05-16](#05-16-spring-boot-的启动流程) | Spring Boot 的启动流程 | ★★ | 资深 |
| [05-17](#05-17-如何设计一个自定义-starter) | 如何设计一个自定义 Starter？ | ★★ | 架构师 |
| [05-18](#05-18-配置的加载优先级value-和-configurationproperties-怎么选) | 配置的加载优先级；@Value 和 @ConfigurationProperties 怎么选？ | ★★ | 资深 |
| [05-19](#05-19-spring-的事件机制及其使用注意事项) | Spring 的事件机制及其使用注意事项 | ★★ | 资深 |
| [05-20](#05-20-async-的原理与常见坑) | @Async 的原理与常见坑 | ★★ | 资深 |
| [05-28](#05-28-async-和-transactional-放在一起订单回滚了为什么通知还会成功) | @Async 和 @Transactional 放在一起，订单回滚了为什么通知还会成功？ | ★★★ | 资深 |
| [05-21](#05-21-spring-6--7-和-spring-boot-3--4-有哪些重要变化) | Spring 6 / 7 和 Spring Boot 3 / 4 有哪些重要变化？ | ★★★ | 架构师 |
| [05-29](#05-29-同样写-retryable为什么迁移后多调用了一次下游还收到了重复请求) | 同样写 @Retryable，为什么迁移后多调用了一次，下游还收到了重复请求？ | ★★★ | 资深 |

## 知识地图

```mermaid
flowchart LR
    ROOT["Spring"] --> IOC["IoC 容器<br/>refresh 流程 · Bean 生命周期 · 扩展点 · 循环依赖"]
    ROOT --> AOP["AOP<br/>代理创建 · 通知链"]
    ROOT --> TX["事务<br/>原理 · 传播行为 · 失效场景 · 事务事件"]
    ROOT --> MVC["Web<br/>DispatcherServlet · 异常处理<br/>参数校验 · WebFlux"]
    ROOT --> BOOT["Spring Boot<br/>自动配置 · 启动流程 · Starter · 配置"]
    ROOT --> MISC["事件 · @Async"]
    ROOT --> NEW["版本演进<br/>Spring 6 / 7 · Boot 3 / 4"]
    IOC -->|"BeanPostProcessor 是 AOP 的入口"| AOP
    AOP -->|"事务是 AOP 的一个应用"| TX
```

---

## 一、IoC 容器

### 05-01 IoC 和 DI 的本质是什么？BeanFactory 和 ApplicationContext 有什么区别？

> ★ ｜ 资深 ｜ 高频

**考察意图**：能否说出 IoC 解决的真实问题，而不是背定义。

**30 秒版回答**

- **IoC（控制反转）**：对象不再自己创建和查找依赖，而是由容器创建对象、组装依赖、管理生命周期。"控制"指的是对象的创建和依赖关系的组装权，"反转"指这个权力从业务代码转移给了容器。
- **DI（依赖注入）**：IoC 的实现方式，容器通过构造函数、setter 或字段把依赖传进来。
- 解决的问题：**解耦**（依赖接口而不是具体实现，替换实现不改调用方）、**可测试**（测试时注入 Mock）、**统一管理横切逻辑**（因为对象由容器创建，容器才有机会给它包一层代理，实现事务、缓存、权限）。
- BeanFactory 提供按名称或类型获取 Bean、查询类型和作用域等能力。单独使用 `DefaultListableBeanFactory` 时，注册普通单例定义并不会立即创建对象。ApplicationContext 扩展了 BeanFactory，提供国际化、事件发布、资源加载和环境配置等能力。常规刷新流程会**预先创建非延迟单例**，让部分配置错误在启动时暴露。

**追问链**

1. **IoC 和"工厂模式"有什么区别？**
   工厂模式中，调用方仍然主动向工厂要对象；IoC 中，调用方只声明需要什么，由容器在创建它时主动注入，调用方对"依赖从哪来"完全无感知。
2. **为什么 ApplicationContext 要预先创建单例？**
   把依赖缺失、配置错误、初始化失败等问题提前到启动阶段暴露，而不是等到第一次请求才失败。代价是启动更慢，可以对少数重量级的 Bean 使用 `@Lazy`。

**追问　组件扫描能发现的几个注解，语义有什么区别？**

`@Component` 是通用组件标记。`@Service` 表明服务角色，本身不启用事务。`@Repository` 标识持久层，在配置持久化异常翻译后处理器等条件具备时可参与异常翻译。`@Controller` 供 MVC 识别控制器，`@RestController` 还组合了响应体语义。普通 Spring 提供容器等能力，Boot 基于这些能力组合依赖、外部配置、自动配置和启动约定。参见 [组件扫描](https://docs.spring.io/spring-framework/reference/core/beans/classpath-scanning.html)。

**追问　Spring 和 Spring Boot 分别帮一个支付服务做了什么？**

Spring 管理渠道实现、业务服务及它们的依赖，通过代理应用事务或监控规则。Boot 在这些能力之上提供依赖组合、外部配置、自动配置和可执行应用入口。业务仍要定义渠道选择与失败处理。比如把一组渠道实现注入路由器，启动时按业务码建立索引并拒绝重复项，调用时显式处理未知渠道。不要让外部请求直接决定容器中的 Bean 名称，相关注入规则见 05-26。

**追问　没有直接标注 @Component 的类，为什么也能注入？**

区分扫描和显式注册。自定义注解可以通过元注解间接带上 `@Component`，扫描范围包含该类、注解在运行期可见且满足筛选条件时，就能识别它。完全不带注解的第三方类也能由配置类的 `@Bean` 方法返回，或通过 `@Import` 引入。排查时先查该类型的 Bean 定义及其注册来源。仅在另一个组件中声明一个字段不会自动注册这个类。

---

### 05-02 ApplicationContext 的启动流程（refresh 方法）

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：是否读过 `AbstractApplicationContext.refresh()`，能否说清楚各类扩展点在哪一步生效。

**30 秒版回答**

`refresh()` 的主要步骤（已核对 Spring 7.0.6 源码）：

1. `prepareRefresh`：记录启动时间，初始化并校验环境属性；
2. `obtainFreshBeanFactory`：获取 BeanFactory（在 XML 时代还会在这里加载 Bean 定义）；
3. `prepareBeanFactory`：配置类加载器、表达式解析器，注册几个内置的 BeanPostProcessor 和环境相关的 Bean；
4. `postProcessBeanFactory`：留给子类的扩展，例如 Web 容器注册与请求、会话相关的作用域；
5. **`invokeBeanFactoryPostProcessors`**：执行所有 BeanFactoryPostProcessor。**配置类的解析（`@ComponentScan`、`@Import`、`@Bean`）就发生在这一步**，由 `ConfigurationClassPostProcessor` 完成，Spring Boot 的自动配置也在这里被导入；
6. **`registerBeanPostProcessors`**：实例化并注册所有 BeanPostProcessor，它们会作用于之后创建的所有 Bean；
7. `initMessageSource`：国际化；
8. `initApplicationEventMulticaster`：事件广播器；
9. `onRefresh`：留给子类。以 Boot 4.0.4 的内嵌 Tomcat 为例，此时创建服务器、启动内部组件，连接器尚未接收请求；
10. `registerListeners`：注册事件监听器，发布之前积压的早期事件；
11. **`finishBeanFactoryInitialization`**：实例化所有非延迟的单例 Bean，Bean 的生命周期（见 05-03）就在这一步走完；
12. `finishRefresh`：生命周期处理器启动配置为自动启动的 `SmartLifecycle` 组件，包括上例中启动连接器的组件，然后发布 `ContextRefreshedEvent`。

**深入剖析**

```mermaid
flowchart TD
    A["prepareRefresh<br/>准备环境"] --> B["obtainFreshBeanFactory<br/>获取 BeanFactory"]
    B --> C["prepareBeanFactory<br/>注册内置组件"]
    C --> D["postProcessBeanFactory<br/>子类扩展"]
    D --> E["invokeBeanFactoryPostProcessors<br/>解析配置类，注册 Bean 定义<br/>自动配置在这里导入"]
    E --> F["registerBeanPostProcessors<br/>注册 Bean 后置处理器"]
    F --> G["initMessageSource / initApplicationEventMulticaster"]
    G --> H["onRefresh<br/>创建内嵌服务器，初始化 Tomcat"]
    H --> I["registerListeners"]
    I --> J["finishBeanFactoryInitialization<br/>创建所有非延迟单例 Bean"]
    J --> K["finishRefresh<br/>启动连接器，发布 ContextRefreshedEvent"]
```

**追问链**

1. **为什么 BeanFactoryPostProcessor 要在 BeanPostProcessor 之前执行？**
   前者修改 Bean 的**定义**，通常发生在普通业务 Bean 实例化之前。后者处理 Bean 的**实例**。若前者主动获取业务 Bean，可能触发过早实例化，见 05-04。
2. **refresh 过程中某个 Bean 创建失败会怎样？**
   捕获异常后会销毁已经创建的单例 Bean，并把上下文标记为未激活，然后重新抛出异常，应用启动失败。

---

### 05-03 Bean 的生命周期

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否按源码顺序讲清楚，并知道各个回调的适用场景。

**30 秒版回答**

以普通单例为例，`AbstractAutowireCapableBeanFactory.doCreateBean` 负责创建、初始化和按需登记销毁回调。完整生命周期如下（已核对 Spring 7.0.6 源码）：

1. **实例化**：`createBeanInstance`，通过构造函数或工厂方法创建对象；
2. **合并 Bean 定义后处理**：`applyMergedBeanDefinitionPostProcessors`，例如 `AutowiredAnnotationBeanPostProcessor` 在这里找出带 `@Autowired` 的注入点；
3. **按需准备早期引用**：容器允许循环引用且单例正在创建时，`addSingletonFactory` 把工厂放进三级缓存。只有其他 Bean 提前索取它，才需要生成早期引用，见 05-05；
4. **属性填充**：`populateBean`，完成依赖注入；
5. **初始化**：`initializeBean`，依次为：
   - Aware 回调（`BeanNameAware`、`BeanClassLoaderAware`、`BeanFactoryAware`）；
   - `BeanPostProcessor.postProcessBeforeInitialization`（注解容器中的 `CommonAnnotationBeanPostProcessor` 在此处理 `@PostConstruct`，`ApplicationContextAware` 等也由相应处理器在这一阶段回调）；
   - `InitializingBean.afterPropertiesSet`，然后是自定义的 init-method；
   - `BeanPostProcessor.postProcessAfterInitialization`（**AOP 代理通常在这里创建**）；
6. **登记销毁回调并交付使用**：`registerDisposableBeanIfNecessary` 按需登记，容器缓存最终对外暴露的单例引用；
7. **销毁**：容器关闭时依次执行 `@PreDestroy`、`DisposableBean.destroy`、自定义的 destroy-method。

**深入剖析**

```mermaid
flowchart TD
    A["实例化<br/>createBeanInstance"] --> B["合并 Bean 定义后处理<br/>找出 @Autowired 等注入点"]
    B --> C["允许循环引用时<br/>登记早期引用工厂"]
    C --> D["属性填充 populateBean<br/>依赖注入"]
    D --> E["Aware 回调<br/>BeanName / ClassLoader / BeanFactory"]
    E --> F["BeanPostProcessor 前置处理<br/>@PostConstruct · ApplicationContextAware"]
    F --> G["afterPropertiesSet<br/>init-method"]
    G --> H["BeanPostProcessor 后置处理<br/>创建 AOP 代理"]
    H --> I["按需登记销毁回调<br/>放入一级缓存，可以使用"]
    I --> J["容器关闭：@PreDestroy<br/>destroy() · destroy-method"]
```

**追问　升级后初始化方法仍能编译，为什么不再执行？**

先查注解的包名和负责识别它的后置处理器。本机在类路径同时放入两套注解 API，用两个不同的方法分别标记 `javax.annotation.PostConstruct` 和 `jakarta.annotation.PostConstruct`。Spring 6.1.17、6.2.11 的注解容器执行了两个方法，7.0.6 的默认处理器只执行后者，随后才是 `afterPropertiesSet()` 和自定义 init 方法。旧 API 仍在类路径只保证能引用旧注解。迁移应统一到 Jakarta，避免把同一段业务初始化重复注册。

**追问链**

1. **`@PostConstruct` 和构造函数里做初始化有什么区别？**
   构造函数执行时依赖还没有注入（字段注入和 setter 注入的情况下），而 `@PostConstruct` 通常在当前 Bean 的属性注入之后执行。循环依赖中的早期引用未必完成初始化。此时通过 this 调本类事务方法不会经过事务代理。
2. **原型 Bean 的销毁回调会执行吗？**
   不会。容器创建原型 Bean 后就不再管理它，需要使用方自己释放资源。
3. **想在所有单例都创建完之后执行一段逻辑，应该用什么？**
   `SmartInitializingSingleton.afterSingletonsInstantiated()`，或者监听 `ContextRefreshedEvent`；在 Spring Boot 中更常用 `ApplicationRunner` / `CommandLineRunner`，或监听 `ApplicationReadyEvent`。

---

### 05-04 BeanFactoryPostProcessor 和 BeanPostProcessor 有什么区别？各自的典型应用？

> ★★★ ｜ 资深 / 架构师 ｜ 中频

**考察意图**：是否理解 Spring 的扩展体系，能否用它们实现框架级功能。

**30 秒版回答**

| 维度 | BeanFactoryPostProcessor | BeanPostProcessor |
| --- | --- | --- |
| 作用对象 | Bean **定义**（BeanDefinition） | Bean **实例** |
| 执行时机 | 容器刷新期间，通常早于普通业务 Bean 的实例化 | 基本接口提供初始化前后的回调，扩展接口还可介入实例化、属性填充等阶段 |
| 能做什么 | 修改、新增、删除 Bean 定义 | 修改实例，或返回一个包装后的对象（代理） |
| 典型实现 | `ConfigurationClassPostProcessor`（解析配置类）、`PropertySourcesPlaceholderConfigurer`（解析 `${}` 占位符）、MyBatis 的 `MapperScannerConfigurer`（为每个 Mapper 接口注册 Bean 定义） | `AutowiredAnnotationBeanPostProcessor`（依赖注入）、`CommonAnnotationBeanPostProcessor`（`@PostConstruct`、`@Resource`）、`AbstractAutoProxyCreator`（AOP 代理）、`AsyncAnnotationBeanPostProcessor`（`@Async`） |

- `BeanDefinitionRegistryPostProcessor` 是 BeanFactoryPostProcessor 的子接口，专门用于**注册新的 Bean 定义**，比普通的 BeanFactoryPostProcessor 更早执行。

**深入剖析**

MyBatis 的 Mapper 接口能被 `@Autowired` 注入，就是两类扩展点配合的结果：

```mermaid
flowchart LR
    A["MapperScannerConfigurer<br/>BeanDefinitionRegistryPostProcessor"] -->|"扫描 Mapper 接口<br/>为每个接口注册 Bean 定义"| B["Bean 定义<br/>beanClass = MapperFactoryBean"]
    B -->|"finishBeanFactoryInitialization"| C["MapperFactoryBean.getObject()"]
    C -->|"sqlSession.getMapper()"| D["JDK 动态代理<br/>MapperProxy"]
    D --> E["注入到 Service"]
```

**追问链**

1. **在 BeanFactoryPostProcessor 里注入普通 Bean 会有什么问题？**
   这个阶段适合处理定义。提前调用 `getBean` 可能让普通单例错过字段注入或 AOP 代理。本机 Spring 7.0.6 中，在工厂后处理器里取出客户端，刷新结束后其 `@Autowired` 字段仍为 null。去掉这次提前取用，字段正常赋值。此时连检查提前创建的 `BeanPostProcessorChecker` 都还没注册，不能靠有无告警判断。用 `@Bean` 声明这类处理器时宜用静态方法，避免提前创建配置类。业务初始化顺序见 05-25。
2. **要给所有带某个注解的 Bean 自动加一层功能（比如方法耗时监控），怎么做？**
   写一个 BeanPostProcessor，在 `postProcessAfterInitialization` 中判断类或方法上是否有该注解，有就返回一个代理对象。更规范的做法是实现一个 Advisor（切点 + 通知），交给 Spring 已有的自动代理机制统一处理，这样能和事务等其他切面正确地排序与合并。

---

### 05-05 Spring 如何解决循环依赖？为什么需要三级缓存？

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否准确讲出三级缓存各自的作用，以及为什么不能只用两级。

**30 秒版回答**

- 三级缓存都在 `DefaultSingletonBeanRegistry` 中（已核对 Spring 7.0.6 源码）：
  - 一级 `singletonObjects`：完全初始化好的单例；
  - 二级 `earlySingletonObjects`：提前暴露的、尚未完成初始化的早期引用；
  - 三级 `singletonFactories`：能够生成早期引用的 `ObjectFactory`。
- 以 A 依赖 B、B 依赖 A 为例：
  1. 创建 A：实例化后，把"获取 A 早期引用"的工厂放入三级缓存，然后给 A 注入属性，发现需要 B；
  2. 创建 B：实例化后注入属性，发现需要 A，于是依次查一级、二级缓存都没有，在三级缓存中找到 A 的工厂，调用它得到 A 的早期引用，放入二级缓存，并删除三级缓存中的工厂；
  3. B 完成初始化，放入一级缓存；
  4. 回到 A，注入 B，完成初始化，放入一级缓存。
- **为什么需要第三级**：如果 A 需要被 AOP 代理，B 拿到的应该是 **A 的代理**，而不是原始对象。但代理通常在初始化的最后一步才创建。三级缓存中的工厂调用 `getEarlyBeanReference`，让 `AbstractAutoProxyCreator` 在**确实发生循环依赖时**才提前创建代理；没有循环依赖时就不提前，保持"初始化完成后再代理"的正常流程。
- 解决不了的情况：**构造器注入的循环依赖**（实例化之前就需要对方，无法提前暴露）、原型 Bean 的循环依赖。涉及 `@Async` 时要看哪一端暴露了早期引用，以及最终是否又被包装。
- **Spring Boot 2.6 起默认禁止循环依赖**（`spring.main.allow-circular-references` 默认 false，已核对 Boot 4.0.4 源码），出现循环依赖时启动直接失败。

**深入剖析**

```mermaid
sequenceDiagram
    participant C as 容器
    participant L3 as 三级缓存 singletonFactories
    participant L2 as 二级缓存 earlySingletonObjects
    participant L1 as 一级缓存 singletonObjects
    C->>C: 实例化 A（原始对象）
    C->>L3: 放入 A 的 ObjectFactory
    C->>C: 填充 A 的属性，需要 B
    C->>C: 实例化 B，填充 B 的属性，需要 A
    C->>L1: 查找 A：没有
    C->>L2: 查找 A：没有
    C->>L3: 找到 A 的工厂，调用 getEarlyBeanReference
    Note over C,L3: 需要代理时，这里提前生成 A 的代理
    L3->>L2: 早期引用放入二级缓存，移除三级缓存中的工厂
    C->>C: B 注入 A 的早期引用，完成初始化
    C->>L1: B 放入一级缓存
    C->>C: A 注入 B，完成初始化
    C->>L1: A 放入一级缓存（与 B 持有的是同一个对象或代理）
```

**追问链**

1. **只用二级缓存行不行？**
   如果在实例化之后**立刻**为每个 Bean 创建代理并放入二级缓存，二级缓存在功能上就够了。代价是所有需要代理的 Bean 都要提前创建代理，违背了"代理在初始化完成后创建"的设计，也可能让一些后置处理器看到的对象不一致。三级缓存的意义在于**延迟决策**：只有真的发生循环依赖时才提前创建代理。
2. **遇到循环依赖，正确的处理方式是什么？**
   循环依赖通常意味着职责划分有问题。优先**重构**：抽出公共逻辑到第三个 Bean，或者用事件解耦。临时手段才是 `@Lazy`（注入一个延迟解析的代理）或重新打开 `allow-circular-references`。

**追问　同一对 Bean 在普通 Spring 容器能启动，换成 Boot 就失败，先看哪里？**

本机 Spring Framework 7.0.6 单独创建 `AnnotationConfigApplicationContext`，注册两个相互字段注入的普通单例，拿到的 `a.right.left` 与 `a` 是同一引用。Boot 还会设置是否允许提前暴露循环引用。若禁用，工厂根本不会走上述提前暴露分支。判断时要分别检查容器配置、注入发生的阶段和最终对象是否需要代理。

**同样的循环为什么调换创建顺序才报错？** 本机在上述 Spring 版本启用 `@EnableAsync`，让相互字段注入的 A、B 都延迟创建，只有 A 声明异步方法。先取 A 时，B 收到尚未包装的 A，A 初始化后又被异步代理包装，触发 `BeanCurrentlyInCreationException`。换一个新容器先取 B，提前暴露的是 B，A 可以先完成代理创建再注入 B，本次成功。调整顺序可用于定位，修复仍应解除循环。

`@Lazy` 放在注入点会让一端先拿到延迟解析代理。如果构造器或初始化回调立即调用它，创建环仍可能在启动期出现。只把类标为延迟创建，被非延迟单例直接依赖时也可能马上实例化。参见 [Spring 的延迟初始化规则](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-lazy-init.html)。

---

### 05-06 为什么推荐构造器注入？@Autowired 和 @Resource 有什么区别？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解不同注入方式的工程影响。

**30 秒版回答**

- 推荐**构造器注入**：
  - 必要依赖可声明为 final，构造时就要传入。引用不能重新赋值，所指对象仍可能可变；
  - 依赖关系一目了然，构造函数参数过多时，本身就提示这个类职责太多；
  - 不依赖容器也能直接 `new` 出来做单元测试；
  - 两边都直接在构造器里要求对方的实例时，首次创建就会暴露循环依赖。惰性单例可能推迟到首次使用才失败。
- 只有一个构造函数时，Spring 4.3 起可以省略 `@Autowired`。配合 Lombok 的 `@RequiredArgsConstructor`，代码很简洁。
- `@Autowired`（Spring）和 `@Resource`（Jakarta 标准）的区别：

| 维度 | @Autowired | @Resource |
| --- | --- | --- |
| 来源 | Spring | Jakarta Annotations（`jakarta.annotation.Resource`） |
| 默认匹配方式 | **先按类型**筛选。6.2.11 和 7.0.6 的普通单值注入优先选主候选，再匹配依赖名、比较 `@Priority`。6.1.17 的顺序见下文 | 默认按字段或属性名匹配，缺少默认名称时可回退到类型。显式指定 name 后按该名称查找 |
| 指定名称 | 配合 `@Qualifier` | `name` 属性 |
| 常见注入点 | 构造函数、字段、setter 或其他配置方法 | 字段、setter |
| 处理者 | `AutowiredAnnotationBeanPostProcessor` | `CommonAnnotationBeanPostProcessor` |

**深入剖析**

```java
@Service
@RequiredArgsConstructor
public class OrderService {
    private final OrderRepository orderRepository;
    private final PaymentClient paymentClient;
    private final ApplicationEventPublisher eventPublisher;
}
```

**追问链**

1. **同一个接口有多个实现，怎么注入？**
   用 `@Qualifier("xxx")` 指定；或者在默认实现上加 `@Primary`；或者直接注入 `List<接口>` / `Map<String, 接口>` 拿到全部实现，按 key 选择，这是实现策略模式的常用写法。
2. **同时有 `@Priority` 和同名的参数，注入的是哪一个？**
   取决于版本。实测同一段代码：Spring 6.1.17 选 `@Priority` 更高的那个，6.2.11 和 7.0.6 选名字和参数名相同的那个。也就是说，**从 6.1 升到 6.2，注入的实现可能悄悄换掉**，不报错也没有日志。用到 `@Priority` 的地方，升级前要补上 `@Qualifier` 或 `@Primary` 写死。
   对普通 Java 方法，Spring 6.1 起不再从调试信息里推断参数名，按参数名匹配通常需要编译时加 `-parameters`。缺少这个信息时，其他规则仍可能选出唯一候选，只有无法消歧才会报错。

**追问　没有标 `@Primary`，为什么同名候选仍没被选中？**

Spring 6.2 起可用 `@Fallback` 标记后备实现。若其他候选中只有一个普通实现，它在单值注入时优先。本机 Spring 7.0.6 以 `-parameters` 编译，注册普通的 `card` 和标有 `@Fallback` 的 `cash`。即使参数名为 `cash`，注入的仍是 `card`。

**追问　可选依赖改用 setter 就够了吗？**

setter 只改变注入时机。普通 `@Autowired` setter 缺少候选时仍会失败。若缺少组件时有明确默认行为，可用 `@Autowired(required = false)`，条件不满足时跳过整个方法。要区分调用时是否存在可用实现，可注入 `ObjectProvider<T>`。字段和 setter 注入都在构造之后，构造器里不能依赖它们已经赋值。

---

### 05-25 怎样让某个 Bean 先初始化？@Order、@DependsOn 和构造器注入怎么选？

> ★★ ｜ 资深

**考察意图**　能否区分 Bean 定义注册、实例创建、集合排序和应用就绪这几个时刻。

**30 秒版回答**

对象在构造时就需要另一个对象，直接写构造参数。只依赖另一个 Bean 的初始化副作用，可用 @DependsOn 声明依赖。@Order 可以控制一组处理器的使用顺序，不能拿来保证普通单例的启动次序。需要等待后台数据加载完成时，还要单独设计就绪条件。

**深入剖析**

| 目标 | 做法 | 容易判断错的地方 |
| --- | --- | --- |
| 规则引擎需要规则仓库 | 构造器明确依赖 | 依赖若是惰性代理，拿到代理不代表目标已加载 |
| 初始化客户端前要先完成驱动注册 | `@DependsOn("driverRegistration")` | 若注册方法只是提交异步任务，初始化返回时驱动可能尚不可用 |
| 校验器列表按优先级依次执行 | 将 `@Order` 用在多个实现上并注入 List | 排序不会让某个 Bean 提前完成初始化 |
| 条件装配要先看到其他定义 | 设置自动配置处理顺序，见 05-15 | 定义顺序与创建顺序不同 |

[Spring 的 depends-on 说明](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-dependson.html)也规定了单例销毁顺序。客户端依赖驱动注册器，则容器正常关闭时先销毁客户端。

**追问链**

1. **依赖的是缓存已经热好呢？** 如果缺缓存就无法接流量，启动阶段同步加载并设超时，或将就绪探针绑定到首份有效快照。异步预热时先准备可用的降级路径。
2. **一个 Bean 没有初始化就一定失败了吗？** 先确认扫描、Profile、条件是否让定义生效，再排除惰性和非单例作用域。定义存在且确实请求了实例，再从第一个创建异常查缺失依赖、构造器和初始化回调。

---

### 05-26 注入一组 Channel 时，Map 的键从哪里来？如何按环境切换实现？

> ★★ ｜ 资深

**考察意图**　能否解释候选筛选、Bean 名与对外业务码的关系。

**30 秒版回答**

按类型收集多个 Channel 候选时，Map 的键是 Bean 名，值是对应 Bean。Profile 决定哪些定义生效，Qualifier 可以缩小候选范围，Primary 主要影响单值选择。外部请求里的渠道码应由业务协议定义，避免重命名 Bean 就把支付路由改掉。

**深入剖析**

同一套配置启动两个独立上下文，同时观察 05-25 的显式前置依赖。下面用 Spring Framework 7.0.6，依赖 spring-context 及其运行时依赖。

```java
import java.util.*;
import org.springframework.context.annotation.*;

class Wiring {
    interface Channel {}
    record Checkout(Map<String, Channel> channels) {}

    @Configuration(proxyBeanMethods = false)
    static class Config {
        @Bean @DependsOn("keys")
        Channel card() {
            System.out.println("card");
            return new Channel() {};
        }

        @Bean @Profile("test")
        Channel sandbox() { return new Channel() {}; }

        @Bean
        Object keys() {
            System.out.println("keys");
            return new Object();
        }

        @Bean
        Checkout checkout(Map<String, Channel> channels) {
            return new Checkout(channels);
        }
    }

    public static void main(String[] args) {
        for (String env : List.of("test", "prod")) {
            try (var ctx = new AnnotationConfigApplicationContext()) {
                ctx.getEnvironment().setActiveProfiles(env);
                ctx.register(Config.class);
                ctx.refresh();
                System.out.println(env + " " + new TreeSet<>(
                        ctx.getBean(Checkout.class).channels().keySet()));
            }
        }
    }
}
```

本机 OpenJDK 25 运行输出，键名已排序，避免把遍历顺序误认为业务优先级。

```text
keys
card
test [card, sandbox]
keys
card
prod [card]
```

`keys` 虽然先创建，但类型不匹配，没进入 Map。`sandbox` 仅在 test 生效。`card` 由方法名命名，可用 `@Bean("bankCard")` 显式改变名称。参见 [Spring 多元素注入](https://docs.spring.io/spring-framework/reference/core/beans/annotation-config/autowired.html)。

**追问链**

1. **配置里有十组渠道，不想写十个 @Bean 呢？** 若需要独立生命周期，在容器刷新期间用 ImportBeanDefinitionRegistrar 等机制按校验过的配置注册定义。只需要不同参数时，用一个工厂创建受管理的客户端集合往往更简单。启动时检查业务码重复和必填项。
2. **改配置后先前注入的 Map 会自己更新吗？** 通常不会。需要热切换时构建并校验新快照，再原子发布，存量调用结束后回收旧连接。Profile 适合启动时筛选，不适合按请求路由。

**追问　根据配置动态创建 Bean，怎么确认它们注册了却还没初始化？**

Spring 7 可以通过 `@Import` 引入 [BeanRegistrar](https://docs.spring.io/spring-framework/reference/core/beans/java/programmatic-bean-registration.html)。在 `register` 中读取环境配置，先校验所有名称与参数，再按名称注册定义，用供应函数指定构造过程。需要惰性初始化时在定义上设置 `lazyInit()`。必须由容器注入和管理的依赖，交给容器解析。

本机 Spring 7.0.6 注册 `channel-east` 和 `channel-west`。刷新后两个定义都存在，构造计数是 0。按名称获取前者后计数为 1，按类型调用 `getBeansOfType` 后为 2。排查时先对比 `containsBeanDefinition` 与 `containsSingleton`，再检查创建异常。直接取出所有实例来验证是否已加载，会改变观察结果。

**追问　支付渠道在 afterPropertiesSet 里把 this 登记到路由表，为什么交易没开事务？**

初始化回调拿到的是目标对象。若路由表保存了这个引用，后面即使容器生成了代理，路由表里的对象也不会自动替换。本机用 Spring 7.0.6 和 H2，给渠道的 `pay()` 标注 `@Transactional`，让它返回当前线程是否有活动事务。调用方没有外层事务时，经回调保存的引用调用为 false，经容器注入的 `Map<String, Channel>` 调用为 true。把登记工作交给独立的路由器，从注入的渠道对象建立业务码索引，就能保留代理。

**追问　加了 @Primary，为什么另一个实现还在 Map 里？**

单值选择和收集候选是两件事。本机 Spring 7.0.6 注册 `card`、`cash` 两个实现，把 `card` 标成主候选。单值注入选中了它，`Map<String, Channel>` 仍包含两项。自动汇集时键类型必须是 String。若要按枚举路由，可从候选实现读取业务代码自行建立映射，启动时检查重复。注入一个已经定义好的 Map Bean 又是另一种场景。

**追问　所有渠道都被 Profile 排除，路由器还能启动吗？**

本机 Spring 7.0.6 中，没有 Channel 实现，也没单独定义匹配的 Map Bean。唯一构造器的 `Map<String, Channel>` 参数收到了空 Map。换成必需的 `@Autowired` 字段，启动时报 `UnsatisfiedDependencyException`。字段改用 `@Autowired(required = false)` 后保留了原来的初始值。若服务至少需要一个渠道，构造时就校验非空，避免接到支付请求才发现没有可用实现。

---

### 05-07 Bean 的作用域与线程安全；单例 Bean 中如何使用原型 Bean？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否理解单例 Bean 的线程安全由谁负责，以及作用域不匹配的问题。

**30 秒版回答**

- 作用域：singleton（默认）、prototype、request、session、application，以及 WebSocket 的 websocket 作用域。
- **单例作用域不保证业务方法的线程安全**。无状态的服务若只使用局部变量和可安全共享的依赖，就可以并发调用。若把当前用户保存在共享字段里，请求可能互相覆盖。优先通过参数传递，或把请求数据放进请求作用域。
- **单例中直接注入原型 Bean，原型只会被创建一次**（注入只发生在单例创建时）。要每次获取新实例，可以：
  - 注入 `ObjectProvider<T>`，每次调用 `getObject()`；
  - 使用 `@Lookup` 方法注入；
  - 给原型 Bean 加 `@Scope(proxyMode = ScopedProxyMode.TARGET_CLASS)`，注入的是一个代理，每次调用方法时转发给新的实例。

**深入剖析**

```java
@Service
@RequiredArgsConstructor
public class ReportService {
    /** ReportBuilder 是 prototype，每次生成报表都需要一个新实例 */
    private final ObjectProvider<ReportBuilder> builderProvider;

    public Report generate(ReportRequest request) {
        ReportBuilder builder = builderProvider.getObject();
        return builder.build(request);
    }
}
```

**追问链**

1. **请求作用域的 Bean 能注入到单例 Bean 中吗？**
   可以。`@RequestScope` 默认使用作用域代理，也可以在单例中注入 [ObjectProvider](https://docs.spring.io/spring-framework/reference/core/beans/factory-scopes.html)，等处理请求时再调用 `getObject()`。本机 Spring 7.0.6 注册无代理的 request 作用域对象，用两个模拟请求验证，同一请求取到相同实例，切换请求得到新实例。没有绑定请求时调用抛出 `ScopeNotActiveException`。
2. **把计数器改成原型，为什么并发时仍会丢计数？** 直接注入单例时，多个请求仍在同一实例上执行 `count++`。每次取新实例又只能得到各自的计数。要统计进程内总量，应共享线程安全的计数器，统计位置见 05-09。
3. **要让一批报表共享一个工作对象，批次结束后谁清理？** 用 `registerScope` 注册自定义 `Scope`，按批次隔离实例，同一批次内按 Bean 名复用。批次结束时由作用域执行已登记的销毁回调并清理引用。若中途调用 `destroyScopedBean`，作用域的 `remove` 移除实例和回调，销毁交给容器，避免批次结束时重复执行。本机 Spring 7.0.6 中，同批两次获取是同一实例。中途销毁后再次获取得到新对象，结束批次后两个对象的 `destroy()` 各执行了一次。

---

### 05-08 FactoryBean 是什么？@Configuration 的 proxyBeanMethods 有什么作用？

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否分得清 BeanFactory 和 FactoryBean，是否理解配置类的 Full 模式和 Lite 模式。

**30 秒版回答**

- **BeanFactory** 是容器；**FactoryBean** 是一种特殊的 Bean，它本身是"生产 Bean 的工厂"。容器发现某个 Bean 实现了 FactoryBean 时，`getBean("xxx")` 返回的是它 `getObject()` 的结果；要拿 FactoryBean 本身，名字前面加 `&`。适用于创建过程复杂、需要编程控制的对象，例如 MyBatis 的 `SqlSessionFactoryBean`、`MapperFactoryBean`。
- **`@Configuration(proxyBeanMethods = true)`（默认，Full 模式）**：配置类由 CGLIB 增强。一个 `@Bean` 方法直接调用另一个可拦截的 `@Bean` 方法时，容器按作用域取对象，单例会复用，原型每次重新创建。
- **`proxyBeanMethods = false`（Lite 模式）**：不为拦截配置方法生成 CGLIB 子类，方法间的直接调用会执行方法体。若其中有 `new`，就可能多创建一个容器外的对象。Boot 的 `@AutoConfiguration` 采用这种模式，依赖关系可通过 `@Bean` 方法参数表达。

**深入剖析**

```java
@Configuration(proxyBeanMethods = false)
public class DataConfig {
    @Bean
    public DataSource dataSource() {
        return new HikariDataSource();
    }

    // 正确：通过参数注入容器中的 DataSource，Lite 模式下也保证是同一个实例
    @Bean
    public JdbcTemplate jdbcTemplate(DataSource dataSource) {
        return new JdbcTemplate(dataSource);
    }

    // 错误（Lite 模式下）：直接调用 dataSource()，会创建第二个连接池
    // @Bean
    // public JdbcTemplate jdbcTemplate() { return new JdbcTemplate(dataSource()); }
}
```

**追问链**

1. **`@Component` 类里写 `@Bean` 方法有什么区别？**
   效果等同于 Lite 模式，方法之间的调用不会被拦截。

**追问　组件扫描、@Bean、XML 和 FactoryBean 是四套生命周期吗？**

先区分定义来源和对象生产方式。扫描组件、解析 `@Bean`、读取 XML 或编程注册，都可以得到 Bean 定义。容器按定义调用构造器、工厂方法或供应函数，再执行适用的注入和初始化步骤。`FactoryBean` 自身是容器管理的工厂，产物经 `getObject()` 交给调用方。产物内部依赖的构建和资源释放要检查工厂实现，不能默认与普通托管 Bean 完全相同。

**追问　拿到工厂和拿到产品时，容器分别做了什么？**

本机 Spring 7.0.6 用同一个产品类做对照。普通 `@Bean` 实例执行了 `@PostConstruct` 和 `afterPropertiesSet()`。单例工厂的 `getObject()` 直接 new 产品，容器两次 `getBean("creator")` 取到同一实例，工厂方法只执行一次，产品的两个初始化回调均未触发。`getBean("&creator")` 取得工厂本身。若业务只需按次取得原型对象，注入 `ObjectProvider` 即可，见 05-07。

---

## 二、AOP 与事务

### 05-09 Spring AOP 的实现原理

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否讲清代理在何时、由谁创建，以及多个通知如何串成一条链执行。

**30 秒版回答**

- **代理创建的时机和执行者**：`@EnableAspectJAutoProxy` 注册 `AnnotationAwareAspectJAutoProxyCreator`。Boot 4.0.4 在 AOP 自动配置生效且类路径包含 AspectJ 的 `Advice` 时可自动启用它。常规路径在 `postProcessAfterInitialization` 中调用 `wrapIfNecessary`：
  1. 找出匹配这个 Bean 的 Advisor（切点 + 通知），例如 `@Aspect` 中的通知方法和事务 Advisor。`@Async` 则由独立的后置处理器添加通知，见 05-20；
  2. 有匹配的 Advisor，就通过 `ProxyFactory` 创建代理。有合适的业务接口且未强制使用类代理时通常用 JDK 动态代理，否则通常用 CGLIB。Boot 的 AOP 自动配置默认倾向类代理（`spring.aop.proxy-target-class=true`）；
  3. 把代理对象放进容器，原始对象作为代理的 target。
- **调用时**：代理把匹配当前方法的所有通知转换成 `MethodInterceptor` 列表，用 `ReflectiveMethodInvocation.proceed()` 递归执行，形成一条**责任链**，最后一环调用目标方法。
- Spring AOP 与 AspectJ 的区别：Spring AOP 是运行时代理，只能拦截 Spring Bean 的**方法执行**，无法拦截自调用、构造函数、字段访问；AspectJ 在编译期或类加载期修改字节码，没有这些限制，但需要额外的编译器或 Java Agent。

**深入剖析**

```mermaid
sequenceDiagram
    participant C as 调用方
    participant P as 代理对象
    participant MI as ReflectiveMethodInvocation
    participant A1 as 拦截器 1：日志切面 @Order(1)
    participant A2 as 拦截器 2：事务拦截器
    participant T as 目标对象
    C->>P: service.pay()
    P->>MI: 构造拦截器链，调用 proceed()
    MI->>A1: invoke(mi)
    A1->>A1: 前置逻辑
    A1->>MI: mi.proceed()
    MI->>A2: invoke(mi)
    A2->>A2: 开启事务
    A2->>MI: mi.proceed()
    MI->>T: 拦截器用完，反射调用目标方法
    T-->>A2: 返回
    A2->>A2: 提交事务
    A2-->>A1: 返回
    A1->>A1: 后置逻辑
    A1-->>C: 返回结果
```

同一个切面内各类通知的执行顺序（Spring 5.2.7 起）：`@Around` 的前半部分 → `@Before` → 目标方法 → `@AfterReturning` 或 `@AfterThrowing` → `@After` → `@Around` 的后半部分。多个切面之间用 `@Order` 控制，**数值越小越先进入、越后退出**，像洋葱一样一层包一层。

**追问链**

1. **自定义切面和事务切面谁在外层？会有什么影响？**
   很多资料说"事务优先级最低，所以总在最内层"，这只在切面写了 `@Order` 时成立。没写 `@Order` 的切面同样是最低优先级（`Ordered.LOWEST_PRECEDENCE`），两者并列。实测 Spring 7.0.6，用一个"捕获异常、返回默认值"的切面包住一个"先插入一行、再抛异常"的事务方法：

   | 切面 | 实际嵌套顺序 | 结果 |
   | --- | --- | --- |
   | 不写 `@Order` | **事务 → 切面 → 目标方法** | 事务看不到异常，**照常提交，多了一行数据** |
   | `@Order(0)` | 切面 → 事务 → 目标方法 | 事务先看到异常并回滚，0 行 |

   希望回滚后再降级，就把降级切面排在事务外层。若在事务内层转换异常，要让转换后的异常仍能匹配回滚规则。死锁重试应覆盖整个事务，并保证每次尝试都能开启独立事务。若调用方已有事务且目标方法用 `REQUIRED` 加入，仅调整切面顺序还不够，见 05-29。
2. **为什么 Spring Boot 默认用 CGLIB？**
   避免一个常见的错误：Bean 实现了接口，生成的是 JDK 代理，而注入点按实现类注入，就会报"类型不匹配"。统一用 CGLIB 后，按接口还是按实现类注入都可以。

**追问　统计某个方法的调用次数，应该在哪里加一？**

如果关心经过代理的尝试次数，在环绕通知入口计数，正常返回与异常分别记录结果。切面包在重试外层记录一次业务调用，在内层则记录每次尝试。自调用、未代理实例以及异步方法提交成功后的最终失败，都不会自动按预期统计。异步结果要在完成时观察，标签用稳定的方法和结果分类，避免按订单号分组。

例如 `reserve(String)` 和 `reserve(String, int)` 只按方法名统计会混在一起。可用目标类、方法名和参数类型区分重载。只在 `proceed()` 正常返回后累加会漏掉抛异常的尝试。进程内的 `LongAdder` 只统计本实例，集群总量要按实例计算同一时段的增量再汇总，处理重启导致的计数归零。

**追问　用注解和环绕通知做操作日志，方法正常返回能记成业务成功吗？**

先区分操作尝试和已提交变更。事务拦截器如果包在日志切面外层，目标方法返回后，提交仍可能失败。必须与业务同成败的变更记录放在业务事务里，跨系统发布用同事务的待发记录。若要追踪被拒绝或回滚的尝试，另存受控的审计记录，写清阶段、主体、对象和结果，不能当作成交凭证。只取允许记录的字段，避免序列化密码、令牌和大文件。切面异常处理要保留原业务异常，审计不可用时按操作风险决定是否允许继续。

---

### 05-10 @Transactional 的实现原理

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否串起"AOP 拦截 → 事务管理器 → 连接绑定到线程 → 持久层取到同一个连接"这条完整链路。

**30 秒版回答**

- 默认代理模式下，`@EnableTransactionManagement` 注册事务 Advisor，切点匹配有事务属性的方法，通知是 `TransactionInterceptor`。Boot 4.0.4 在已有事务管理器、用户未自行配置事务管理等条件下自动启用。
- `TransactionInterceptor` 调用 `TransactionAspectSupport.invokeWithinTransaction`：
  1. 解析 `@Transactional` 的属性（传播行为、隔离级别、超时、只读、回滚规则）；
  2. 选择事务管理器。命令式事务中可用 `@Transactional("orderTx")` 指定管理器的名称或限定符。没有显式指定时，Spring 7 还会考虑目标类上的限定符、配置的默认管理器及按类型查找的结果；
  3. `createTransactionIfNecessary`：按传播行为决定新建事务、加入已有事务还是挂起已有事务；
  4. 执行目标方法；
  5. 抛出异常时按回滚规则处理，正常返回时请求提交。加入外层事务的内层方法返回时不会独立提交，已被标记为只回滚的事务仍会回滚，见 05-11。
- **关键机制是按线程和数据源绑定资源**。以 JDBC 本地事务为例，`DataSourceTransactionManager` 取得连接，必要时关闭自动提交，将连接持有者按数据源绑定到当前线程。`JdbcTemplate` 和正确接入 Spring 事务的 MyBatis 在同一事务中通过同一数据源复用该连接。
- 默认回滚规则：**RuntimeException 和 Error 触发回滚**。受检异常默认不触发回滚，事务管理器仍会检查回滚标记（已核对 Spring 7.0.6 `DefaultTransactionAttribute.rollbackOn`）。Spring 6.2 起可以用 `@EnableTransactionManagement(rollbackOn = RollbackOn.ALL_EXCEPTIONS)` 全局改为所有异常都回滚（已核对源码中的 `@since 6.2`）。

**深入剖析**

```mermaid
flowchart TD
    A["通过代理调用事务方法"] --> B["事务拦截器向事务管理器申请事务"]
    B --> C["示例：新建 JDBC 本地事务<br/>从连接池取连接，关闭自动提交"]
    C --> D["按数据源绑定到当前线程"]
    D --> E["目标方法通过 JdbcTemplate 取到同一连接"]
    E --> F{"目标方法如何结束？"}
    F -->|普通返回或尚未完成的 Future| G["请求提交，检查回滚标记"]
    F -->|"返回已失败的 Future<br/>Spring 6.1 起"| CAUSE{"失败原因匹配回滚规则？"}
    CAUSE -->|是| MARK["设置 rollback-only"] --> G
    CAUSE -->|否| G
    F -->|抛出异常| RULE{"匹配回滚规则？"}
    RULE -->|否| G
    RULE -->|是| H["请求回滚"]
    G --> I["解绑资源，恢复并归还连接"]
    H --> I
```

**追问链**

1. **既然连接绑定在 ThreadLocal 上，在事务方法里开一个新线程操作数据库，在不在同一个事务里？**
   不在。新线程不会自动继承该事务绑定的连接。它可以另开独立事务，未开事务时的提交方式取决于数据访问框架和连接配置。所以"多线程 + 同一个事务"在 Spring 本地事务中是做不到的。
2. **`readOnly = true` 有什么用？**
   它向事务管理器声明只读意图。Spring JDBC 通常尝试设置连接的只读标志，能否限制写入取决于事务管理器、驱动和数据库。[Spring Data JPA](https://docs.spring.io/spring-data/jpa/reference/jpa/transactions.html) 以 Hibernate 为例说明只读事务可将刷新模式设为 `MANUAL`，不能推断所有 JPA 实现都会关闭脏检查。要禁止写入，还要配置数据库权限或数据库强制只读。
3. **事务的超时 `timeout` 是怎么生效的？**
   使用 Spring JDBC 时，设置 Statement 的查询超时会考虑事务剩余时间。若预算已耗尽，设置时就可能失败。已交给驱动的查询也可能因超时被取消，取决于驱动实现。事务超时不会自动中断业务方法中的远程调用。

**追问　方法正常返回一个失败的 Future，数据库会回滚吗？**

Spring 6.1 起，命令式事务拦截器在目标方法返回时检查 Future。若已经完成且 `get()` 抛出 `ExecutionException`，就按其 cause 匹配回滚规则，命中时标记 rollback-only。若此时尚未完成，拦截器不会等它，后续失败无法撤销已提交的事务。

本机用 Spring 7.0.6 和 H2 2.4.240 逐次通过代理调用，每次开启独立事务并插入一行。按默认规则，直接返回 `CompletableFuture.failedFuture(new IllegalArgumentException())` 时该行回滚。换成 `IOException` 时该行提交。先返回未完成的 Future，等代理调用返回后再以 `IllegalArgumentException` 结束它，该行仍在表中。

**追问　在事务方法里直接用同一个数据源取连接，能一起回滚吗？**

本机用 Spring 7.0.6 和 H2 的普通 `JdbcDataSource` 做对照。在同一个 `TransactionTemplate` 回调里，先用 `JdbcTemplate` 插入第 1 行，再直接调用数据源的 `getConnection()` 插入第 2 行。后一个连接开启了自动提交。回调设为只回滚后，表中只剩第 2 行。手写 JDBC 可用 `DataSourceUtils.getConnection` 和 `releaseConnection` 配对获取和释放连接。若使用事务感知的数据源代理，还要看它是否已代为完成这一步。

**追问　标在整个入口方法上最省事，为什么还要缩小事务范围？**

假设提交订单先查外部报价，再校验并扣库存，最后刷新搜索索引。若先查库再在事务内等远端响应，连接和已取得的锁都可能被长时间占用。可以先取报价，将报价版本和有效期带进短事务，重新校验后原子写订单、库存和待投递事件。索引和缓存由提交后的事件更新。即使用 `TransactionTemplate` 明确圈定了代码段，数据库回滚也不能撤销已发出的远端调用。失败重放和对账见 05-13。

---

### 05-11 事务传播行为有哪些？怎么用？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：能否结合业务场景选择传播行为，并清楚 REQUIRES_NEW 和 NESTED 的区别。

**30 秒版回答**

| 传播行为 | 当前有事务 | 当前没有事务 | 典型场景 |
| --- | --- | --- | --- |
| **REQUIRED**（默认） | 加入 | 新建 | 绝大多数业务方法 |
| **REQUIRES_NEW** | 挂起当前事务，新建一个独立事务 | 新建 | 记录操作日志、审计：主业务回滚时日志仍要保留 |
| **NESTED** | 在当前事务中创建保存点，失败时只回滚到保存点 | 新建 | 批量处理中单条失败不影响其他条 |
| SUPPORTS | 加入 | 以非事务方式执行 | 查询方法 |
| NOT_SUPPORTED | 挂起当前事务，以非事务方式执行 | 以非事务方式执行 | 不希望被外部事务影响的操作 |
| MANDATORY | 加入 | 抛出异常 | 强制要求调用方开启事务 |
| NEVER | 抛出异常 | 以非事务方式执行 | 强制要求不在事务中 |

**REQUIRES_NEW 和 NESTED 的区别**：

- REQUIRES_NEW 是**完全独立**的新事务，使用**另一个数据库连接**。内层提交后，外层回滚不影响内层；内层回滚，只要外层捕获了异常，外层也不受影响。
- NESTED 仍在**同一个连接、同一个事务**中，只是设置了一个保存点。内层回滚到保存点，不影响外层；但**外层回滚时内层也一起回滚**。它依赖 JDBC 保存点，只有 `DataSourceTransactionManager` 等支持保存点的事务管理器才能使用。

**深入剖析**

一个高频的线上异常："Transaction rolled back because it has been marked as rollback-only"（`UnexpectedRollbackException`）。

```java
@Transactional
public void placeOrder(Order order) {
    orderRepository.save(order);
    try {
        couponService.use(order.getCouponId());   // REQUIRED：加入同一个事务，内部抛出 RuntimeException
    } catch (BizException e) {
        log.info("coupon use failed, orderNo={}", order.getOrderNo());   // 外层吞掉异常，想继续下单
    }
}   // 方法正常返回，尝试提交，抛出 UnexpectedRollbackException
```

原因：内层方法抛出异常时，事务拦截器已经把**整个**事务标记为 rollback-only。外层捕获了异常、正常返回，提交时发现事务已被标记，只能回滚并抛出异常。
先明确用券与下单能否分别提交。允许无券下单、但订单回滚必须撤销用券时，可在支持保存点的 JDBC 事务里用 `NESTED`，由外层处理用券失败并重新计价。只有允许用券独立提交并能处理下单失败后的补偿时才用 `REQUIRES_NEW`。改成返回失败码前要保证没有残留写入，也没有被标为 rollback-only。

**追问链**

1. **REQUIRES_NEW 有什么生产风险？**
   外层事务挂起时**仍然占着自己的连接**，内层又要从连接池再拿一个。并发量大、连接池小时，可能所有线程都拿着一个连接、等着第二个连接，形成连接池死锁（见[《03 Java 并发》](../01-Java核心/03-Java并发.md)03-11）。使用 REQUIRES_NEW 的链路要评估连接池大小。
2. **写事务 A 调用只读方法 B，怎样选传播行为和数据源？**
   先问 B 是否必须读到 A 刚写的值。需要时，在同一事务管理器、同一数据源下用 [`REQUIRED`](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/tx-propagation.html) 加入 A，沿用已绑定的主库连接。给 B 单加 `readOnly = true` 不会切走这条连接。若查询独立且允许旧数据，优先移到写事务外。必须在调用中另开只读事务时，可经代理用 `REQUIRES_NEW`，再配好[只读数据源路由](https://docs.spring.io/spring-framework/docs/current/javadoc-api/org/springframework/jdbc/datasource/LazyConnectionDataSourceProxy.html)。传播行为本身不指定从库。

   用 Spring JDBC 6.2.11 和两个独立的 H2 库验证路由。主库初值为 1，只读库为 0，A 将主库改为 2 但尚未提交。B 加入 A 时读到 2，另开只读事务时读到 0，A 回滚后主库恢复为 1。这个实验验证了连接选择，实际复制延迟要在目标环境测量。

---

### 05-12 @Transactional 失效的常见场景

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：是否踩过坑，能否从"代理"和"线程绑定"两个原理出发解释每一种失效。

**30 秒版回答**

大多数失效都能归结为两个原因：**调用没有经过代理**，或者**数据库操作不在绑定了事务的线程或连接上**。

| 场景 | 原因 | 解决办法 |
| --- | --- | --- |
| 同一个类中方法 A 调用带事务的方法 B | `this.b()` 不经过代理 | 拆到另一个 Bean；或注入自身代理 |
| 方法是 private | 代理拦截不到 | 改为可重写的方法（Spring 6 起 protected、包级可见的方法在 CGLIB 代理下也能生效，已核对 Spring 7.0.6 源码中 `new AnnotationTransactionAttributeSource(false)`） |
| 用类代理拦截 final 方法 | CGLIB 无法重写该方法，直接在代理对象上执行时，访问未注入的字段还可能抛空指针异常。final 类本身无法生成子类代理 | 使用可重写方法，或改用接口代理。本机 Spring 7.0.6 通过 JDK 代理调用接口方法，即使实现类和实现方法都是 final，仍有活动事务 |
| 异常被 try-catch 吞掉 | 事务拦截器看不到异常 | 重新抛出，或手动调用 `TransactionAspectSupport.currentTransactionStatus().setRollbackOnly()` |
| 抛出的是受检异常 | 默认只回滚 RuntimeException 和 Error | `rollbackFor = Exception.class`，或 Spring 6.2+ 全局配置 `rollbackOn` |
| 在新线程里操作数据库 | 连接绑定在原线程的 ThreadLocal 上 | 让数据库操作留在事务线程中 |
| 对象是自己 new 出来的 | 不是 Spring 管理的 Bean，没有代理 | 从容器中获取 |
| 在 `@PostConstruct` 中通过 this 调本类事务方法 | 初始化回调直接持有目标对象，调用不经过事务代理 | 将事务方法移到独立 Bean，通过注入的代理调用。即使改在就绪事件中执行，也要避免自调用 |
| 传播行为设成了 NOT_SUPPORTED / NEVER | 无现有事务时两者都非事务执行。有事务时前者挂起它，后者直接拒绝调用 | 先确认调用方事务，再核对[传播行为](https://docs.spring.io/spring-framework/docs/current/javadoc-api/org/springframework/transaction/annotation/Propagation.html) |
| 多数据源用错了事务管理器 | 事务开在 A 库的连接上，操作的是 B 库 | `@Transactional("bTransactionManager")` |
| 表使用 MyISAM 引擎 | 存储引擎不支持事务 | 改用 InnoDB |

**深入剖析**

自调用问题的几种解法，从推荐到不推荐：

```java
// 推荐：按职责拆分到另一个 Bean，结构最清晰
@Service
@RequiredArgsConstructor
public class OrderFacade {
    private final OrderTxService orderTxService;

    public void submit(OrderCommand cmd) {
        validate(cmd);                      // 非事务的校验、远程查询放在外面
        orderTxService.createOrder(cmd);    // 经过代理，事务生效，且事务范围更小
    }
}

// 可用：注入自身代理（需要 @Lazy 避免循环依赖报错）
@Service
public class OrderService {
    @Lazy
    @Autowired
    private OrderService self;

    public void submit(OrderCommand cmd) {
        self.createOrder(cmd);
    }

    @Transactional
    public void createOrder(OrderCommand cmd) { /* ... */ }
}
```

**追问链**

1. **类上加了 `@Transactional`，方法上也加了，以谁为准？** 方法上的优先，覆盖类上的配置。
2. **接口上的 `@Transactional` 会生效吗？**
   现代版本中，基于接口的 JDK 代理和基于类的 CGLIB 代理都能识别接口方法上的注解，但官方仍建议把注解写在实现类上，语义更明确，也不依赖代理方式。

---

### 05-13 事务中发 MQ、调远程接口，如何保证一致性？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：是否意识到本地事务的边界，能否给出可落地的一致性方案。

**30 秒版回答**

- 两类常见错误：
  - **在事务中发 MQ**：消息发出去了，事务却回滚了，下游处理了一条"不存在"的订单；
  - **在事务中调远程接口**：远程调用慢或者超时，事务和数据库连接被长时间占用；远程已经成功，本地却回滚了，数据不一致。
- 基本原则：**远程调用移出事务**；事务内只做本地数据库操作，并且尽量短。
- 本地事务与消息的一致性要看崩溃后由谁恢复，常见有三种做法。
  1. **事务提交后再发送**：用 `@TransactionalEventListener(phase = AFTER_COMMIT)` 或 `TransactionSynchronization.afterCommit`。简单，但提交后、发送前进程崩溃会丢消息；
  2. **本地消息表（事务发件箱，Transactional Outbox）**：在**同一个本地事务**中写业务表和消息表，再由后台任务或 CDC（如 Canal、Debezium）读取消息表并投递到 MQ，投递成功后标记状态。至少投递一次，下游必须幂等；
  3. **RocketMQ 事务消息**：先发半消息，执行本地事务，再提交或回滚消息；Broker 长时间收不到确认时会回查本地事务状态。见[《22 RocketMQ》](../05-消息队列/22-RocketMQ.md)。

**深入剖析**

事务发件箱模式：

```mermaid
sequenceDiagram
    participant S as 订单服务
    participant DB as 数据库（同一个本地事务）
    participant R as 投递任务 / CDC
    participant MQ as 消息队列
    participant D as 下游服务
    S->>DB: BEGIN
    S->>DB: INSERT 订单
    S->>DB: INSERT 消息表（状态：待发送）
    S->>DB: COMMIT（订单和消息要么都在，要么都不在）
    R->>DB: 拉取待发送的消息
    R->>MQ: 投递
    MQ-->>R: 确认
    R->>DB: 标记已发送
    MQ->>D: 消费（按业务唯一键幂等处理）
```

使用 `AFTER_COMMIT` 时有一个隐蔽的坑：

```java
@TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)
public void onOrderCreated(OrderCreatedEvent event) {
    // 原事务已提交，资源可能仍绑定。不要指望原事务为新写入再提交一次
    // 此处假定通过独立代理调用开启新事务的积分服务，积分流水还需按事件去重
    pointService.addPoints(event.getUserId(), event.getAmount());
}
```

**追问　事务回滚时哪些监听器还会运行？**

按[事务事件阶段](https://docs.spring.io/spring-framework/reference/data-access/transaction/event.html)区分。本机 Spring 7.0.6 配 H2，在提交、主动标记回滚、没有事务三种路径上各发布一次事件。

| 发布场景 | 实测触发的监听器类型，列举不代表调用顺序 |
| --- | --- |
| 正常提交 | BEFORE_COMMIT、AFTER_COMMIT、AFTER_COMPLETION |
| 提交前已标记回滚 | AFTER_ROLLBACK、AFTER_COMPLETION |
| 没有事务 | 默认均未触发，额外设置 `fallbackExecution = true` 的监听器执行了 |

BEFORE_COMMIT 执行后仍可能回滚。默认 AFTER_COMMIT 在提交成功后才处理，失败时无法撤销原提交。无事务时的回退执行也不代表订单已经提交。需要可靠投递时仍按上图把待发记录写进原事务。

**追问链**

1. **消息表的数据越来越多怎么办？** 已发送的消息定期归档或删除；按时间分表；投递任务按状态和创建时间建立索引，分批拉取。
2. **下游如何幂等？**
   用业务唯一键（订单号 + 事件类型）做去重：数据库唯一索引、Redis `SET NX`、或者状态机的条件更新（`UPDATE ... WHERE status = 'INIT'`）。见[《20 MQ 通用与选型》](../05-消息队列/20-MQ通用与选型.md)。

**架构师加分点**

单个 JDBC 本地事务只管理相应连接上的操作。多个支持 XA 的资源可以用全局事务协调，见 09-09。普通 HTTP 调用或缓存写入不会因此自动回滚，可按业务要求选择可靠消息、补偿和对账。评审设计时，看到"事务里调用了外部系统"，就应该追问：外部成功、本地失败怎么办？本地成功、外部失败怎么办？超时、状态未知时又怎么办？

**追问　外部扣款决定订单能否成功，怎么把调用移出数据库事务？**

先用短事务创建待支付订单和唯一支付请求号，提交后才请求扣款。远端明确成功，再用短事务按请求号把待支付改为已支付，检查更新行数。超时保留待确认状态，按原请求号查单或在对方支持幂等时重试，不能直接换号重扣。

发送方与定时扫描器都先按请求号把待发送改为处理中，只有条件更新成功的一方能发送。处理超时可能是认领后还没发，也可能是扣款成功后没回写。先查单，只有对方按原请求号保证幂等时才自动重放。查单和回调复用同一条条件更新规则，不能凭一条本地待处理记录就再次扣款。若本地订单已关闭却收到成功结果，单独记录差异并按业务规则退款或人工核对。

---

## 三、Web

### 05-14 Spring MVC 的请求处理流程

> ★★ ｜ 资深 ｜ 高频

**考察意图**：能否讲清 DispatcherServlet 如何协调各个组件，以及参数解析和返回值处理的位置。

**30 秒版回答**

以 Spring 7.0.6 的同步请求为例，`DispatcherServlet.doDispatch` 的主要步骤如下。

1. **查找处理器**：遍历 HandlerMapping（主要是 `RequestMappingHandlerMapping`），根据 URL、请求方法、请求头等找到对应的 Controller 方法，与匹配的拦截器一起组成 `HandlerExecutionChain`；
2. 依次执行拦截器的 **`preHandle`**，任何一个返回 false 就结束后续处理，并回调先前已通过的拦截器；
3. **查找适配器**：找到能执行这个处理器的 HandlerAdapter，注解控制器通常由 `RequestMappingHandlerAdapter` 调用；
4. **执行处理器**：参数解析器（`HandlerMethodArgumentResolver`）把请求转换成方法参数，`@RequestBody` 由 HttpMessageConverter（如 Jackson）反序列化；然后反射调用 Controller 方法；返回值处理器处理结果，`@ResponseBody` 由 HttpMessageConverter 序列化后写入响应；
5. 处理器正常返回后，逆序执行拦截器的 **`postHandle`**；
6. **处理结果**：如果有异常，交给 HandlerExceptionResolver 处理（`@ControllerAdvice` + `@ExceptionHandler` 就是在这里生效的）；如果返回的是视图，则渲染视图；
7. 逆序执行 **`afterCompletion`**，仅回调 `preHandle` 已成功返回 true 的拦截器。

**深入剖析**

```mermaid
flowchart TD
    A["Filter 链放行到 DispatcherServlet"] --> B["HandlerMapping 返回处理器与拦截器链"]
    B --> C["按顺序执行 preHandle<br/>假设全部通过"]
    C --> D["HandlerAdapter 解析参数并调用控制器"]
    D --> E{"同步请求的处理结果"}
    E -->|返回响应体| F["消息转换器写响应"]
    F --> G["逆序执行 postHandle"]
    E -->|返回视图| G
    G --> V{"需要渲染视图？"}
    E -->|控制器抛出异常| H["尝试用异常解析器处理"]
    H -->|已处理| V
    V -->|是| VIEW["渲染视图"]
    V -->|否| I["逆序执行 afterCompletion"]
    VIEW --> I
    H -->|未处理，向外抛出前| I
```

**Filter 和拦截器的区别**：

| 维度 | Filter | HandlerInterceptor |
| --- | --- | --- |
| 规范 | Servlet 规范 | Spring MVC |
| 位置 | DispatcherServlet 之前 | DispatcherServlet 内部 |
| 能拿到什么 | 原始请求和响应 | 还能拿到要执行的 Controller 方法（`HandlerMethod`） |
| 适合 | 编码、跨域、认证（Spring Security 就是一组 Filter）、请求日志 | 与具体接口相关的逻辑：权限注解检查、接口级埋点 |

**追问链**

1. **为什么在 Filter 里读取了请求体，Controller 就拿不到了？**
   请求体是一个输入流。[ContentCachingRequestWrapper](https://docs.spring.io/spring-framework/docs/current/javadoc-api/org/springframework/web/util/ContentCachingRequestWrapper.html) 只缓存已经被读取的内容，不会重置输入流。记录请求日志可在下游处理后取缓存，确需重读时才用限制大小且支持重放的包装实现。
2. **Spring 7 在 Web 层有什么新能力？**
   原生支持 **API 版本控制**：`@RequestMapping` 新增了 `version` 属性（已核对 spring-web 7.0.6），配合版本解析策略（请求头、路径、参数、媒体类型），可以把同一个路径的不同版本路由到不同的方法。

   例如在 `WebMvcConfigurer.configureApiVersioning` 中调用 `configurer.useQueryParam("v")`，给两个 `GET /orders` 方法分别声明版本 `1.0` 和 `2.0`。本机 Spring MVC 7.0.6 用 MockMvc 验证，传 `?v=1.0` 和 `?v=2.0` 分别进入对应方法。保持默认的版本必填和支持版本自动检测时，省略参数或传 `?v=3.0` 均返回 400。

**追问　两个方法都映射到 GET /orders，什么时候能共存？**

`RequestMappingHandlerMapping` 注册时用 `RequestMappingInfo` 表示整组匹配条件。相同路径可以用 `params = "state=paid"` 和 `params = "state=pending"` 分开。本机在 Spring 7.0.6 中注册两个相同条件的处理方法，第二次注册就报冲突。改为分别要求存在 `buyer` 和 `seller` 参数后，两者都能注册。用模拟请求同时携带两个参数，两个候选条件同等具体，这时才报匹配歧义。

选定方法后才解析入参。`HandlerMethodArgumentResolverComposite` 按顺序选择第一个支持该方法参数的解析器，并缓存这个选择。把路由条件只写进 `@RequestParam`，无法让映射阶段区分这两个方法。

**追问　前后端分离只返回 JSON，还算 MVC 吗？**

控制器仍负责把 HTTP 输入转成交给业务层的请求，再把结果映射为响应。传统页面把模型交给视图渲染，响应体方法通常让消息转换器直接写 JSON。两条路径共用请求映射和处理器调用。排查时先分清是路径或请求方法没匹配、参数解析失败，还是结果序列化失败。

**追问　三个拦截器依次执行，第二个返回 false，谁负责清理？**

上图的完成回调有前提。核对 Spring 7.0.6 的 `HandlerExecutionChain`，同步请求中仅在 `preHandle` 成功返回 true 后才推进完成回调的下标。第二个拦截器拒绝时，第三个没有执行，控制器没有调用，只有第一个收到 `afterCompletion`。第二个若在拒绝前设置了线程变量，必须自行清理。多个拦截器通过时按相反次序清理。参见 [HandlerInterceptor 的完成条件](https://docs.spring.io/spring-framework/docs/current/javadoc-api/org/springframework/web/servlet/HandlerInterceptor.html)。

Servlet 异步处理另有一个边界。初次派发启动并发处理后，原线程会走 `AsyncHandlerInterceptor.afterConcurrentHandlingStarted`，跳过本次的 `postHandle` 和 `afterCompletion`。若完成后再次派发，拦截器链会重新执行。不要把原线程的清理工作留给下一次派发。

---

### 05-22 全局异常处理是怎么实现的？Filter、拦截器、AOP 里抛的异常它都能接住吗？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：几乎每个项目都写了 `@RestControllerAdvice`，但"哪些异常它接不住""多个处理方法怎么选"才是区分度所在。

**30 秒版回答**

- `@ControllerAdvice` + `@ExceptionHandler` 由 `ExceptionHandlerExceptionResolver` 实现。它是 `DispatcherServlet` 里的一个 `HandlerExceptionResolver`，**只能处理 `DispatcherServlet.doDispatch` 内部抛出的异常**。
- 一次请求从外到内的顺序：**Filter → DispatcherServlet → 拦截器 preHandle → 参数解析与校验 → AOP 切面 → Controller 方法**。
- 能不能接住，看异常抛在哪一层：
  - 拦截器的 `preHandle` / `postHandle`、参数解析、参数校验、切面、Controller：都在 `doDispatch` 的 try 块里，**能接住**；
  - **Filter 里抛的异常接不住**，它在 `DispatcherServlet` 之外。Spring Security 的认证、鉴权异常就属于这一类，由它自己的 `ExceptionTranslationFilter` 处理；
  - 拦截器的 `afterCompletion` 里抛的异常只会被记录日志，不影响响应。
- 默认注册了三个异常解析器，按顺序尝试（已核对 spring-webmvc 7.0.6）：`ExceptionHandlerExceptionResolver` → `ResponseStatusExceptionResolver`（处理 `@ResponseStatus`）→ `DefaultHandlerExceptionResolver`（把 Spring 自己的异常翻译成 400、405、415 等状态码）。

**深入剖析**

```mermaid
flowchart TD
    A["Filter 链<br/>含 Spring Security"] --> B["DispatcherServlet.doDispatch"]
    B --> C["拦截器 preHandle"]
    C --> D["参数解析与校验"]
    D --> E["AOP 切面"]
    E --> F["Controller 方法"]
    F --> G["拦截器 postHandle"]
    C & D & E & F & G -->|"抛出异常"| H["HandlerExceptionResolver<br/>@ExceptionHandler 在这里生效"]
    A -->|"抛出异常"| I["Servlet 容器的错误处理<br/>Spring Boot 转发到 /error"]
```

**匹配规则**（已核对 `ExceptionHandlerExceptionResolver` 和 `ExceptionHandlerMethodResolver` 源码）：

1. **先找 Controller 自己的 `@ExceptionHandler` 方法**，找不到再按顺序遍历各个 `@ControllerAdvice`；
2. 在同一个类里，如果多个方法都能处理，选**继承层次上离实际异常最近**的那个；
3. 按实际异常类型找不到时，会**沿着 cause 链继续找**。所以被包装过的业务异常也可能被匹配到；
4. 多个 `@ControllerAdvice` 之间按 `@Order` 排序，**第一个能处理的就用它，不会跨类比较谁更精确**。

第 4 条是最常见的坑：一个优先级高的 advice 里写了 `@ExceptionHandler(Exception.class)` 兜底，另一个 advice 里针对 `BizException` 的处理方法就永远执行不到。兜底处理要放在优先级最低的 advice 里。

推荐写法（示意代码，未编译）：

```java
@Slf4j
@RestControllerAdvice
public class GlobalExceptionHandler extends ResponseEntityExceptionHandler {

    /** 业务异常：是预期内的失败，记录 info 即可 */
    @ExceptionHandler(BizException.class)
    public ProblemDetail handleBiz(BizException e) {
        log.info("business rule rejected, errorCode={}", e.getErrorCode());
        ProblemDetail detail = ProblemDetail.forStatusAndDetail(HttpStatus.UNPROCESSABLE_ENTITY, e.getMessage());
        detail.setProperty(ERROR_CODE_KEY, e.getErrorCode());
        return detail;
    }

    /** 兜底：不把内部异常信息返回给调用方 */
    @ExceptionHandler(Exception.class)
    public ProblemDetail handleUnknown(Exception e, HttpServletRequest request) {
        log.error("unexpected error, errorCode={}, uri={}", ErrorCode.SYSTEM_ERROR, request.getRequestURI(), e);
        return ProblemDetail.forStatusAndDetail(HttpStatus.INTERNAL_SERVER_ERROR, SYSTEM_ERROR_MESSAGE);
    }
}
```

- `ResponseEntityExceptionHandler` 是 Spring 提供的基类，已经为参数缺失、类型不匹配、请求体不可读、校验失败等二十来种框架异常准备了处理方法，继承它就能统一这些响应的格式。
- `ProblemDetail` 是 Spring 6.0 引入的错误响应体，对应 RFC 9457。Spring Boot 中通过 `spring.mvc.problemdetails.enabled=true` 让框架异常也输出这种格式（已核对 Spring Boot 4.0.4 的配置元数据）。

**追问链**

1. **Filter 里的异常想走统一的错误格式，怎么办？**
   两种做法：
   - 在 Filter 里注入名为 `handlerExceptionResolver` 的 Bean，catch 住异常后手动调用它的 `resolveException`，让异常进入同一套 `@ExceptionHandler`；
   - 不处理，让异常到达容器，由 Spring Boot 的 `/error` 端点输出，再自定义 `ErrorAttributes` 统一格式。
   认证类 Filter 更常见的做法是直接写响应并 return，不抛异常。
2. **访问一个不存在的路径，`@ExceptionHandler` 能处理吗？**
   能。Spring 7 的 `DispatcherServlet` 找不到处理器时直接抛 `NoHandlerFoundException`（已核对 7.0.6 源码）；静态资源找不到抛 `NoResourceFoundException`（6.1 引入）。老版本需要设置 `throwExceptionIfNoHandlerFound=true` 才会抛，这个开关在 7.0 的源码里已经没有了。
3. **想在拦截器的 `postHandle` 里给响应加个头，为什么不生效？**
   `@ResponseBody` 的返回值在 `HandlerAdapter` 里就已经写出并提交了响应，`postHandle` 执行时已经晚了。要改响应体或响应头，实现 `ResponseBodyAdvice`，它在消息转换器写出之前被调用。
4. **参数校验失败时，切面为什么没有执行？**
   参数解析和校验发生在 `HandlerAdapter` 调用 Controller 代理对象**之前**。校验不通过，方法根本没被调用，切面自然不会触发。想统计所有请求（包括校验失败的），要放在拦截器或 Filter 里。

**生产实践 / 踩坑**

- **兜底处理把异常信息原样返回**：`e.getMessage()` 里可能有 SQL、表名、内部地址。兜底分支只返回固定文案和错误码，详细信息只进日志。
- **业务异常也打 error 并带堆栈**：余额不足、库存不够这类预期内的失败会淹没真正的错误。业务异常记 info，不要堆栈；未知异常记 error，带堆栈。分类原则见[《最佳实践 · 项目工程开发》](../最佳实践/01-项目工程开发最佳实践.md)。
- **异步请求**　关键看失败结果是否交回 MVC。本机 Spring 7.0.6 用 MockMvc 验证，Controller 直接返回异步服务的 `CompletableFuture`，工作线程抛出的 `IllegalStateException` 在异步派发后由 `@ExceptionHandler` 处理。若 Controller 只提交后台任务便返回，任务后续失败不会自动改变已返回的响应，见 05-20。

---

### 05-23 参数校验怎么做？`@Valid` 和 `@Validated` 有什么区别？校验为什么会不生效？

> ★★ ｜ 资深 ｜ 高频

**考察意图**：看你是否清楚校验在请求处理的哪一步发生、失败时抛什么异常，以及能否系统地说出"加了注解却没校验"的原因。

**30 秒版回答**

- 规范是 Jakarta Bean Validation，实现是 Hibernate Validator。Spring Boot 需要单独引入 `spring-boot-starter-validation`，Web 的 starter 里不带。
- `@Valid` 是规范里的注解，可以标在字段上触发**嵌套校验**；`@Validated` 是 Spring 的注解，支持**分组**，标在类上还能开启**方法级校验**（基于 AOP）。
- 三种校验位置，对应三种异常：

| 写法 | 谁来校验 | 失败时抛出 |
| --- | --- | --- |
| `@RequestBody @Valid OrderCreateRequest req` | 参数解析器 | `MethodArgumentNotValidException`，默认 400 |
| `@RequestParam @Min(1) int page`（约束直接写在参数上） | Spring 6.1 起由 MVC 内置的方法校验完成 | `HandlerMethodValidationException`，默认 400 |
| Service 类上加 `@Validated`，方法参数上写约束 | `MethodValidationPostProcessor` 生成的 AOP 代理 | `ConstraintViolationException`，不处理的话是 500 |

- 第二行有个版本细节（已核对 spring-web 7.0.6 `HandlerMethod` 源码）：**Controller 类上如果标了 `@Validated`，内置的方法校验就不启用**，仍然走 AOP 那条路，抛的是 `ConstraintViolationException`。升级到 Spring 6.1 以后，Controller 类上的 `@Validated` 可以去掉。

**深入剖析**

```mermaid
flowchart TD
    A["请求进入 HandlerAdapter"] --> B["参数解析器把请求转成方法参数"]
    B --> C{"参数上有 @Valid<br/>或 @Validated？"}
    C -->|"有"| D["校验这个对象<br/>失败抛 MethodArgumentNotValidException"]
    C -->|"没有"| E{"参数上直接写了约束<br/>且类上没有 @Validated？"}
    D --> E
    E -->|"是"| F["内置方法校验<br/>失败抛 HandlerMethodValidationException"]
    E -->|"否"| G["调用 Controller 方法"]
    F --> G
```

分组和嵌套的写法（示意代码，未编译）：

```java
public record OrderCreateRequest(
        @NotNull(groups = Update.class) Long id,          // 只在更新时必填
        @NotBlank @Size(max = MAX_REMARK_LENGTH) String remark,
        @NotEmpty List<@Valid OrderItem> items,           // 集合元素要校验，@Valid 写在元素类型上
        @NotNull @Valid Address address) {                // 嵌套对象要校验，字段上必须加 @Valid

    public interface Update extends Default { }          // 继承 Default，更新时默认分组的约束也生效
}

@PostMapping
public OrderResponse create(@RequestBody @Valid OrderCreateRequest request) { ... }

@PutMapping
public OrderResponse update(@RequestBody @Validated(OrderCreateRequest.Update.class) OrderCreateRequest request) { ... }
```

**校验不生效的常见原因**：

1. 没有引入 `spring-boot-starter-validation`，注解存在但没有校验器，不报错也不校验；
2. 参数上漏了 `@Valid` / `@Validated`；
3. **嵌套对象的字段上没加 `@Valid`**，只校验了外层；
4. 指定了分组，但约束属于默认分组（分组接口没有继承 `Default`）；
5. Service 上的方法级校验**被同类内部调用**，没有经过代理，和 `@Transactional` 失效是同一个原因，见 05-12；
6. 用错了约束：`@NotNull` 不拦截空字符串，`@NotEmpty` 不拦截纯空格，字符串必填要用 `@NotBlank`；`@Min`、`@Size` 等约束遇到 null 一律通过，必填要另外加 `@NotNull`。

**追问链**

1. **`@RequestBody @Valid List<OrderItem> items` 能校验每个元素吗？**
   Spring 6.1 之前不能，因为 `List` 本身没有约束注解，`@Valid` 也不会展开容器。6.1 起内置的方法校验会处理"带 `@Valid` 的集合、数组、Map 参数"（已核对源码中的 `isIndexOrKeyBasedContainer` 判断），失败时抛 `HandlerMethodValidationException`。老版本的通常做法是包一层请求对象，或者在类上加 `@Validated`。
2. **怎么写自定义约束？**
   定义一个标了 `@Constraint(validatedBy = XxxValidator.class)` 的注解，实现 `ConstraintValidator<注解, 字段类型>`。校验器是由 Spring 创建的，可以注入其他 Bean。但**不要在校验器里查数据库**：格式校验和业务校验是两回事。
3. **校验应该放在哪一层？**
   - Controller 层：格式、必填、长度、范围，只依赖请求本身就能判断的规则；
   - 领域层：业务不变量，比如"订单金额等于明细之和""已发货的订单不能改地址"，写在实体自己的方法里，见[《27 DDD》](../06-三高与架构/27-DDD.md)27-07；
   - 中间各层不重复判空。整条链路在入口做一次校验，下游信任契约。
4. **一个字段不合法就立刻返回，还是把所有错误都返回？**
   默认会校验完所有约束。面向表单的接口适合全部返回，方便前端一次提示；面向内部调用的接口可以开启快速失败（Hibernate Validator 的 `fail_fast` 配置），减少无意义的校验开销。

**生产实践 / 踩坑**

- **三种异常只处理了一种**：全局异常处理只写了 `MethodArgumentNotValidException`，结果 `@RequestParam` 上的约束失败返回了 500。三种异常都要处理，或者继承 `ResponseEntityExceptionHandler` 后重写对应方法，再单独处理 `ConstraintViolationException`。
- **把字段的原始值写进错误响应**：手机号、证件号校验失败时，原值不应该回显到响应和日志里，只返回字段名和错误说明。
- **DTO 复用过度**：新增、修改、查询共用一个 DTO，靠分组区分，分组越来越多，没人说得清哪个接口校验了什么。读写分开建 DTO 通常比分组更好维护。

---

### 05-24 WebFlux 和 Spring MVC 有什么区别？有了虚拟线程，还需要响应式吗？

> ★★★ ｜ 资深 / 架构师 ｜ 中频

**考察意图**：是否理解响应式解决的是"线程被阻塞占用"的问题而不是"单次请求变快"，能否讲清它的约束，并对"要不要用"给出有依据的判断。

**30 秒版回答**

- Spring MVC 是**每个请求占一个线程**的模型：业务代码阻塞在 IO 上时，线程也跟着被占住。WebFlux 是**事件循环**模型：少量线程处理所有连接，IO 没就绪时线程去处理别的请求。
- WebFlux 基于 Reactive Streams 规范（`Publisher`、`Subscriber`、`Subscription`），Spring 用的实现是 Reactor：`Mono` 表示 0 或 1 个元素，`Flux` 表示 0 到 N 个。默认运行在 Reactor Netty 上。
- 它带来两样 MVC 没有的东西：**用很少的线程支撑大量慢连接**，以及**背压**（消费者告诉生产者"我还能处理几个"）。
- 它**不会让单个请求变快**，还要求**整条链路都不能阻塞**：数据库要用 R2DBC，HTTP 调用要用 `WebClient`，`ThreadLocal` 不再可靠。
- 虚拟线程出现后，"阻塞时不占用操作系统线程"这个收益用同步写法就能拿到。新项目默认用 Spring MVC 加虚拟线程；需要背压的流式场景、网关、已经运行良好的响应式系统，继续用 WebFlux。

**深入剖析**

```mermaid
flowchart TD
    subgraph MVC["Spring MVC：每个请求一个线程"]
        direction TB
        M1["请求 1 → 线程 1"] --> M2["调用数据库<br/>线程 1 阻塞等待"]
        M2 --> M3["拿到结果，线程 1 写响应"]
    end
    subgraph FLUX["WebFlux：事件循环"]
        direction TB
        F1["请求 1 → 事件循环线程"] --> F2["发出数据库请求后立即返回<br/>线程去处理请求 2、3"]
        F2 --> F3["数据库响应就绪<br/>事件循环线程继续处理请求 1"]
    end
    M3 ~~~ F1
```

**Reactor 的三个基本事实**：

1. **不订阅就什么都不发生**。`Mono` 和 `Flux` 只是对"将来怎么计算"的描述，WebFlux 框架在写响应时替你订阅。自己在代码里创建了一个 `Mono` 却没有把它接进返回的链路，它就不会执行，也不会报错。
2. **背压靠 `request(n)` 实现**。订阅者通过 `Subscription.request(n)` 声明还能接收多少个元素，生产者不能超发。上游是无法暂停的数据源（如行情推送）时，要显式选择策略：缓冲、丢弃、只保留最新。
3. **线程由调度器决定**。Reactor 内置的调度器默认值（已核对 reactor-core 3.8.4 源码）：

| 调度器 | 默认线程数 | 用途 |
| --- | --- | --- |
| `Schedulers.parallel()` | CPU 核数 | 不阻塞的计算 |
| `Schedulers.boundedElastic()` | CPU 核数 × 10，每个线程的任务队列上限 100000 | 包装不得不执行的阻塞调用 |

**在事件循环线程里阻塞会怎样**：

- 调用 `block()`：Reactor 能检测到，直接抛 `IllegalStateException: block()/blockFirst()/blockLast() are blocking, which is not supported in thread ...`（已核对源码中的这段文案）；
- 调用 JDBC、`RestTemplate`、`Thread.sleep` 这类普通阻塞方法：**不会报错**，但这个事件循环线程上的所有连接都要等它。事件循环线程数与 CPU 核数在同一量级，几个慢查询就能让整个服务失去响应。

不得不调用阻塞代码时，把它切到专门的调度器上（示意代码，未编译）：

```java
public Mono<Report> loadReport(String reportId) {
    return Mono.fromCallable(() -> legacyReportDao.query(reportId)) // 阻塞的旧代码
            .subscribeOn(Schedulers.boundedElastic())                // 放到弹性线程池执行，不占事件循环
            .timeout(REPORT_QUERY_TIMEOUT);
}
```

**追问链**

1. **`publishOn` 和 `subscribeOn` 有什么区别？**
   `subscribeOn` 决定**数据源从哪个线程开始发**，写在链路的哪个位置都一样，影响的是源头；`publishOn` 决定**它之后的操作符在哪个线程执行**，位置有意义。包装阻塞调用用 `subscribeOn`，把后续的处理切走用 `publishOn`。
2. **`ThreadLocal` 在 WebFlux 里为什么不可靠？traceId 怎么传？**
   一个请求的处理会在多个线程之间切换，线程和请求不再一一对应。Reactor 提供了随订阅传递的 `Context` 来代替。日志 MDC 和链路追踪依赖 Micrometer 的上下文传播库，通过 `Hooks.enableAutomaticContextPropagation()` 在线程切换时自动把 `Context` 里的值恢复到 `ThreadLocal`。链路追踪的原理见[《32 日志与可观测性》](../07-工程实践与稳定性/32-日志与可观测性.md)32-04。
3. **WebFlux 和虚拟线程能一起用吗？**
   能，两个方向都有支持：
   - WebFlux 6.1 起提供 `BlockingExecutionConfigurer`（已核对源码的 `@since 6.1`），可以让返回值不是响应式类型的 Controller 方法在指定的执行器上运行，这个执行器可以是虚拟线程；
   - Reactor 的 `boundedElastic` 可以通过系统属性 `reactor.schedulers.defaultBoundedElasticOnVirtualThreads=true` 改为使用虚拟线程，默认关闭（已核对 reactor-core 3.8.4）。
4. **什么场景下 WebFlux 仍然是更好的选择？**
   - **网关**：纯转发、连接数多、几乎没有业务阻塞，见[《12 Spring Cloud》](../03-分布式与微服务/12-SpringCloud.md)12-07；
   - **流式响应**：SSE、大模型逐字输出、文件流转发，数据是一段一段来的，需要背压；
   - **扇出很大的聚合**：一个请求要并发调用几十个下游并做超时、重试、合并，Reactor 的操作符比手写线程编排简洁；
   - 团队已经有成熟的响应式代码和排查经验。

**生产实践 / 踩坑**

- **响应式项目里混入阻塞调用**是头号问题：引入了一个只有同步客户端的 SDK，或者在过滤器里同步查了一次 Redis，压测时吞吐骤降。上线前用 BlockHound 这类工具在测试环境检测事件循环线程上的阻塞调用。
- **堆栈不可读**：异常堆栈里全是 Reactor 的内部类，看不出业务调用路径。开发环境可以打开 `Hooks.onOperatorDebug()`，生产环境用开销小得多的 `checkpoint()` 给关键链路做标记。
- **只把 Controller 改成返回 `Mono`，下面仍然是 JDBC**：线程模型变复杂了，阻塞一点没少，是最差的组合。要么整条链路响应式，要么保持同步写法并启用虚拟线程。

**架构师加分点**

选型时把问题还原成"瓶颈是不是线程"。如果服务的瓶颈在数据库或下游的处理能力，换成 WebFlux 不会提高吞吐，只会把排队的位置从线程池挪到连接池。只有当"大量线程阻塞在慢 IO 上、而下游还有余量"时，换线程模型才有收益；这种情况下，虚拟线程能以小得多的改造成本拿到同样的收益。响应式真正不可替代的是背压和流式组合能力，而不是省线程。迁移到虚拟线程的注意事项见[《03 Java 并发》](../01-Java核心/03-Java并发.md)03-23。

---

### 05-27 Spring MVC 怎么逐条推送结果？客户端断开后谁停掉上游？

> ★★ ｜ 资深 / 架构师

**考察意图**　能否处理长连接的线程占用、慢消费者和取消传播。

**30 秒版回答**

推送带事件类型和 ID 的文本可以用 SseEmitter。逐项写对象可以用 ResponseBodyEmitter，连续写文件字节可用 StreamingResponseBody。MVC 的异步处理可以释放原请求线程，实际响应写入仍可能阻塞。必须约束写入资源，并让断连、超时和完成都能停止上游。

**深入剖析**

以生成一份耗时报告为例。

```mermaid
sequenceDiagram
    participant C as 客户端
    participant M as MVC
    participant W as 写出任务
    participant U as 上游查询
    C->>M: 订阅报告
    M->>M: 注册完成、超时<br/>与错误回调
    M->>W: 安排写出任务
    W->>U: 分页取结果
    U-->>W: 下一批
    W-->>C: 写事件并刷新
    Note over C,W: 客户端断开，服务端可能还未察觉
    W--xC: 后续事件或心跳写入失败
    W->>U: 取消任务<br/>释放资源
```

在开始生产之前登记完成、超时、错误回调，让它们调用同一个幂等清理函数。客户端断开不一定立刻通知服务端，下一次写入或心跳可能才暴露问题。写失败就停止生产，清理订阅和任务，由 MVC 按异步错误流程收尾。不要让慢客户端积累无界队列。参见 [Spring MVC 异步响应](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-ann-async.html)。

**追问链**

1. **后端每秒写一次，前端为什么最后一次性看到？** 分别直连应用和经过网关观察首字节及每段到达时间。检查消息格式、刷新点、代理缓冲和压缩聚合。SSE 一个事件要有结束的空行。
2. **断线重连能保证不丢吗？** 事件 ID 只提供位置，服务端还需要有保留期的事件记录、重放逻辑和客户端去重。过期后让客户端重新取快照。

---

## 四、Spring Boot

### 05-15 Spring Boot 自动配置的原理

> ★★★ ｜ 资深 ｜ 高频

**考察意图**：能否讲清楚"从哪里读到候选配置、如何过滤、为什么用户的 Bean 能覆盖默认值"。

**30 秒版回答**

- `@SpringBootApplication` = `@SpringBootConfiguration` + `@EnableAutoConfiguration` + `@ComponentScan`。
- `@EnableAutoConfiguration` 通过 `@Import` 引入 `AutoConfigurationImportSelector`。它是一个 **DeferredImportSelector**，会等用户自己的配置类全部解析完之后才执行。
- 执行过程：
  1. 读取所有 jar 包中的 `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`，得到候选的自动配置类（Boot 2.7 引入这个文件，Boot 3 起自动配置只认它，已核对 Boot 4.0.4 的 jar 包中存在该文件）；
  2. `getAutoConfigurationEntry` 先去重，检查并移除显式排除的类，再调用过滤器。过滤器可利用编译期生成的 `spring-autoconfigure-metadata.properties` 快速排除类路径条件不满足的候选；
  3. 导入组汇总各次选择的结果，移除组内排除项，按 `@AutoConfiguration(before / after)` 等约束排序；
  4. 注册为配置类，其中的 `@Bean` 方法再由各种 `@Conditional` 条件决定是否生效。
- **用户的 Bean 为什么能覆盖默认值**：自动配置类在用户配置之后处理，而大量默认 Bean 都标注了 `@ConditionalOnMissingBean`，发现用户已经定义了同类型的 Bean，默认的就不再创建。
- 排查手段：启动参数加 `--debug` 打印条件评估报告；或者访问 Actuator 的 `/actuator/conditions` 端点，看每个自动配置为什么生效、为什么没生效。

**深入剖析**

```mermaid
flowchart TD
    A["@EnableAutoConfiguration"] --> B["AutoConfigurationImportSelector<br/>延迟到用户配置解析之后执行"]
    B --> C["读取所有 jar 中的<br/>AutoConfiguration.imports"]
    C --> D["去重、显式排除<br/>再按条件快速过滤"]
    D --> E["合并组内结果与排除项<br/>按 before / after 排序"]
    E --> F["注册自动配置类"]
    F --> G{"@Bean 方法上的条件<br/>@ConditionalOnMissingBean<br/>@ConditionalOnProperty ..."}
    G -->|"满足"| H["创建默认 Bean"]
    G -->|"用户已经定义了同类 Bean"| I["跳过，以用户的为准"]
```

常用条件注解：

| 注解 | 生效条件 |
| --- | --- |
| `@ConditionalOnClass` / `@ConditionalOnMissingClass` | 类路径中有 / 没有某个类 |
| `@ConditionalOnBean` / `@ConditionalOnMissingBean` | 容器中有 / 没有某个 Bean |
| `@ConditionalOnProperty` / `@ConditionalOnBooleanProperty` | 配置项满足条件 |
| `@ConditionalOnWebApplication` | 当前是 Web 应用 |
| `@ConditionalOnThreading(Threading.VIRTUAL)` | 开启了虚拟线程 |

**追问链**

1. **`@ConditionalOnBean` 为什么有时判断不准？**
   它只能看到**此刻已经注册**的 Bean 定义，结果依赖处理顺序。所以它主要用在自动配置类中，并且要用 `@AutoConfiguration(after = ...)` 确保被依赖的配置先处理；在用户的普通配置类中使用它很容易出错。
2. **Spring Boot 4 在自动配置上有什么变化？**
   原来的单个 `spring-boot-autoconfigure` 被拆分成大量按技术划分的模块，包名也随之改变。例如 `DataSourceAutoConfiguration` 现在位于 `spring-boot-jdbc` 模块的 `org.springframework.boot.jdbc.autoconfigure` 包中，`WebMvcAutoConfiguration` 位于 `spring-boot-webmvc` 模块（均已核对 Boot 4.0.4 的 jar 包）。代码里通过类名 `exclude` 自动配置、或直接引用自动配置类的地方，升级时需要修改 import。

**追问　升级 Boot 3，依赖包里的 spring.factories 要整个删掉吗？**

先逐个看键。[Boot 3 迁移说明](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-3.0-Migration-Guide) 移除的是通过 `EnableAutoConfiguration` 键登记自动配置类的方式。已有的初始化器、应用监听器等其他扩展仍可能从该文件加载。本机查 Boot 4.0.4 的核心 JAR，`META-INF/spring.factories` 里仍有 `ApplicationContextInitializer` 和 `ApplicationListener`。

排查 Starter 升级后失效时，先打开最终发布的 JAR，确认导入文件路径、类全名和打包合并结果，再看条件报告。候选类根本没被发现和被发现后条件不匹配，是两个不同的故障阶段。

**追问　换成 AutoConfiguration.imports 后，普通 JVM 应用在编译时就选完自动配置了吗？**

没有。清单记录的是候选类名。常规启动时仍要从运行时类路径读取清单，并结合依赖、环境属性和已注册的 Bean 判断条件。即使发布包完全相同，只改一个开关也可能让 `@ConditionalOnProperty` 得出不同结果。编译期生成的筛选元数据可以减少无效检查，AOT 构建提前处理应用上下文则是另外一个步骤。

---

### 05-16 Spring Boot 的启动流程

> ★★ ｜ 资深 ｜ 中频

**考察意图**：能否说清 SpringApplication.run 的主干，以及各类扩展点的执行时机。

**30 秒版回答**

1. **构造 SpringApplication**：根据类路径推断应用类型（Servlet、Reactive 或非 Web）；从 `spring.factories` 加载 `ApplicationContextInitializer` 和 `ApplicationListener`；推断主类。
2. **执行 `run()`**（已核对 Boot 4.0.4 源码中的调用顺序）：
   1. `listeners.starting`：发布启动事件；
   2. `prepareEnvironment`：创建环境，加载命令行参数、系统属性、环境变量、`application.yml` 等配置；
   3. `printBanner`；
   4. `createApplicationContext`：按应用类型创建上下文；
   5. `prepareContext`：执行 Initializer，把主类注册为 Bean 定义；
   6. **`refreshContext`**：调用 05-02 中的 `refresh()`，内嵌 Tomcat 的创建和对外监听分两个阶段完成；
   7. `afterRefresh`；
   8. `listeners.started`：发布 `ApplicationStartedEvent`；
   9. `callRunners`：执行所有 `ApplicationRunner` 和 `CommandLineRunner`；
   10. `listeners.ready`：发布 `ApplicationReadyEvent`，同步启动任务已经返回。

**深入剖析**

```mermaid
flowchart TD
    A["new SpringApplication<br/>推断应用类型<br/>加载 Initializer / Listener"] --> B["prepareEnvironment<br/>加载各类配置源"]
    B --> C["createApplicationContext"]
    C --> D["prepareContext<br/>执行 Initializer<br/>注册主类"]
    D --> E["refreshContext<br/>refresh()，启动内嵌 Web 服务器"]
    E --> F["started 事件"]
    F --> G["callRunners"]
    G --> H["ready 事件<br/>同步启动任务已返回"]
```

**追问链**

1. **启动后要执行初始化逻辑（预热缓存、注册服务），放在哪里？**
   放在 `ApplicationRunner` 或监听 `ApplicationReadyEvent`。在 Kubernetes 中，还应让就绪探针在这些初始化完成之后才返回成功，避免流量提前进入。
2. **Spring Boot 应用启动慢，怎么分析？**
   用 `BufferingApplicationStartup` 记录启动步骤（通过 Actuator 的 `/actuator/startup` 查看）找出耗时最多的 Bean；常见原因有扫描范围过大、某些 Bean 在初始化时做了远程调用、自动配置引入了用不到的组件。启动优化见[《04 JVM》](../01-Java核心/04-JVM.md)04-19。
3. **某个 Bean 初始化就要 5 秒，又不能去掉，能不能不阻塞其他 Bean？**
   Spring 6.2 起可以写 `@Bean(bootstrap = Bean.Bootstrap.BACKGROUND)`，让它在后台线程中初始化，其他 Bean 继续创建，容器刷新结束前会等它完成。实测 Boot 4.0.4，两个初始化各要 1.5 秒的 Bean，启动时间从 3.7 秒降到 1.6 秒。两个注意点：
   - 前提是容器里有名为 `bootstrapExecutor` 的线程池，Spring Boot 会自动给默认线程池注册这个别名（已核对源码）；
   - 有别的 Bean 直接注入了它，创建到那个 Bean 时就会停下来等，启动时间又回到 3.1 秒（实测）。这类依赖要加 `@Lazy` 或用 `ObjectProvider` 注入。

**追问　Spring 的关闭钩子和 Web 容器优雅停机有什么区别？**

默认的[关闭钩子](https://docs.spring.io/spring-boot/reference/features/spring-application.html)在 JVM 正常关闭时触发上下文关闭。应用通过生命周期组件停止接收工作，按依赖释放单例资源。Web 容器的优雅停机只负责请求入口和在途请求，业务自己创建的线程池、消息消费和长连接仍需单独管理。强杀没有这段保证，可靠消息和关键状态应在正常处理过程中持久化。分阶段时限和负载均衡摘流量见 <a href="07-Tomcat.md#07-11-tomcat-优雅停机是怎么回事">07-11</a>。

本机 Spring 7.0.6 显式关闭上下文，默认同步监听器先收到 `ContextClosedEvent`，随后单例才执行 `DisposableBean.destroy()`。收到事件只说明关闭流程已经开始，不能据此断言所有连接都已释放。

**追问　刷新容器、监听端口和业务就绪分别在什么时候？**

以 Boot 4.0.4 的 Servlet 应用为例，细分上面的刷新步骤。`onRefresh` 创建 Web 服务器，`WebServerStartStopLifecycle.start()` 在刷新结束阶段调用 `webServer.start()`，连接器才开始对外服务，见 07-10。随后还可能有启动任务运行。必需的缓存预热可放在同步 Runner 中，并让入口遵守就绪状态。异步任务只提交就返回时，应用就绪事件不能证明缓存已经装满。

---

### 05-17 如何设计一个自定义 Starter？

> ★★ ｜ 架构师 ｜ 中频

**考察意图**：是否有封装公共组件的经验，是否知道好 Starter 的设计原则。

**30 秒版回答**

- 结构：通常拆成两个模块。
  - `xxx-spring-boot-autoconfigure`：自动配置类 + 配置属性类 + `AutoConfiguration.imports` 注册文件；
  - `xxx-spring-boot-starter`：没有代码，只用来聚合依赖，使用方引入它即可。
  - 命名约定：官方 Starter 叫 `spring-boot-starter-xxx`，第三方叫 `xxx-spring-boot-starter`。
- 设计原则：
  - **可以被覆盖**：所有默认 Bean 加 `@ConditionalOnMissingBean`；
  - **可以被关闭**：提供 `xxx.enabled` 开关；
  - **按需生效**：用 `@ConditionalOnClass` 判断依赖是否存在；
  - **不使用组件扫描**：自动配置类只用 `@Bean` 显式声明，避免把不该注册的类扫进使用方的容器；
  - **配置有元数据、有校验**：引入 `spring-boot-configuration-processor` 生成配置提示，用 `@Validated` 在启动时校验配置；
  - **启动时不做重活**：不在初始化时发起远程调用，必要的连接延迟建立或异步建立。

**深入剖析**

```java
@AutoConfiguration
@ConditionalOnClass(AuditClient.class)
@ConditionalOnBooleanProperty(name = "company.audit.enabled", matchIfMissing = true)
@EnableConfigurationProperties(AuditProperties.class)
public class AuditAutoConfiguration {

    @Bean
    @ConditionalOnMissingBean
    public AuditClient auditClient(AuditProperties properties) {
        return new AuditClient(properties.getEndpoint(), properties.getTimeout());
    }
}

@Validated
@ConfigurationProperties(prefix = "company.audit")
public class AuditProperties {
    /** 审计服务地址 */
    @NotBlank
    private String endpoint;
    /** 调用超时时间 */
    private Duration timeout = Duration.ofSeconds(2);
    // getter / setter 省略
}
```

注册文件 `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`：

```text
com.company.audit.autoconfigure.AuditAutoConfiguration
```

**追问链**

1. **Starter 依赖的第三方库版本和使用方冲突怎么办？**
   Starter 中尽量把可选的依赖声明为 `optional`，由使用方决定是否引入；公司内部统一维护一个 BOM，约束所有 Starter 的依赖版本。

---

### 05-18 配置的加载优先级；@Value 和 @ConfigurationProperties 怎么选？

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否清楚线上"配置不生效"时该从哪里查起。

**30 秒版回答**

- 优先级从高到低（常用部分）：
  1. 命令行参数（`--server.port=8081`）；
  2. `SPRING_APPLICATION_JSON`；
  3. Java 系统属性（`-Dserver.port=8081`）；
  4. 操作系统环境变量（`SERVER_PORT=8081`）；
  5. jar 包**外部**的 `application-{profile}.yml`，然后是外部的 `application.yml`；
  6. jar 包**内部**的 `application-{profile}.yml`，然后是内部的 `application.yml`；
  7. `@PropertySource` 引入的配置；
  8. 默认属性。
- 通过 `spring.config.import` 可以引入额外的配置源，例如 Nacos 配置中心（见[《13 配置中心》](../03-分布式与微服务/13-配置中心.md)）。
- 宽松绑定：`server.port`、`SERVER_PORT`、`server-port` 都能绑定到同一个属性，这也是环境变量能覆盖配置文件的原因。
- `@Value` 和 `@ConfigurationProperties`：

| 维度 | @Value | @ConfigurationProperties |
| --- | --- | --- |
| 适合 | 零散的一两个值 | 一组相关的配置 |
| 类型安全 | 弱 | 强，支持嵌套对象、List、Map、Duration、DataSize |
| 宽松绑定 | 有限 | 完整支持 |
| 校验 | 不支持 | 配合 `@Validated` |
| IDE 提示 | 无 | 有（生成元数据） |
| SpEL 表达式 | 支持 | 不支持 |
| 不可变 | 不支持 | 支持构造器绑定，可以直接使用 record |

**追问链**

1. **线上修改了配置不生效，怎么排查？**
   用 Actuator 的 `/actuator/env` 查看最终生效的值以及来自哪个配置源，往往会发现被更高优先级的来源（环境变量、启动参数）覆盖了。

**追问　测试环境用了生产地址，先查 Profile 还是配置文件？**

先确认实际激活的 Profile 和配置源，再追到出错的单个属性。`@Profile` 决定某个 Bean 定义是否参与装配，`application-test.yml` 提供该环境下的属性，两者作用不同。即使测试实现已经生效，更高优先级的环境变量仍能覆盖地址。关键目标地址在启动时按环境校验，输出配置来源和脱敏后的目标，避免把口令或连接串打进日志。

---

### 05-19 Spring 的事件机制及其使用注意事项

> ★★ ｜ 资深 ｜ 中频

**考察意图**：是否清楚事件默认是同步的，以及由此带来的事务和异常问题。

**30 秒版回答**

- 用法：通过 `ApplicationEventPublisher.publishEvent(event)` 发布，用 `@EventListener` 方法监听。事件可以是任意对象。
- **默认是同步执行的**：监听器在发布者的线程中执行，处于发布者的事务中。监听器抛出的异常会传回发布者，可能导致发布者的事务回滚。
- 需要异步时，启用 `@EnableAsync` 并在监听器上加 `@Async`，配置合适的执行器和异常处理，见 05-20。需要在事务提交后才执行，用 `@TransactionalEventListener`，见 05-13。
- 事件只在**进程内存**中传递，进程崩溃就丢失，也不能跨服务。需要可靠性和跨服务时，用 MQ 加事务发件箱。

**深入剖析**

```java
@Service
@RequiredArgsConstructor
public class UserService {
    private final UserRepository userRepository;
    private final ApplicationEventPublisher publisher;

    @Transactional
    public void register(User user) {
        userRepository.save(user);
        publisher.publishEvent(new UserRegisteredEvent(user.getId()));
    }
}

@Component
@RequiredArgsConstructor
public class WelcomeCouponListener {
    private final CouponService couponService;

    /** 注册事务提交后再发券，异步执行，发券失败不影响注册 */
    @Async
    @TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)
    public void onRegistered(UserRegisteredEvent event) {
        couponService.grantWelcomeCoupon(event.userId());
    }
}
```

**追问链**

1. **事件机制和直接调用相比，好在哪里？**
   发布者不需要知道有哪些订阅者，新增一种后续处理（发券、发短信、更新统计）只需要加一个监听器，符合开闭原则。代价是调用链不再直观，需要在团队中约定好事件的命名和文档。

**追问　支付回调已落库，想用 Spring 事件加速扫表通知，怎样避免漏发和耗光连接？**

把状态变更和待通知记录放在同一个本地事务中。[事务事件](https://docs.spring.io/spring-framework/reference/data-access/transaction/event.html)在提交成功后只负责唤醒工作线程，进程刚提交就退出、唤醒丢失或队列拒绝时，定时扫描仍能找到记录。没有事务时默认不会执行这种监听器。不要等到提交后才首次写通知记录。

工作线程用短事务领取一小批，提交后释放连接再调用远端，用另一个短事务回写结果。过期领取可回收，回写校验领取代次，对方按通知号幂等。并发度要给在线事务预留连接。若每个请求都占着一个连接又同步等新事务取第二个连接，池子可能耗尽。具体的[提交后资源语义](https://docs.spring.io/spring-framework/docs/current/javadoc-api/org/springframework/transaction/event/TransactionalEventListener.html)见 05-13。

**追问　订单已创建，刷新本机缓存和通知仓库发货都用 Spring 事件吗？**

本机缓存允许短暂过期，可在提交后失效，再靠过期时间补救。发货需要跨服务、故障后能重放，应把待发事件与订单同事务落库，异步投到 MQ。用事件号去重，并让发货状态的推进具有幂等性。普通事件改成异步只改变执行线程，未增加持久化能力。

本机 Spring 7.0.6 配 H2 2.4.240 验证了三条路径。无事务发布和事务内发布后回滚时，都只有普通同步监听器执行。正常提交时普通监听器先执行，随后才是默认的 [事务监听器](https://docs.spring.io/spring-framework/reference/data-access/transaction/event.html)。开启 `fallbackExecution` 能让无事务发布也触发它，但此时并没有提交成功这一前提。

---

### 05-20 @Async 的原理与常见坑

> ★★ ｜ 资深 ｜ 高频

**考察意图**：是否知道 @Async 默认使用什么线程池，以及它和事务、上下文、循环依赖之间的问题。

**30 秒版回答**

- 代理模式下，`@EnableAsync` 注册 `AsyncAnnotationBeanPostProcessor`，由拦截器向选定执行器提交任务。能否立即返回取决于执行器和拒绝策略。
- **用哪个线程池**　`@Async("名字")` 会按限定符或名称查找 Executor，写错名称会失败。未显式指定时先看 `AsyncConfigurer` 是否提供了执行器，否则尝试按类型取得 TaskExecutor（包括能用 `@Primary` 消歧的情况），无法选出时再找名为 `taskExecutor` 的 Executor。仍找不到时拦截器可退回默认的 `SimpleAsyncTaskExecutor`，每个任务创建一个新线程。
- 在自动配置生效且使用平台线程时，Boot 4.0.4 默认的 `ThreadPoolTaskExecutor` 核心线程数为 8，队列容量和最大线程数均为 `Integer.MAX_VALUE`。核心线程忙时优先排队，队列几乎不可能先填满，实际并发通常停留在 8。只调高最大线程数无法缓解这种积压，还要限制队列容量并处理拒绝。开启虚拟线程后，Boot 会改用基于虚拟线程的 `SimpleAsyncTaskExecutor`。
- 常见坑：
  - 自调用不生效（和事务一样，不经过代理）；
  - 返回 void 时，方法体抛出的异常交给 `AsyncUncaughtExceptionHandler`，默认只打日志。提交时的异常仍可能直接抛给调用方。需要观察结果或失败时可返回 `CompletableFuture`；
  - 工作线程不会自动获得本次提交的上下文。可为执行器配置 `TaskDecorator`。Boot 4.1 起，自动配置的执行器可用 `spring.task.execution.propagate-context=true` 开启传播；
  - 真正换到工作线程后，命令式事务不会自动传过去。线程池饱和时要另看拒绝策略；
  - 循环依赖中若先注入了原始对象，随后才生成异步代理，可能在创建时失败，见 05-05。

**深入剖析**

```java
@Configuration
@EnableAsync
public class AsyncConfig {
    @Bean("notifyExecutor")
    public ThreadPoolTaskExecutor notifyExecutor() {
        ThreadPoolTaskExecutor executor = new ThreadPoolTaskExecutor();
        executor.setCorePoolSize(8);
        executor.setMaxPoolSize(16);
        executor.setQueueCapacity(1000);                     // 有界队列
        executor.setThreadNamePrefix("notify-");
        executor.setRejectedExecutionHandler(new ThreadPoolExecutor.CallerRunsPolicy());
        executor.setTaskDecorator(new ContextPropagatingTaskDecorator());   // 传递 traceId 等上下文（Spring 6.1+）
        executor.setWaitForTasksToCompleteOnShutdown(true);
        executor.setAwaitTerminationSeconds(30);
        return executor;
    }
}

@Service
@RequiredArgsConstructor
public class NotifyService {
    private final SmsClient smsClient;

    @Async("notifyExecutor")
    public CompletableFuture<Boolean> sendSms(String phone, String content) {
        return CompletableFuture.completedFuture(smsClient.send(phone, content));
    }
}
```

上例的 `ContextPropagatingTaskDecorator` 依赖 Micrometer 的 `context-propagation`，只捕获已接入的上下文。本机 Spring 7.0.6 配该库 1.2.1，工作线程读取自定义 ThreadLocal 得到 null。向 `ContextRegistry` 注册对应的 `ThreadLocalAccessor` 后再提交，才读到请求线程设置的值。

**自定义线程池会影响未指定执行器的异步方法。** 默认模式下，注册普通的 `Executor` 候选会让 Boot 退让，停止自动创建 `applicationTaskExecutor`。以下为 Boot 4.0.4 的实测情况，未通过自定义 `AsyncConfigurer` 指定默认执行器。

| 容器里自定义的 ThreadPoolTaskExecutor | 没写名字的 `@Async` 实际在哪里执行 |
| --- | --- |
| 没有 | Boot 默认线程池，线程名 `task-1`、`task-2`…… |
| 1 个 `notifyExecutor` | **全部挤进 `notify-` 线程池**，和短信任务抢线程 |
| 2 个，均未标为主候选且都不叫 taskExecutor | 退回 `SimpleAsyncTaskExecutor`，**每个任务新建一个线程**，没有上限 |
| 任意个，并设置 `spring.task.execution.mode=force`（Boot 3.5+） | 恢复 Boot 默认线程池 |

第一列的类型很重要。单独在 Spring 7.0.6 容器中注册一个名为 `notifyExecutor` 的 `Executors.newSingleThreadExecutor()`，它没有实现 Spring 的 `TaskExecutor` 接口，名字又不叫 `taskExecutor`，未指定执行器的异步调用实际落在 `SimpleAsyncTaskExecutor`。

`mode=force` 可以保留 Boot 自动配置的执行器。若用户的 `AsyncConfigurer.getAsyncExecutor()` 返回了执行器，Boot 4.0.4 仍优先使用它。需要隔离的任务应显式指定 `@Async` 的执行器名称，并测试线程名和饱和时的拒绝行为。

**追问链**

1. **@Async 和自己用线程池提交任务，怎么选？**
   @Async 写起来简单，但线程池的选择和异常处理被"藏"起来了，排查问题时不直观。核心链路建议显式注入线程池、显式提交任务，便于控制超时、降级和监控；边缘的、简单的异步任务可以用 @Async。
2. **`@Async` 方法能直接返回 String 吗？为什么在本类里调用却能拿到字符串？**
   经过异步代理时，方法应声明返回 `void` 或 `Future` 类型。本机 Spring 7.0.6 给返回 `String` 的方法指定了可用的执行器，代理调用时同步抛出 `IllegalArgumentException`，方法体执行了 0 次。同类直接调用绕过代理，同步执行了 1 次。需要字符串结果时可声明 `CompletableFuture<String>`，在方法内用 `CompletableFuture.completedFuture(value)` 返回，调用方通过代理返回的 Future 观察结果。

**追问　上面的短信任务在线程池满时，还能保证异步返回吗？**

不能。用相同的 `CallerRunsPolicy`，将线程池缩到一个工作线程、无缓冲队列。本机 Spring 7.0.6 配 H2，在事务内通过代理调用 `@Async` 方法，检查任务里的 `TransactionSynchronizationManager.isActualTransactionActive()`。空闲时由工作线程执行，结果为 false。用锁存器占满线程后，同一调用由提交线程执行，结果为 true。此时短信请求还会拖长原事务，见 05-28。若要求严格隔离，应用应显式处理拒绝。必须送达的通知可与业务记录一起落库，再由独立任务投递。

还要测关闭路径。执行器已关闭时，`CallerRunsPolicy` 会直接丢弃任务。本机 Spring 7.0.6 在执行器关闭后通过代理提交，方法返回了 CompletableFuture，调用 `get(100, TimeUnit.MILLISECONDS)` 却超时。需要明确失败反馈时，使用抛异常的拒绝策略，并在调用异步方法时处理提交失败。

---

### 05-28 @Async 和 @Transactional 放在一起，订单回滚了为什么通知还会成功？

> ★★★ ｜ 资深

**考察意图**　能否画出两个线程、两次代理调用和两个提交点。

**30 秒版回答**

常规命令式 Spring 事务依赖当前线程的资源绑定。请求线程把任务提交到另一个线程，外层事务不会随任务一起过去。工作线程若通过事务代理调用另一个 Bean，可以开启自己的事务。它先提交后，外层回滚不能撤销这次提交。

**深入剖析**

| 时序 | 请求线程 | 异步线程 |
| --- | --- | --- |
| 1 | 开启事务，保存订单，尚未提交 | 尚未开始 |
| 2 | 通过另一个 Bean 的异步入口提交任务 | 查询时可能还读不到订单 |
| 3 | 后续校验抛错，事务回滚 | 通知记录可能已经独立提交 |

同一方法同时标两个注解时，关键是哪个拦截器包住哪个、在哪个线程进入事务拦截器。默认代理模式下的自调用还可能同时绕过两个通知。为了让边界可测，拆成提交任务的异步入口和独立的事务服务，测试记录线程名、事务活动标志以及最终两张表的内容。参考 [Spring 事务代理规则](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html)。

**追问链**

1. **必须等订单提交后才通知怎么办？** 允许丢的进程内工作可用提交后事务事件。必须可靠交付时，与订单同事务写发件箱，后台重试且下游幂等，详见 05-13。
2. **线程池满时为什么偶尔看起来在同一事务里？** CallerRunsPolicy 在池未关闭时可能让提交线程执行任务。线程切换假设失效，事务传播、时延也随之改变。要把拒绝路径纳入测试。

**追问　用 CompletableFuture 等所有分支完成，一处失败能让所有写库操作一起回滚吗？**

`allOf` 聚合的是完成状态。Spring 常规 JDBC 事务跟当前线程绑定，某个工作线程已经提交的事务，不会因为调用方稍后拿到异常就撤销。若要求同库的多项修改原子可见，可并行做不产生副作用的计算，在单个事务内重新检查版本并集中写入。必须独立提交的分支则要记录结果和幂等补偿动作，不能把同一个数据库连接或事务上下文复制给多个线程。

---

## 五、版本演进

### 05-21 Spring 6 / 7 和 Spring Boot 3 / 4 有哪些重要变化？

> ★★★ ｜ 架构师 ｜ 高频

**考察意图**：是否跟进生态的演进，能否评估升级的成本和收益。

**30 秒版回答**

**Spring Framework 6 / Spring Boot 3（2022 年 11 月）**：

- 最低 **JDK 17**；
- **从 Java EE 迁移到 Jakarta EE**，例如 `javax.servlet` 迁到 `jakarta.servlet`。Java SE 的 `javax.sql.DataSource` 仍用原包名，不能全局替换 `javax`；
- AOT 处理与 GraalVM Native Image 的正式支持；
- 基于 Micrometer 的可观测性（Observation API），取代 Spring Cloud Sleuth；
- HTTP 接口客户端（`@HttpExchange`）；6.1 起有 `RestClient`、`JdbcClient`，并支持虚拟线程（Boot 3.2 的 `spring.threads.virtual.enabled`）。

**Spring Framework 7 / Spring Boot 4（2025 年 11 月）**：

- JDK 17 仍是最低要求，推荐使用 JDK 21 / 25；基线升级到 **Jakarta EE 11**（Servlet 6.1），内嵌 Tomcat 11；
- **内置弹性能力**：`@Retryable`（支持最大重试次数、延迟、抖动、倍数、最大延迟）和 `@ConcurrencyLimit`，配合 `@EnableResilientMethods` 启用（已核对 spring-context 7.0.6 中的 `org.springframework.resilience.annotation` 包）；
- **API 版本控制**：`@RequestMapping(version = "...")`（已核对 spring-web 7.0.6）；
- 采用 JSpecify 注解统一空值安全声明；
- Spring Boot 4 的**自动配置被拆分成按技术划分的模块**，包名随之改变（见 05-15）；
- Jackson 3 成为默认的 JSON 库（包名从 `com.fasterxml.jackson` 改为 `tools.jackson`，注解包保持不变），从 Boot 3 升级时要检查自定义的 ObjectMapper 配置和序列化器。依赖管理中仍保留了 Jackson 2 的 BOM，便于过渡；
- 依赖版本（已核对 `spring-boot-dependencies` 4.0.4）：Tomcat 11.0.18、Servlet 6.1、Jackson 3.1.0、Netty 4.2.10、HikariCP 7.0.2、Kafka 客户端 4.1.2。

**之后的两个小版本**（来自官方发行说明，未在本机运行）：

| 版本 | 新能力 | 升级时要检查 |
| --- | --- | --- |
| Boot 4.1（2026 年 6 月） | gRPC 服务端和客户端的自动配置；HTTP 客户端可配置 `InetAddressFilter` 拦截内网地址，防 SSRF；`@Async` 上下文传播开关 | 4.0 中已废弃的类和配置项被移除 |
| Framework 7.1 / Boot 4.2（2026 年 11 月） | `JdbcClient` 支持批量更新；Spring MVC 可以把未处理的异常统一渲染成 RFC 9457 格式；支持 HTTP `QUERY` 方法 | 见下 |

升到 4.2 时有几处**不看发行说明很难发现**的变化：

- **`RestTemplate` 正式废弃**，计划在 Framework 8.0 移除，Boot 的 `RestTemplateBuilder`、`TestRestTemplate` 一并废弃。新代码用 `RestClient` 或 `@HttpExchange`；
- **`spring-boot-starter-amqp` 换了含义**：现在提供的是通用 AMQP 1.0 支持，原来的 RabbitMQ 用法要改成依赖 `spring-boot-starter-rabbitmq`；
- **Redis 主从配置下，`spring.data.redis.database` 开始生效**：以前配了 `masterreplica.nodes` 时这个值被忽略，一直用的是 0 号库。升级后应用会突然去读写配置里写的那个库，看起来就像"缓存全丢了"；
- **请求参数绑定的嵌套层数默认最多 5 层**（7.1.1 起），超过时返回 400；
- `X-Forwarded-Prefix` 默认不再处理，网关靠它拼接路径前缀的要显式打开。

**深入剖析**

Spring 7 内置的方法级重试和并发限制。假设库存查询可安全重试，远端客户端以 `org.springframework.web.client.ResourceAccessException` 报告访问异常。

```java
@Configuration
@EnableResilientMethods
public class ResilienceConfig {
}

@Service
@RequiredArgsConstructor
public class InventoryClient {
    private final InventoryGateway remote;

    /** 最多重试 3 次，初始延迟 100ms，指数退避，带随机抖动，避免重试风暴 */
    @Retryable(includes = ResourceAccessException.class, maxRetries = 3, delay = 100, multiplier = 2, jitter = 50)
    public Stock query(long skuId) {
        return remote.query(skuId);
    }

    /** 该代理同一时刻最多放行 20 个并发调用，保护下游 */
    @ConcurrencyLimit(20)
    public void reserve(long skuId, int quantity) {
        remote.reserve(skuId, quantity);
    }
}
```

**追问链**

1. **从 Spring Boot 2.x 升级到 3 / 4，建议的路径是什么？**
   先升级到 2.7，处理废弃警告，再升级 JDK 到 17+。可用 OpenRewrite 迁移涉及 Jakarta EE 的包名，升级到 3.x 后逐个处理依赖兼容性。从 3.x 到 4.x 主要处理模块拆分、Jackson 3 以及被移除的废弃 API。
2. **有了 Spring 7 的 `@Retryable`，还需要 Resilience4j 吗？**
   Spring 7 内置的是方法级的重试和并发限制，足以应对简单场景；需要熔断器、限流器、舱壁隔离、统一的指标监控时，Resilience4j 或 Sentinel 仍然更完整。见[《26 高可用》](../06-三高与架构/26-高可用.md)。
3. **`@ConcurrencyLimit(20)` 能保证集群每秒最多调用 20 次吗？** 它限制本地并发执行数，调用结束就会释放名额。各实例独立计数。本机 Spring 7.0.6 把上限设为 1，让第一次同步调用占住名额，第二次按默认的 `BLOCK` 策略等待，直到第一次释放后才进入方法。从 7.0.3 起，若希望超额立即拒绝，可将 `policy` 设为 `ConcurrencyLimit.ThrottlePolicy.REJECT`。集群每秒配额要另做限流。
4. **用 AOT 构建后，启动时切换 Profile 能补回被排除的 Bean 吗？** AOT 会在构建期确定一批 Bean 定义。本机 Spring 7.0.6 调用 `refreshForAotProcessing`，带 `@Profile("test")` 的 `sandbox` 只在 test 环境注册，prod 环境没有该定义。需要这类组件时，应在构建阶段就选好条件。仅改变已有 Bean 读取的运行时属性是另一回事，见 05-18。

**架构师加分点**

升级的价值要算清楚：JDK 17 / 21 带来的 GC 和性能提升、虚拟线程、更好的可观测性，以及安全补丁的持续供给（旧版本 Spring Boot 的开源支持已经结束）。把升级拆成可以独立回滚的小步骤，并用自动化测试兜底，是控制升级风险的关键。

**追问　Spring 7 的重试为什么有时一次也没多试？**

先查注解包名与启用方式，再看是否经代理调用、异常是否在到达拦截器前被吞掉、异常类型是否匹配。命令式重试拦截器围绕目标调用，在匹配失败后按策略退避并重新调用，`maxRetries` 表示首次以外的重试次数。设置 2 时最多调用 3 次。不要直接套用另一套 Spring Retry 的 `maxAttempts` 语义。参见 [Spring Framework 弹性机制](https://docs.spring.io/spring-framework/reference/core/resilience.html)。

---

### 05-29 同样写 @Retryable，为什么迁移后多调用了一次，下游还收到了重复请求？

> ★★★ ｜ 资深

**考察意图**　区分两套注解的计数、恢复回调和代理边界，判断哪些失败能安全重试。

**30 秒版回答**

先看导入的包。[Spring Retry](https://github.com/spring-attic/spring-retry) 的 `maxAttempts` 包含第一次调用，[Spring Framework 7](https://docs.spring.io/spring-framework/reference/core/resilience.html) 的 `maxRetries` 只算失败后额外尝试的次数。把前者的 3 直接填到后者，会把最多三次调用变成四次。命令式代理看见匹配的异常才会按策略重新调用，远端可能已完成上一次请求。

**深入剖析**

| 对照项 | Spring Retry | Spring Framework 7 |
| --- | --- | --- |
| 注解所在包 | `org.springframework.retry.annotation` | `org.springframework.resilience.annotation` |
| 启用方式 | `@EnableRetry` | `@EnableResilientMethods` |
| 最多执行三次 | `maxAttempts = 3` | `maxRetries = 2` |
| 尝试耗尽 | 可由匹配的 `@Recover` 方法处理 | 命令式调用默认向外抛出最后的原始异常，旧库的恢复方法不会自动接管 |

本机分别运行两个独立容器，让目标方法每次都抛出配置中允许重试的异常。Spring Retry 1.2.5.RELEASE 配 `maxAttempts = 2`，实际执行两次后进入恢复方法。Spring Framework 7.0.6 配 `maxRetries = 2`，实际执行三次后抛出原异常。同一对象内部直接调用后者只执行了一次，调用没有经过重试代理。

上线前把入口、SDK 和下游重试预算合在一起算。若入口最多调用三次，SDK 每次又最多发两次，一笔业务最多产生六次下游调用。给整个链路设截止时间，对临时故障退避并加抖动。写请求复用同一业务幂等键，超时后能查结果再决定是否重发。

**追问链**

1. **业务方法捕获异常后返回失败码还会重试吗？** 只按异常匹配的代理看到的是正常返回。对明确可重试的失败要保留异常语义，永久性参数错误直接返回。
2. **数据库死锁后如何重试？** 确保失败事务先完整回滚，再由外层重试器发起新的事务，检查实际代理顺序及已有外层事务。不要在持有连接或锁时等待退避。
