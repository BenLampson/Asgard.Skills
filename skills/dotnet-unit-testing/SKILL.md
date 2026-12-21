---
name: dotnet-unit-testing
description: "编写、修改、审查或迁移 .NET/C# 单元测试及测试项目。新建和更新测试使用 xUnit v3，覆盖 fixtures、断言、mock 和测试命令。"
---

# .NET Unit Testing

## Delivery

Use xUnit v3 for new and updated tests. For an existing xUnit 2.x test project migrate the affected project unless a no-migration patch was requested. Keep shared package versions consistent across affected projects. Match the repository's target framework, nullable settings and central package management.

## Test project

Reference production via `ProjectReference`. Keep test packages private to the test project, set `IsPackable` to false and ensure the existing solution and CI discover it. For VSTest use `xunit.v3`, a compatible `xunit.runner.visualstudio` (3.x or later) and `Microsoft.NET.Test.Sdk`. During migration replace `xunit`, preserve the existing runner contract and resolve API or discovery errors.

## Behavior and evidence

- Use `[Fact]` for a single case and `[Theory]` with inline, member or class data for a matrix. Group related assertions around one observable behavior. Use async Task for asynchronous cases.
- Keep tests order independent. Isolate time, network, filesystem and database access. Prefer real domain objects and simple fakes for boundaries. Reuse local assertion and mock libraries.
- Restore after dependency changes. Run the relevant project, solution or CI test command. Verify discovery, executed cases, failures and skips. A regression test should distinguish the broken behavior from the fix. Report the command and observed result.
