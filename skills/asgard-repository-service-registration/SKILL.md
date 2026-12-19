---
name: asgard-repository-service-registration
description: "实现 Asgard 9 的服务与仓储契约、插件归属和手工 DI，排查 ASG1001–1003 及 ASG1101–1102。"
---

# 服务与仓储注册

调用现有能力先读服务接口、请求与返回模型和相邻测试。接口应写清查询范围、空值、取消、业务错误和副作用。改持久化才继续读仓储接口、实体和实现。

## 宿主自动注册

- 一个具体入口的插件程序集，`[Service] OrderService : IOrderService` 和 `[Repository] OrderRepository : IOrderRepository` 会由宿主装配。调用者注入接口，同一作用域共享一个实例。无需写扫描回调。
- 默认唯一匹配 `I + 实现类名`。不同名或冲突时指定 `[Service(typeof(IOrderReader))]`。契约必须是实际实现的封闭接口。辅助接口、具体类和释放接口不自动注册。
- 同程序集有多个入口，即使只选了一个也要声明 `[Service(Plugin = typeof(OrdersPlugin))]` 或对应的仓储标记。控制器与作业也应标明归属。
- 同一普通业务契约重复注册会阻止构建。集合、装饰器、keyed 服务、开放泛型、非 Scoped 生命周期由插件移除标记并手工注册整组。不要把可释放对象重复登记到多个服务描述符。
- 非插件容器可按需调用 `AddRepositories` 或 `AddServices`，仅用于无入口或单入口程序集。业务配置另用 `context.RegisterPluginConfiguration<TConfig>()`。

## 数据边界

仓储派生类向基类传入 `IFreeSql`、`IAsgardCache`、`ILogger` 和 `IAsgardRepositoryContext`。保留租户身份、追踪和锁上下文。跨仓储事务从服务显式传入同一个 `IUnitOfWork`，用 `WithUnitOfWorkAsync(unit, ct => InsertAsync(entity, ct), token)` 临时绑定，按顺序执行。细节见 [数据库](../asgard-database/SKILL.md)。

## 验证

分别验证同 scope、跨 scope、禁用插件、冲突和释放次数。ASG1001 查同名接口，ASG1002 查直接注入实现，ASG1003 查非法特性或契约。ASG1101 查自动和手工注册冲突，ASG1102 查入口归属。定位标记时参考 [ServiceAttribute](references/ServiceAttribute.cs) 和 [RepositoryAttribute](references/RepositoryAttribute.cs)。

按任务取用 [服务](templates/Service.cs.template)、[仓储](templates/Repository.cs.template)、[独立容器扫描](templates/AddRepositories_Manual.cs.template)。接口和实现分文件，目录遵循 [插件结构](../asgard-plugin-structure/SKILL.md)。

## 并发更新

对于继承 `AbsAsgardBaseEntity`、`AbsAsgardTenantEntity`、`AbsAsgardTenantUserDataEntity` 的实体服务，生成更新代码时必须遵守以下要求：

- 遇到 `UpdateAsync(string id, XxxDto dto, ...)` 之类的方法签名时，先检查实体是否带 `Version` / `[Column(IsVersion = true)]`
- 只要存在乐观锁字段，就必须先从仓储读取当前实体
- 优先调用实体自己的 `Update(...)`、`Enable()`、`Disable()` 等行为方法
- 如果没有行为方法，再在服务层显式逐字段赋值
- 如果实体约定需要更新时间或审计标记，赋值后显式调用 `MarkAsUpdated()`
- 禁止让 DTO 覆盖 `CreateTime`、`CreateBy`、`Deleted`、`TenantId`、`ClientId` 等持久化字段

推荐模式：

```csharp
var entity = await repository.GetByIdAsync(id)
    ?? throw new InvalidOperationException($"未找到实体：{id}");

entity.Update(...);
await repository.UpdateAsync(entity);
```

反模式：

```csharp
var entity = dto.ToEntity();
entity.Id = id;
await repository.UpdateAsync(entity);
```
