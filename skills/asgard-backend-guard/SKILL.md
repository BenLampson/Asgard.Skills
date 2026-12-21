---
name: asgard-backend-guard
description: "复查 Asgard 后端改动，检查分层、统一响应、租户隔离、审计和乐观锁。新增或修改 CRUD 后用于自查；开发规范由对应模块 skill 定义。"
---

# Asgard Backend Guard

## 复查目标

沿受影响的 Controller、Service、Repository 和 Entity 路径核实行为。优先报告数据覆盖、并发失败、越权和响应契约破坏，区分可复现错误、维护风险与风格建议。专项判断可用 [复查清单](references/review-checklist.md)。

## 核心检查项

### 1. 文件结构

按 `$asgard-dotnet-11-csharp-15` 和目标分析器检查每个 .cs 文件的顶层类型，特别是 Controller 与 DTO、服务与业务实现混放。无法核实的规则列为待验证。

### 2. 乐观锁更新检查

以下实体按乐观锁更新检查：

- 实体继承 `AbsAsgardBaseEntity`
- 实体继承 `AbsAsgardTenantEntity`
- 实体继承 `AbsAsgardTenantUserDataEntity`
- 实体存在 `Version` 字段
- 实体带 `[Column(IsVersion = true)]`

复查结论必须遵守以下硬规则：

- `Create` 场景可以使用 `dto.ToEntity()`
- `Update` 场景默认禁止使用 `dto.ToEntity()` 后直接 `UpdateAsync(entity)`
- 更新时必须先从数据库读取当前实体，再在原实体上应用允许修改的字段
- `Version` 只能来自数据库当前实体，不能信任 DTO 或前端
- 不允许 DTO 覆盖 `CreateTime`、`CreateBy`、`Deleted`、`TenantId`、`ClientId` 等持久化字段
- 对租户实体，不允许在更新时随 DTO 覆盖租户归属字段；按 `$asgard-dotnet-11-csharp-15` 执行，单实体共享缓存补丁禁止常规归属更新，不能仅凭注释放开
- 如果实体有 `Update(...)`、`Enable()`、`Disable()` 等行为方法，优先调用实体方法
- 如果实体没有行为方法，再显式逐字段赋值，并在约定需要时调用 `MarkAsUpdated()`

沿 `UpdateAsync(string id, XxxDto dto, ...)` 追踪实体来源，确认未用 DTO 重建对象直接更新。示例：

```csharp
var entity = await repository.GetByIdAsync(id)
    ?? throw new InvalidOperationException($"未找到实体：{id}");

entity.Update(...);
await repository.UpdateAsync(entity);
```

### 3. 分层边界检查

- Controller 只能做输入输出编排，不能直接写仓储或拼 ORM 查询
- Service 负责业务编排，不要直接返回给前端的响应壳模型
- Repository 只做数据访问，不要塞业务判断
- Entity 负责自己的状态行为时，优先把状态变更放在实体方法中

### 4. 统一响应检查

- Controller 必须继承 `BaseController`
- 对外业务 API 路由必须以 `/api` 作为第一段路径，最终 URL 应为 `https://xxx.com/api/xxxx`
- `[Route("users")]`、`[Route("[controller]")]` 或 Action 裸路径导致业务接口挂在站点根路径时，默认按问题报告
- 健康检查、静态文件、OpenAPI、OIDC discovery/JWKS 等框架或协议端点可以不套 `/api`，但业务 Controller 不应例外
- 对外返回必须使用 `Response<T>`、`Response<object>`、`PageResponse<T>` 或 `CursorResponse<T>`
- 不要直接返回裸 DTO、VO、集合、字符串、布尔值、数字、匿名对象

### 5. 租户与审计字段检查

- 租户默认依赖框架全局过滤与身份上下文，不要到处手写默认 `TenantId` 过滤
- 不要让前端输入决定 `TenantId`、`CreateBy`、`CreateTime`、`Deleted`
- 后台服务或平台级特例如果允许跨租户，必须由服务端 `ICrossTenantScopeAuthorizer` 授权后创建 `CreateCrossTenantScope()`；检查空范围拒绝、缓存命中归属校验和提交后失效，不能只靠用户类型、空租户或注释
- 列表后逐项 `GetById/GetAsync` 是否引入不同归属复核、重复查询或并发删除窗口？合法直属空 TenantId 不得自动“修复”为某个租户。只读汇总可在已授权查询快照上共享纯评估器，详情与写入仍走正常授权；参见 [查询边界](../asgard-database/references/shared-entity-cache-tenant-scopes.md#列表与单实体读取的边界)。
- 租户边界修复的回归是否使用真实全局过滤与仓储，覆盖直属空归属、单租户隔离和 `Unset` 拒绝？涉及缓存或并发时覆盖相应真实路径，不能仅靠 mock 返回值证明隔离。
- 软删除审计基类必须由业务显式选择；不要批量修改现有实体继承关系
- `Delete` / `DeleteAsync` 默认仍是物理删除；不要假设存在 AOP 软删除拦截器
- 不要假设框架会自动添加 `Deleted == false` 全局过滤
- `SoftDeleteAsync` / `RestoreAsync` 属于乐观锁更新，必须基于数据库已查询出的当前实体执行
- 实体切换到软删除审计基类时，必须同步检查目标表是否已有可空的 `delete_time`、`delete_by`

## 评审交付

按影响报告能定位到代码的缺陷、触发条件和后果，区分已复现行为与待验证风险。无明确发现时说明检查范围与证据缺口。修复任务用原触发条件复验。

## 参考导航

- 编码硬规则看 `$asgard-dotnet-11-csharp-15`
- 数据访问与乐观锁规则看 `$asgard-database`
- Controller 统一响应规则看 `$asgard-api-development`
- 仓储与服务职责边界看 `$asgard-repository-service-registration`
- 需要更详细复查清单时，读取 `references/review-checklist.md`
