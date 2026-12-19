"""Compile the supported Asgard 9 template variants against a local candidate feed."""
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.sax.saxutils import quoteattr
import argparse
import os
import subprocess


SKILLS = Path(__file__).resolve().parents[1] / "skills"


def render(skill, template, **values):
    text = (SKILLS / f"asgard-{skill}/templates/{template}.cs.template").read_text(encoding="utf-8-sig")
    for key, value in values.items():
        text = text.replace("{" + key + "}", value)
    return text


def write_sources(root):
    def save(name, text):
        (root / (name + ".cs")).write_text(text, encoding="utf-8")

    save("GlobalUsings", """global using Asgard.Abstractions.Caching;
global using Asgard.Abstractions.Data;
global using Asgard.Abstractions.Plugin;
global using Asgard.Abstractions.SystemConfig;
global using Asgard.Core.Plugin;
global using Microsoft.Extensions.DependencyInjection;
global using Microsoft.Extensions.Logging;
""")
    for name in ("IInvoiceRepository", "IBillRepository", "IInvoiceService", "IMyService"):
        save(name, f"public interface {name} {{ }}")
    for name in ("Invoice", "Bill"):
        save(name, f"public class {name} {{ public string Id {{ get; set; }} = string.Empty; }}")
    save("MyService", "public sealed class MyService : IMyService { }")
    save("DemoConfig", "public sealed class DemoConfig : ISystemConfig { public void Validate() { } }")
    registration = "repository-service-registration"
    for skill, template, entity in [(registration, "Repository", "Invoice"),
                                    ("database", "RepositoryInheritance", "Bill")]:
        save(entity + "Repository", render(skill, template, Namespace="Demo", EntityName=entity, KeyType="string"))
    save("InvoiceService", render(registration, "Service", Namespace="Demo", ServiceName="Invoice",
                                  RepositoryName="Invoice", repositoryNameCamel="invoices"))
    for variant in ("Config", "Jobs"):
        save(variant + "Plugin", render("plugin-development", "Plugin-With" + variant,
             PluginNamespace="Demo", PluginSummary="示例插件", PluginClassName=variant + "Plugin",
             PluginId=variant.lower(), PluginDisplayName=variant, PluginVersionMajor="1",
             PluginVersionMinor="0", PluginVersionPatch="0", PluginDescription="示例",
             PluginConfigClassName="DemoConfig"))
    save("LifecyclePlugin", render("plugin-lifecycle", "PhaseChecklist", Summary="示例",
                                   PluginName="LifecyclePlugin", PluginId="lifecycle"))
    hook = render("configuration", "RegisterPluginConfiguration", ConfigName="DemoConfig",
                  AdditionalRegistration="_ = config;")
    save("SamplePlugin", "public abstract class SamplePlugin : PluginBase {\n" + hook + "}\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feed", type=Path)
    args = parser.parse_args()
    feed = args.feed.resolve(strict=True)
    with TemporaryDirectory(prefix="asgard-templates-") as temp:
        root = Path(temp)
        (root / "NuGet.Config").write_text(f"""<configuration>
  <packageSources><clear /><add key="candidate" value={quoteattr(str(feed))} />
    <add key="public" value="https://api.nuget.org/v3/index.json" /></packageSources>
  <packageSourceMapping>
    <packageSource key="candidate"><package pattern="Asgard.*" /></packageSource>
    <packageSource key="public"><package pattern="*" /></packageSource>
  </packageSourceMapping>
</configuration>""", encoding="utf-8")
        (root / "Templates.csproj").write_text("""<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup><TargetFramework>net11.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable><TreatWarningsAsErrors>true</TreatWarningsAsErrors></PropertyGroup>
  <ItemGroup><PackageReference Include="Asgard.PluginSdk" Version="9.0.0" /></ItemGroup>
</Project>""", encoding="utf-8")
        write_sources(root)
        subprocess.run(["dotnet", "build", "-c", "Release"], cwd=root, check=True,
                       env=dict(os.environ, NUGET_PACKAGES=str(root / "packages")))


if __name__ == "__main__":
    main()
