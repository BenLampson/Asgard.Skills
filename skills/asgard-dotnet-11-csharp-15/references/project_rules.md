# 项目文件与验收

使用 UTF-8 和 CRLF，禁用编码猜测。公共命名空间统一使用 Global Usings，空参数使用 `ArgumentNullException.ThrowIfNull(...)`。

Asgard 运行库、宿主、插件和测试使用 C# 15，并遵循本 skill 的命名、注释和文件规范。框架自带的 Roslyn 分析器是编译器组件，构建时保留自身的 `netstandard2.0` / C# 14 设置；该设置与应用项目无关。

构建变更项目并验证相关行为，修复新增诊断。按分析器检查非测试源码顶层声明注释覆盖率（≥ 80%，豁免以实际版本为准），维护准确的中文说明。

## Asgard 默认更新策略

- 继承 `AbsAsgardBaseEntity`、`AbsAsgardTenantEntity`、`AbsAsgardTenantUserDataEntity`，含 `Version` 或标注 `[Column(IsVersion = true)]` 的实体按乐观锁处理。
- Create 可用 `dto.ToEntity()`。Update 包括 `UpdateAsync(string id, XxxDto dto, ...)` 应读取数据库当前实体，使用其版本，只修改允许字段，禁止从 DTO 重建后直接更新。
- 优先调用实体的 `Update(...)`、`Enable()`、`Disable()`。缺少行为方法时显式赋值，按约定调用 `MarkAsUpdated()`。
- DTO 不控制 `Version`、`CreateTime`、`CreateBy`、`Deleted`、`TenantId` 或 `ClientId`。共享缓存补丁不允许常规归属变更，迁移所有权需单独设计授权、事务及缓存失效。
