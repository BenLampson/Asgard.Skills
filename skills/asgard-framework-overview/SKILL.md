---
name: asgard-framework-overview
description: "为跨模块或入口不明确的 Asgard 框架任务选择专项 skill，说明宿主、插件和基础设施的职责。已明确模块的任务直接使用对应 skill。"
---

# Asgard Framework Overview

## 定位目标模块

交付能对应到目标版本的模块、入口和验证路径。区分插件入口类与 Program.cs，核对 starter 是否独立。跨模块时查阅 `references/framework-architecture.md`，实现以目标版本源码为准，快照仅用于匹配的版本。

- 常用入口有 `YggdrasilHost.CreateBuilder(...)`、`PluginWebAppDefaults.RunAsync<TPlugin>()`、`UseBuiltInPlugin<TPlugin>()`、`BaseController` 和 `AbsAsgardContext`。
- 如果走 Yggdrasil 默认链路，通常不需要手写 `UseAuthorization()`；只有完全自定义或旁路默认链路时，才需要显式补齐认证授权中间件。

## 开发基线

- Asgard 8.x 运行库只支持 `net11.0`，宿主和插件使用 C# 15。API 文档由 ASP.NET Core OpenAPI 与 Scalar 提供；旧应用见 [迁移到 Asgard 8.x](../asgard-host-features/references/openapi-scalar.md#迁移到-asgard-8x)。

- 处理 Asgard 9.0.0 的包升级时，按 [NuGet 升级指引](../asgard-dotnet-11-csharp-15/references/nuget.md) 检查 starter、插件和测试项目的直接引用及最终还原版本。
- 缓存使用 `IAsgardCache` 和 Redis；旧缓存配置按 `$asgard-cache` 的迁移步骤处理。
- 不把某个固定版本称作“最新”。发包或升级时核对目标源码版本；缺少事实时明确版本假设，不擅自升级项目。

## 推荐项目组织方式

默认由 Asgard 宿主加载内建插件，starter / host 承载启动和调试。快速验证可用单项目，保留已有分离结构。插件按 `Controllers / Mapper / Models / Domains / Services / Infrastructure` 分层，业务模块在层内分组。控制器薄，服务显式，仓储负责数据访问。

## 能力矩阵（谁负责什么）

| 能力 | 默认责任方 | 关键结论 |
|------|------------|----------|
| 启动入口 `Program.cs` | starter / host 项目 | 默认承载 `PluginWebAppDefaults.RunAsync<TPlugin>()` 或 `YggdrasilHost.CreateBuilder(...)` |
| 插件入口类 `PluginBase` | 插件主体项目 | 负责插件元数据、服务装配与生命周期 |
| `plugin.yaml` | 插件主体项目 | 插件清单与插件级元数据 |
| `app.yaml` | starter / host 项目 | 运行配置入口；也可由插件项目输出资源承载，但应明确由启动方加载 |
| 认证主体构建（host.auth / 插件自定义） | 宿主 `host.auth` 或插件/外部方案 | `host.auth.enabled: true` 时宿主管默认 JWT；`false` 时可由插件/外部方案接管 |
| 身份快照建立（UseAsgardTenant + IdentityContext） | Asgard 上下文与租户中间件链路 | 业务统一从 `AsgardContext.IdentityContext` 读取身份，不建议自行解析 claim |
| 授权执行（UseAuthorization + AsgardAuth policy） | Asgard 授权策略 + ASP.NET Core 授权中间件 | `AsgardAuth` policy 由框架注册，Yggdrasil 默认链路统一执行 `UseAuthorization()` |

## 按问题选择专项 skill

- 宿主项目与启动编排：使用 `$asgard-host-project`。
- 项目结构、基础文件、目录分层：使用 `$asgard-plugin-structure`。
- 配置体系、`app.yaml`、`plugin.yaml`、`ConfigPath`：使用 `$asgard-configuration`。
- `host.staticFiles`、`host.auth`、`host.openApi`、限流、健康检查：使用 `$asgard-host-features`。
- Web 登录流、OIDC / PKCE、IDP 对接、token 契约与前后端认证协作：使用 `$identity-integration`。
- 管理后台前端、Heimdall 风格页面、TsGen 客户端消费、Umi/Ant Design Pro 页面调用链：使用 `$asgard-admin-frontend`。
- Web API、控制器、统一响应：使用 `$asgard-api-development`。
- `AsgardAuth`、授权 DSL、`token_type` / 角色 / 权限 / metadata 授权：使用 `$asgard-auth-authorization`。
- 插件实现、插件约定、内建插件与外部插件：使用 `$asgard-plugin-development`。
- 宿主钩子、插件阶段、状态机：使用 `$asgard-plugin-lifecycle`。
- `AbsAsgardContext` 与公共能力获取：使用 `$asgard-context-usage`。
- 请求追踪、运行时链路说明、`AsgardContext.Trace`：使用 `$asgard-tracing-observability`。
- `AbsAsgardUserInfo`、`IAsgardIdentityContext`、IDP claim 设计、测试身份构造：使用 `$asgard-identity-userinfo`。
- 基类、响应模型、字段语义、什么时候继承：使用 `$asgard-base-types`。
- 仓储扫描、服务注册、约定装配：使用 `$asgard-repository-service-registration`。
- 缓存、分布式锁、数据库、消息、作业、安全：分别使用 `$asgard-cache`、`$asgard-distributed-lock`、`$asgard-database`、`$asgard-messaging`、`$asgard-job-scheduling`、`$asgard-security`。

- Heimdall 微服务身份与撤销同步：使用 `$heimdall-service-integration`。
- Heimdall 应用域权限与 Tenant 绑定：使用 `$heimdall-application-rbac`。
- Heimdall MCP 管理能力：使用 `$heimdall-mcp-management`。
- .NET 单元测试与 xUnit v3：使用 `$dotnet-unit-testing`。

## 核对实现

优先从 `AbsAsgardContext` 获取能力，需要底层控制时再注入具体接口。代码遵循 `$asgard-dotnet-11-csharp-15`。核实实际装配状态。

- 不要假设所有模块都已启用；通过 `Status` 判断装配；未配置的能力也会返回可读取配置和最近异常的对象。

## 源码锚点

完整源码拷贝请参考 `references/` 目录：

- `ServiceCollectionExtensions.cs` - `AddAsgardAspNetCore()` 与 `AsgardAuth` policy 注册
- `YggdrasilHostBuilder.Services.cs` - `host.auth.enabled` 与默认 JWT 服务注册
- `YggdrasilHostBuilder.Configurator.cs` - 默认中间件顺序与 `UseAuthorization()`
- `AsgardAuthAttributes.cs` - 授权特性与策略绑定
- `AuthOptions.cs` - 认证配置语义
- `YggdrasilHostBuilder.OpenApi.cs` - 注册 OpenAPI transformer 与映射 Scalar
