---
name: dotnet-10-csharp-14
description: "开发非 Asgard 的 .NET 10/C# 14 应用，参考 Minimal API、DI、弹性、Channels 和测试。Asgard 编码规范必须使用 asgard-dotnet-11-csharp-15。"
---

# .NET 10 & C# 14 Best Practices

适用于非 Asgard 的 .NET 10 / C# 14 项目。Asgard 代码与项目结构分别查阅 `$asgard-dotnet-11-csharp-15` 和 `$asgard-plugin-structure`。以下 Web 示例适用于 Minimal API。

## 交付与验收

遵循目标项目的 SDK、接口契约和依赖。构建并运行受影响的测试。API 验证成功与失败响应，配置变更验证绑定和无效输入，后台任务验证取消与资源释放。

## 实现选择

- 扩展块、`field` 和空条件赋值按可读性与兼容性选用。Minimal API 需要显式响应类型和元数据时用 `TypedResults`。
- 可预期的业务失败遵循项目的结果类型，异常按现有中间件处理。检查错误响应与 Problem Details 契约。
- 固定配置用 `IOptions<T>`，每个作用域取快照用 `IOptionsSnapshot<T>`，动态监听用 `IOptionsMonitor<T>`。启动必需项使用 `ValidateOnStart()`。
- Channel 按积压上限与丢失容忍度选择。需要背压时使用有界等待，仅在允许丢失时丢弃，使用无界队列需确认内存风险可控。
- 复用 HTTP 客户端。选择重试策略前核对操作是否允许重复执行。异步链路使用 await，单例通过作用域获取短生命周期服务。
- 时间戳按契约记录 UTC，业务当地时间明确时区。

**Official docs:** [.NET 10](https://learn.microsoft.com/en-us/dotnet/core/whats-new/dotnet-10/overview) | [C# 14](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new/csharp-14) | [ASP.NET Core 10](https://learn.microsoft.com/en-us/aspnet/core/release-notes/aspnetcore-10.0)

## Detail Files

| File | Topics |
|------|--------|
| [csharp-14.md](csharp-14.md) | Extension blocks, `field` keyword, null-conditional assignment |
| [minimal-apis.md](minimal-apis.md) | Validation, TypedResults, filters, modular monolith, vertical slices |
| [security.md](security.md) | JWT auth, CORS, rate limiting, OpenAPI security, middleware order |
| [infrastructure.md](infrastructure.md) | Options, resilience, channels, health checks, caching, Serilog, EF Core, keyed services |
| [testing.md](testing.md) | WebApplicationFactory, integration tests, auth testing |
| [anti-patterns.md](anti-patterns.md) | HttpClient, DI captive, blocking async, N+1 queries |
| [libraries.md](libraries.md) | MediatR, FluentValidation, Mapster, ErrorOr, Polly, Aspire |
