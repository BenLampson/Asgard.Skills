---
name: asgard-base-types
description: "查询 Asgard 基类的继承条件和字段语义：BaseController、Response、PluginBase、AbsAsgardContext、用户信息与审计实体。实现具体功能时使用对应模块 skill。"
---

# Asgard 核心基类与基础模型

## 作用

本 skill 说明 Asgard 框架提供的核心基类和基础模型的用法。

什么时候使用本 skill：
- 需要实现控制器时，确定如何继承 `BaseController`
- 需要实现插件时，确定如何继承 `PluginBase`
- 需要使用统一 API 响应格式时
- 需要获取框架公共能力时，确定如何使用 `AbsAsgardContext`
- 不清楚某个基类有哪些核心字段时

## 核心基类速查表

| 基类 | 作用 | 使用场景 |
|------|------|----------|
| `BaseController` | Web API 控制器基类 | 所有控制器继承它 |
| `PluginBase` | 插件基类 | 所有插件继承它 |
| `AbsAsgardContext` | 框架统一上下文 | 注入它获取缓存、消息、分布式锁、作业等能力 |
| `AbsAsgardUserInfo` | 框架统一用户信息基类 | IDP、身份上下文、授权链路都围绕它建模 |
| `AbsAsgardSoftDeleteAuditedEntity` | 普通实体的可选软删除审计基类 | 需要 `delete_time`、`delete_by` 时使用 |
| `AbsAsgardTenantSoftDeleteAuditedEntity` | 租户实体的可选软删除审计基类 | 同时需要租户隔离和删除审计时使用 |
| `AbsAsgardTenantUserDataSoftDeleteAuditedEntity` | 租户用户实体的可选软删除审计基类 | 同时需要租户、用户归属和删除审计时使用 |
| `Response<T>` | 统一 API 响应模型 | 所有非分页 API 默认返回此类型 |
| `PageResponse<T>` | 页码分页响应 | 所有页码分页查询必须返回 |
| `CursorResponse<T>` | 游标分页响应 | 所有游标分页/无限滚动查询必须返回 |
| `HostConfig` | 宿主根配置 | 宿主全局配置 |
| `PluginConfig` | 插件系统根配置 | 插件系统配置 |

## BaseController（控制器基类）

**用法：**

```csharp
namespace {Namespace}.Controllers;

public class {ControllerName}Controller : BaseController
{
    public {ControllerName}Controller(AbsAsgardContext asgardContext)
        : base(asgardContext)
    {
    }

    // 你的 Action 方法...
}
```

**核心特性：**
- 自动注入 `AbsAsgardContext` 并暴露为 `protected` 字段
- 提供便捷响应方法：`Success(data)`, `SuccessPage(...)`, `SuccessCursor(...)`, `Fail(code, message)`, `NotFound(...)`, `BadRequest(...)`
- 所有响应自动包装为统一格式

**硬约束：**
- 所有控制器都必须继承 `BaseController`
- 统一响应模型只约束 Controller 对外返回，不约束 Service / Repository 的内部返回类型
- Service 层负责产出 DTO，Controller 层负责把 DTO 转成 VO 并包装成统一响应
- 所有 Action 都必须返回 `Response<T>`、`Response<object>`、`PageResponse<T>` 或 `CursorResponse<T>`
- 不允许 Controller 直接返回裸对象、裸集合、基元类型或匿名对象

## 统一响应模型

Asgard 提供四种响应模型：

| 类型 | 用途 |
|------|------|
| `Response<T>` | 标准单对象响应 |
| `Response<object>` | 无数据响应 |
| `PageResponse<T>` | 页码分页（带 totalCount）|
| `CursorResponse<T>` | 游标分页（瀑布流/无限滚动）|

**强制规则：**

- 单对象、详情、创建、修改、删除等接口由 Controller 统一返回 `Response<T>` 或 `Response<object>`
- 页码分页接口由 Controller 统一返回 `PageResponse<T>`
- 游标分页接口由 Controller 统一返回 `CursorResponse<T>`
- 不允许自己再定义另一套“通用 API 响应模型”替代 `Response` 家族

**示例：**

```csharp
// 成功返回数据
return Success(data);

// Controller 中先把 DTO 列表转成 VO，再返回分页响应
return SuccessPage(vos, totalCount, page, size);

// 失败
return Fail(400, "参数错误");

// 未找到
return NotFound<User>("用户不存在");
```

通过 `Response` 静态工厂创建：

```csharp
// 创建成功响应
var response = Response.Success(data);

// 创建失败响应
var response = Response.Fail<User>(404, "Not found");
```

## PluginBase（插件基类）

**用法：**

```csharp
namespace {Namespace};

public class {PluginName}Plugin : PluginBase
{
    public override string Id => "{plugin_id}";
    public override string Name => "{plugin_name}";
    public override Version Version => new({major}, {minor}, {patch});

    public override string Description => "{description}";

    protected override Task OnInitializeAsync(CancellationToken cancellationToken)
    {
        var logger = CreateLogger();
        logger.LogInformation("Plugin {PluginId} initialized", Id);
        return Task.CompletedTask;
    }
}
```

**必须实现：**
- `Id` - 插件唯一标识
- `Name` - 插件显示名称
- `Version` - 版本号

**可重写钩子：**
- `OnConfigureServicesAsync` - 注册服务
- `OnInitializeAsync` - 初始化（此时 `GetService` 可用）
- `OnStartAsync` - 启动
- `OnStopAsync` - 停止
- `OnDisposeAsync` - 释放

**便捷方法（在 `OnInitializeAsync` 及之后可用）：**
- `GetService<T>()` - 获取必需服务
- `GetOptionalService<T>()` - 获取可选服务
- `GetAsgardContext()` - 获取框架上下文
- `CreateLogger()` - 创建日志器

**⚠️ 重要约束：**
- `ServiceProvider` 只在 `InitializeAsync` 之后可用
- 在构造函数和 `ConfigureServicesAsync` 中不能调用 `GetService()`

## AbsAsgardContext（框架统一上下文）

`AbsAsgardContext` 是每个作用域的业务入口。控制器已有 `AsgardContext`，服务通过构造函数注入。模块对象始终存在，有效配置和最近异常分别见 `Configuration` 与 `LastError`。应用依赖可选服务时通过 `Status` 判断，必需服务的异常由调用方向上传播。

```csharp
var cached = await context.Redis.Cache.GetAsync<Order>(key, cancellationToken);
context.Trace.AddTag("OrderId", orderId);
```

`context.GetFeatures()` 枚举规范入口。Redis 子能力使用 `context.Redis`，数据库工作单元和受租户过滤的 ORM 使用 `context.Database`，日志使用 `context.Log`，强类型配置使用 `context.Config.Get<TConfig>()`。共享资源的启停和释放由宿主管理。最小宿主和空容器的默认状态、已移除属性迁移见 [Context 能力表](../asgard-context-usage/references/context-feature-matrix.md)。

## AbsAsgardUserInfo（统一用户信息基类）

**作用：** 定义 Asgard 身份链路中的统一用户模型，负责在标准 claims 与运行时用户对象之间做双向转换。

**标准字段：**

| 字段 | 说明 |
|------|------|
| `Sub` | 用户主体标识，映射 `sub` |
| `UserId` | 业务用户标识，映射 `user_id` |
| `TenantId` | 租户标识，映射 `tenant_id` |
| `Roles` | 角色列表，映射 `roles` |
| `Permissions` | 权限列表，映射 `permissions` |
| `Scope` | 作用域列表，映射 `scope` |
| `UserMetadatas` | 用户元数据，映射 `userMetadatas` |
| `TenantMetadata` | 租户元数据，映射 `tenantMetadata` |

**关键规则：**

- 需要扩展用户字段时，继承 `AbsAsgardUserInfo`
- 需要支持自定义字段双向转换时，重写 `InitFromClaims()` 和 `ToClaims()`
- 不要自己额外发明另一套“用户信息上下文模型”
- 运行时读取当前用户时，优先通过 `IAsgardIdentityContext.UserInfo` 获取

更完整的 IDP、claim 契约、测试写法请转到 `$asgard-identity-userinfo`。

## 可选软删除审计实体基类

只有业务表需要准确记录逻辑删除时间和删除人时，才选择对应的审计基类：

```csharp
public class Article : AbsAsgardTenantSoftDeleteAuditedEntity
{
    // 业务字段
}
```

新增能力：

- `DeleteTime` 映射 `delete_time`，使用可空 UTC 时间
- `DeleteBy` 映射 `delete_by`，使用可空主体标识
- `MarkAsDeleted(deleteBy)` 设置删除状态和审计信息；重复调用保留首次删除记录
- `Restore()` 清除删除状态、`DeleteTime` 和 `DeleteBy`

继承选择：

| 业务边界 | 基类 |
|----------|------|
| 普通实体，不需要删除审计 | `AbsAsgardBaseEntity` |
| 普通实体，需要删除审计 | `AbsAsgardSoftDeleteAuditedEntity` |
| 租户实体，不需要删除审计 | `AbsAsgardTenantEntity` |
| 租户实体，需要删除审计 | `AbsAsgardTenantSoftDeleteAuditedEntity` |
| 租户用户实体，不需要删除审计 | `AbsAsgardTenantUserDataEntity` |
| 租户用户实体，需要删除审计 | `AbsAsgardTenantUserDataSoftDeleteAuditedEntity` |

硬边界：

- 新审计基类是显式选择，不要修改已有实体的继承关系，除非同时安排对应表结构迁移
- 继承审计基类不会改变现有 `Delete` / `DeleteAsync` 的物理删除行为
- 继承审计基类不会自动注册 `Deleted == false` 全局过滤
- 需要仓储级显式软删除时，配套继承 `AbsAsgardSoftDeleteRepositoryBase<TEntity, TKey>`

## 代码模板

完整模板见 `templates/` 目录：
- `BaseController.cs.template` - 控制器基类模板
- `PluginBaseImplementation.cs.template` - 插件实现模板
- `AbsAsgardContextInjection.cs.template` - 上下文注入模板
- `ResponseSuccess.cs.template` - API 响应示例模板

## 参考源码

需要查看完整定义时读 `references/`：
- `BaseController.cs` - 控制器基类
- `ResponseStaticFactory.cs` - 响应工厂方法
- `PluginBase.cs` - 插件基类
- `AbsAsgardContext.cs` - 框架上下文抽象
- `AbsAsgardUserInfo.cs` - 统一用户信息基类

## 不要这样做

- ❌ 不要为了"更灵活"而绕开现有基类，自己复制同名字段
- ❌ 不要在 `ConfigureServicesAsync` 或构造函数中调用 `GetService()` / `CreateLogger()`
- ❌ 不要误把 `PluginBase.ServiceProvider` 当作任何阶段都可用
- ❌ 不要在已有 `Response` 家族的情况下，自己再定义另一套通用响应格式
- ❌ 不要把 Controller 对外统一响应的规则错误地下沉到 Service / Repository 层
- ❌ 不要让 Controller 直接返回裸 `VO`、`DTO`、集合或基元值
- 通过模块的 `Status` 判断配置状态，通过 `LastError` 定位运行故障。
- ❌ 不要绕开 `AbsAsgardUserInfo` 再单独造一套用户信息模型
- ❌ 不要因为框架提供软删除审计基类，就批量修改现有实体继承关系或表结构
- ❌ 不要假设软删除审计实体会自动过滤已删除数据
