# Asgard Skills 仓库维护

用 `$skill-creator` 维护技能。description 简述用途与边界，正文保留决策依据，长示例按场景链接到 references。

- 开发规范、示例和模板统一面向 Asgard 9.0、.NET 11 和 C# 15。旧版本注明适用范围，迁移示例使用当前的公共入口。
- C# 规则以 `asgard-dotnet-11-csharp-15` 为准。改公共接口时同步调用它的技能、参考文件和模板。
- 提交前运行 `python -X utf8 scripts/validate_skills.py`。改动可执行模板时编译生成代码，安装时保留其他来源的技能。
