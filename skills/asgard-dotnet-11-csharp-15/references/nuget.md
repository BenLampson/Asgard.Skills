# Asgard 8.2.2 的包引用与版本核对

## 从 8.2.x 升级

先检查各项目实际使用的 `Directory.Packages.props` 和 `PackageReference`。只升级项目已经引用的 Asgard 包，保持宿主、插件和分析器版本一致。8.2.2 沿用 8.2 的 API 和 YAML 配置。

采用集中包管理时，将所需条目合并到现有 `Directory.Packages.props`。下面的例子对应插件和 starter 分开的项目。

```xml
<Project>
  <PropertyGroup>
    <ManagePackageVersionsCentrally>true</ManagePackageVersionsCentrally>
  </PropertyGroup>
  <ItemGroup>
    <PackageVersion Include="Asgard.Analyzers" Version="8.2.2" />
    <PackageVersion Include="Asgard.PluginSdk" Version="8.2.2" />
    <PackageVersion Include="Asgard.Yggdrasil.AspNetCore" Version="8.2.2" />
  </ItemGroup>
</Project>
```

插件引用 `Asgard.Analyzers` 和 `Asgard.PluginSdk`，starter 引用 `Asgard.Yggdrasil.AspNetCore`。集中管理时，项目内的 `PackageReference` 省略版本。未使用集中管理的应用可直接更新各项目引用的版本。

## 检查应用自己的版本约束

以下是 [Asgard 8.2.2 的包版本](https://github.com/BenLampson/Asgard/blob/v8.2.2/src/Directory.Packages.props)。仅在应用直接引用、锁定或覆盖这些包时核对。通常由 NuGet 自动还原传递依赖即可。

| 涉及的功能 | 需要核对的版本 |
| --- | --- |
| 日志 | `Serilog.Sinks.File` 8.0.0、`Serilog.Sinks.Console` 6.1.2 和 `Serilog.Extensions.Logging` 11.0.1 都要求 `Serilog` 至少为 4.4.2。升级后检查文件写入、滚动和保留数量。 |
| 宿主 | `Asgard.Yggdrasil.AspNetCore` 直接要求 `Microsoft.Bcl.Cryptography` 至少为 11.0.1。检查应用是否仍固定在 10.0.2。 |
| HTTP 与接口文档 | `Microsoft.Extensions.Http.Resilience` 11.1.0、`Microsoft.AspNetCore.OpenApi` 11.0.1、`Scalar.AspNetCore` 3.5.0。 |
| 缓存、作业与配置 | `StackExchange.Redis` 3.5.0、`Quartz` 4.10.0、`YamlDotNet` 18.1.1。 |

在应用目录执行 `dotnet restore`。遇到 NU1605 时，用 `dotnet nuget why <项目路径> <包名>` 找到两条依赖路径，检查直接引用和版本覆盖。删除多余的直接引用或将其调整到兼容版本，保留项目的警告和审计设置。

用 `dotnet package list --project <项目路径> --include-transitive` 核对最终版本，再编译 starter 并运行应用测试。测试依赖见 [测试项目示例](testing.md#test-project-setup)。

排查部署版本时，检查应用的 `.deps.json` 中是否包含 `Asgard.Core/8.2.2`。框架的 [构建设置](https://github.com/BenLampson/Asgard/blob/v8.2.2/src/Directory.Build.props) 关闭了 `GenerateAssemblyInfo`，`Asgard.Core` 在 8.2.1 和 8.2.2 中的 `AssemblyVersion` 均为 `0.0.0.0`，单靠反射无法区分这两个包版本。
