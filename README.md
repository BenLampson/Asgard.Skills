# Asgard Skills

Asgard 框架的 AI 技能仓库。

## 概述

这个仓库专门存放 Asgard 框架开发相关的 AI 技能定义，用于：

- 为 AI 编码助手提供框架特定的技能支持
- 标准化 Asgard 框架各模块的开发规范
- 集中管理和版本控制技能定义文件
- 方便在不同开发环境间同步技能配置

## Asgard 9.0.0 开发基线

运行 `python -X utf8 scripts/validate_skills.py` 检查技能和链接。执行 `python -X utf8 scripts/verify_asgard9_templates.py <本地候选包目录>` 编译配置、入口、生命周期、服务与仓储模板。该脚本只检查编译，宿主装配和事务由框架的 `src/eng/verify-orders.ps1` 另行验证。

本版对应 [Asgard 9.0.0](https://github.com/BenLampson/Asgard/tree/v9.0.0)。8.x 项目请使用 [8.2.2 版 Skills](https://github.com/BenLampson/Asgard.Skills/tree/v8.2.2)。升级时先读 [迁移与包核对](skills/asgard-dotnet-11-csharp-15/references/nuget.md)。业务接入从服务接口、模型和相邻测试开始，遇到注册冲突再看 [注册规则](skills/asgard-repository-service-registration/SKILL.md)。

Asgard 开发统一使用 .NET 11 / C# 15。starter 和插件都以 `net11.0` 为目标；通过 `host.openApi` 开启 [OpenAPI + Scalar](skills/asgard-host-features/references/openapi-scalar.md)。编码入口是 `$asgard-dotnet-11-csharp-15`，更新技能后可重新运行下方安装脚本。旧应用见 [升级指引](skills/asgard-host-features/references/openapi-scalar.md#迁移到-asgard-8x)。

Asgard 8.2 起，宿主可为多个 JWT 签发方分别登记受众和身份租户。使用原有模板的项目可沿用配置。[多签发方配置与迁移](skills/asgard-host-features/references/jwt-trusted-issuers.md)

## 技能结构

每个技能通常包含：

- `SKILL.md` - 技能描述和使用说明
- `agents/` - AI 代理配置文件
- `references/` - 从主仓库同步的关键源码参考
- `templates/` - 推荐代码模板或落地片段
- 其他相关资源文件

## 使用方式

`skills/` 是维护与分发目录，放在主项目子目录中不会自动成为 Codex 可用技能。需安装到当前环境的技能发现目录，或通过插件分发。

Windows 本机安装（默认链接到 `~/.agents/skills`，不复制文件，仓库更新即时反映）：

```powershell
./scripts/install-skills.ps1
```

已使用 `~/.codex/skills` 的环境可显式指定现有目录，避免安装两份同名技能：

```powershell
./scripts/install-skills.ps1 -Destination "$env:USERPROFILE/.codex/skills"
```

团队按项目使用时，可指定项目的 `.agents/skills` 目录。安装脚本会补齐全部技能，并拒绝覆盖其他来源的同名目录。安装后检查可用技能列表；更新没有出现时重启 Codex。

提交前校验（需要 Python 和 PyYAML）：

```powershell
python -X utf8 scripts/validate_skills.py
```

description 的仓库维护上限为 180 字符，触发条件和边界前置。这个上限是本仓库约定，不是平台限制。长示例保存在 references，入口写明读取场景；静态校验通过不代表自动触发率已经验证。

业务统一使用 `AbsAsgardContext`。通过 `ctx.GetFeatures()` 检查规范入口。Redis 能力集中在 `ctx.Redis`，日志、强类型配置和数据库分别使用 `ctx.Log`、`ctx.Config` 与 `ctx.Database`。宿主有默认装配的工具，可选模块亦有非空关闭对象。见 [全部入口、默认状态和旧属性迁移](skills/asgard-context-usage/references/context-feature-matrix.md)。

在 Yggdrasil 中，主 YAML 的显式值优先于环境 YAML、进程环境变量和命令行参数。见 [配置优先级](skills/asgard-configuration/SKILL.md#配置加载优先级)。

当前需要重点遵守的一条 API 硬规则是：

- 所有 Asgard Controller 都必须继承 `BaseController`
- 分层职责固定为：`Controller -> Service -> Repository -> Entity`
- 输出职责固定为：`Service` 产出 DTO，`Controller` 把 DTO 转成 VO 后，再统一包装成 `Response<T>`、`Response<object>`、`PageResponse<T>` 或 `CursorResponse<T>`
- 不允许 Controller 直接返回未包装的 DTO / VO / 集合 / 基元 / 匿名对象

当前还需要重点遵守的一条身份硬规则是：

- Asgard 的统一用户信息模型必须建立在 `AbsAsgardUserInfo` 之上
- IDP、认证测试、授权链路都必须复用同一套标准 claims 契约
- 不允许在不同项目、不同插件、不同测试里各自发明“用户信息 JSON”或随意命名 claims

Heimdall 多账号接入、刷新与退出使用 `identity-integration`，前端实现同时使用 `asgard-admin-frontend`：

- [官方 SDK 怎么用](skills/identity-integration/references/heimdall-sdk.md)：包选择与发布状态、浏览器初始化/回调/刷新/两种退出、C# 命名凭据与目录、Node 服务与 MCP 认证头；新接入优先复用 SDK

- [5.5.2 会话契约](skills/identity-integration/references/heimdall-multi-account.md)：标准账号选择、固定身份刷新、本应用退出与指定 OP sid 统一退出；没有独立多账号启用开关
- [前端会话并发](skills/asgard-admin-frontend/references/oidc-session-safety.md)：候选验证后提交、旧回调/刷新/401 防护、多标签页与页面恢复
- 第三方 RP 读取标准 UserInfo，不调用 Heimdall Console 的管理会话接口；后通道与离线 AT 失效策略分别设计

线上 TraceId 排查使用 `asgard-tracing-observability` 的 [链路定位流程](skills/asgard-tracing-observability/references/incident-triage.md)。列表后单实体读取故障同时核对 `asgard-database` 的 [查询快照边界](skills/asgard-database/references/shared-entity-cache-tenant-scopes.md#列表与单实体读取的边界)，不得用放宽租户保护或删除合法数据消除错误。

具体生产环境的部署清单由独立发布技能维护；本仓库的开发技能不携带服务器凭据或私有机器路径。

Heimdall 与微服务集成时，使用 `heimdall-service-integration`：

- BackendService 目录读取必须同时限制 Audience、`token_type`、Scope 和 Token 租户
- `TenantUser.Id` 必须与 JWT `sub`、Webhook `subject_id` 和目录 `tenant_user_id` 保持一致
- 停用与删除通过事务 Outbox 投递身份失效事件，下游使用短 Token、撤销水位、短缓存和对账 Fail Closed

Heimdall 应用权限与 Tenant 绑定设计、实现和 review 时，使用 `heimdall-application-rbac`：

- 固化 Application Manifest、权限模板、TenantApplication 和 SystemUser Application Grant 的关系
- 区分全局平台权限与应用范围管理权限，应用管理员只能访问授权应用与 Tenant
- 约束 Manifest/授权版本 Claim、停用而非解绑、稳定唯一键与软删除恢复
- 同时覆盖完整版 Heimdall 和 mini JWT issuer 的应用 Claim 合约边界

Heimdall MCP 管理能力开发、集成和 review 时，使用 `heimdall-mcp-management`：

- 覆盖 `/mcp` Streamable HTTP、OAuth Bearer 与 AK/SK 双认证
- 约束平台/租户工具、Resources、Prompts、Tasks 和二阶段写确认
- 约束凭据工具/权限/CIDR/有效期/速率/并发策略、租户边界和安全审计
- 强制薄封装已有 Service，禁止在 MCP 中复制业务逻辑
- [接入新增租户用户工具](skills/heimdall-mcp-management/references/mcp-contract.md#新增租户用户)：平台与租户工具选择、显式工具白名单和确认请求示例

当前还需要重点了解的一条工具约定是：

- TypeScript 客户端方案由项目自行选择；`Asgard.TsGen` 是可选的官方生成方案
- 只有项目选择 TsGen 且 Controller 标记了 `[AsgardTsGen]` 时，控制器才会进入生成结果
- 默认输出目录就是命令执行时的当前目录
- 生成器会重建 `common/`、`controller/`、`models/` 这类纯生成目录，因此这些目录不应手写自定义代码

当前还需要重点使用的一条复查约定是：

- Asgard 后端代码在生成后、修改后、提交前，优先使用 `asgard-backend-guard` 做一次复查
- 该 skill 专门检查后端硬规则、分层边界、统一响应、租户与审计字段、乐观锁更新等高频踩坑点
- 遇到 `UpdateAsync(string id, XxxDto dto, ...)`、`dto.ToEntity()`、`Version`、`TenantId` 等线索时，应主动启用该 skill 做风险排查

Asgard Redis 分布式锁的配置、注册、自动续租和安全使用统一使用 `asgard-distributed-lock`：

- Yggdrasil 在 `caching.enabled` 为 `true` 时自动装配 `ctx.Redis.Locks`
- `distributedLock` 配置节可省略，且没有独立启用开关
- 长时间任务必须监听 `IDistributedLockHandle.LockLostToken`
- 释放与续租必须保持 owner token 原子校验语义

## 仓库边界

`Asgard Skills` 作为独立维护的 Git 仓库存在，日常可按 Asgard 主项目的子模块 / 子仓库方式接入。

- 技能内容的版本状态、提交与历史，应优先在当前目录对应的 Git 仓库内查看
- 上层 Asgard 仓库看到的目录状态，不代表 `Asgard Skills` 内部文件没有被单独版本控制
- 修改技能定义时，应明确这是在维护 `Asgard Skills` 自身，而不是直接修改 Asgard 主仓库普通目录

如果需要查看本仓库状态，请在 `src/Asgard Skills` 目录内执行 Git 命令。

## 许可证

MIT
