# Asgard 9.0.0 的包引用与版本核对

## 从 8.x 升级

先检查各项目实际使用的 `Directory.Packages.props` 和 `PackageReference`。只升级项目已经引用的 Asgard 包，保持宿主、插件和分析器版本一致。升级后重新编译所有插件。9.0 不加载依赖旧版框架的外部插件。

- 先用 [业务契约规则](../../asgard-repository-service-registration/SKILL.md) 核对注入。删除插件内旧约定扫描，配置改用 `context.RegisterPluginConfiguration<TConfig>()`。
- 替换 [六个 Context 属性](../../asgard-context-usage/references/context-feature-matrix.md)，仓储基类统一四参。事务内两次写入须使用同一工作单元。
- 删除 `plugin.enableHotReload`、`plugin.loadTimeoutSeconds`、`plugin.plugins[].autoScanRepositories`、`distributedLock.enabled`。Web 变更重启生效。按同一批次回退宿主、插件和配置。

采用集中包管理时，将所需条目合并到现有 `Directory.Packages.props`。下面的例子对应插件和 starter 分开的项目。

```xml
<Project>
  <PropertyGroup>
    <ManagePackageVersionsCentrally>true</ManagePackageVersionsCentrally>
  </PropertyGroup>
  <ItemGroup>
    <PackageVersion Include="Asgard.Analyzers" Version="9.0.0" />
    <PackageVersion Include="Asgard.PluginSdk" Version="9.0.0" />
    <PackageVersion Include="Asgard.Yggdrasil.AspNetCore" Version="9.0.0" />
  </ItemGroup>
</Project>
```

插件引用 `Asgard.Analyzers` 和 `Asgard.PluginSdk`，starter 引用 `Asgard.Yggdrasil.AspNetCore`。集中管理时，项目内的 `PackageReference` 省略版本。未使用集中管理的应用可直接更新各项目引用的版本。

## 检查应用自己的版本约束

以对应源码分支的 `src/Directory.Packages.props` 为准。仅在应用直接引用、锁定或覆盖这些包时核对。通常由 NuGet 自动还原传递依赖即可。

| 涉及的功能 | 需要核对的版本 |
| --- | --- |
| 日志 | `Serilog.Sinks.File` 8.0.0、`Serilog.Sinks.Console` 6.1.2 和 `Serilog.Extensions.Logging` 11.0.1 都要求 `Serilog` 至少为 4.4.2。升级后检查文件写入、滚动和保留数量。 |
| 宿主 | `Asgard.Yggdrasil.AspNetCore` 直接要求 `Microsoft.Bcl.Cryptography` 至少为 11.0.1。检查应用是否仍固定在 10.0.2。 |
| HTTP 与接口文档 | `Microsoft.Extensions.Http.Resilience` 11.1.0、`Microsoft.AspNetCore.OpenApi` 11.0.1、`Scalar.AspNetCore` 3.6.0。 |
| 缓存、作业与配置 | `StackExchange.Redis` 3.6.0、`Quartz` 4.10.0、`YamlDotNet` 18.1.1。 |

在应用目录执行 `dotnet restore`。遇到 NU1605 时，用 `dotnet nuget why <项目路径> <包名>` 找到两条依赖路径，检查直接引用和版本覆盖。删除多余的直接引用或将其调整到兼容版本，保留项目的警告和审计设置。

用 `dotnet package list --project <项目路径> --include-transitive` 核对最终版本，再编译 starter 并运行应用测试。测试依赖见 [测试项目示例](testing.md#test-project-setup)。

排查部署版本时，检查应用的 `.deps.json` 中是否包含 `Asgard.Core/9.0.0`。9.x 的框架程序集版本固定为 `9.0.0.0`，补丁版本核对包版本与信息版本。
