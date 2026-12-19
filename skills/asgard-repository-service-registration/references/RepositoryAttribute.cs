namespace Asgard.Abstractions.Data;

/// <summary>将仓储的唯一业务契约注册为作用域服务，默认匹配同名加 I 前缀的接口。</summary>
[AttributeUsage(AttributeTargets.Class, AllowMultiple = false, Inherited = false)]
public sealed class RepositoryAttribute : Attribute
{
    /// <summary>按名称匹配契约。</summary>
    public RepositoryAttribute() { }

    /// <summary>为名称不同的实现选择一个明确的接口。</summary>
    public RepositoryAttribute(Type contract)
    {
        ArgumentNullException.ThrowIfNull(contract);
        Contract = contract;
    }

    /// <summary>显式选择的契约，未指定时按名称解析。</summary>
    public Type? Contract { get; }

    /// <summary>所属插件的入口类型。同程序集包含多个插件时必须指定。</summary>
    public Type? Plugin { get; set; }
}
