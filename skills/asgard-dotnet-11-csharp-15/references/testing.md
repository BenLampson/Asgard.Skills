# Testing Web APIs

## WebApplicationFactory Setup

```csharp
public class ApiTests : IClassFixture<WebApplicationFactory<Program>>
{
    private readonly HttpClient _client;
    private readonly WebApplicationFactory<Program> _factory;

    public ApiTests(WebApplicationFactory<Program> factory)
    {
        _factory = factory;
        _client = factory.WithWebHostBuilder(builder =>
        {
            builder.ConfigureServices(services =>
            {
                // Replace real services with mocks
                services.AddScoped<IUserService, MockUserService>();

                // Replace database
                services.RemoveAll<DbContextOptions<AppDbContext>>();
                services.AddDbContext<AppDbContext>(options =>
                    options.UseInMemoryDatabase("TestDb"));
            });

            builder.ConfigureTestServices(services =>
            {
                // Configure test-specific services
            });
        }).CreateClient();
    }

    [Fact]
    public async Task CreateUser_ReturnsCreated()
    {
        var request = new { Email = "test@example.com", Name = "Test" };

        var response = await _client.PostAsJsonAsync("/api/users", request);

        response.StatusCode.Should().Be(HttpStatusCode.Created);
        var user = await response.Content.ReadFromJsonAsync<UserResponse>();
        user!.Email.Should().Be("test@example.com");
    }

    [Fact]
    public async Task CreateUser_InvalidEmail_Returns400()
    {
        var request = new { Email = "", Name = "Test" };

        var response = await _client.PostAsJsonAsync("/api/users", request);

        response.StatusCode.Should().Be(HttpStatusCode.BadRequest);
        var problem = await response.Content.ReadFromJsonAsync<ValidationProblemDetails>();
        problem!.Errors.Should().ContainKey("Email");
    }
}
```

## Testing with Authentication

```csharp
public class AuthenticatedApiTests : IClassFixture<WebApplicationFactory<Program>>
{
    private readonly WebApplicationFactory<Program> _factory;

    public AuthenticatedApiTests(WebApplicationFactory<Program> factory)
    {
        _factory = factory.WithWebHostBuilder(builder =>
        {
            builder.ConfigureTestServices(services =>
            {
                // Replace auth with test scheme
                services.AddAuthentication("Test")
                    .AddScheme<AuthenticationSchemeOptions, TestAuthHandler>("Test", null);
            });
        });
    }

    private HttpClient CreateAuthenticatedClient(string userId, params string[] roles)
    {
        return _factory.CreateClient();
        // TestAuthHandler reads claims from custom header
    }

    [Fact]
    public async Task AdminEndpoint_WithAdminRole_ReturnsOk()
    {
        var client = CreateAuthenticatedClient("user-1", "Admin");
        client.DefaultRequestHeaders.Add("X-Test-UserId", "user-1");
        client.DefaultRequestHeaders.Add("X-Test-Roles", "Admin");

        var response = await client.GetAsync("/api/admin/settings");

        response.StatusCode.Should().Be(HttpStatusCode.OK);
    }

    [Fact]
    public async Task AdminEndpoint_WithoutRole_Returns403()
    {
        var client = CreateAuthenticatedClient("user-1");
        client.DefaultRequestHeaders.Add("X-Test-UserId", "user-1");

        var response = await client.GetAsync("/api/admin/settings");

        response.StatusCode.Should().Be(HttpStatusCode.Forbidden);
    }
}

// Test auth handler
public class TestAuthHandler : AuthenticationHandler<AuthenticationSchemeOptions>
{
    public TestAuthHandler(
        IOptionsMonitor<AuthenticationSchemeOptions> options,
        ILoggerFactory logger,
        UrlEncoder encoder)
        : base(options, logger, encoder) { }

    protected override Task<AuthenticateResult> HandleAuthenticateAsync()
    {
        var userId = Request.Headers["X-Test-UserId"].FirstOrDefault();
        if (string.IsNullOrEmpty(userId))
            return Task.FromResult(AuthenticateResult.NoResult());

        var tenantId = Request.Headers["X-Test-TenantId"].FirstOrDefault();
        var roles = Request.Headers["X-Test-Roles"].FirstOrDefault()?.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries) ?? [];
        var permissions = Request.Headers["X-Test-Permissions"].FirstOrDefault()?.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries) ?? [];

        var userInfo = new DefaultAsgardUserInfo
        {
            Sub = userId,
            UserId = userId,
            TenantId = tenantId,
            Roles = [.. roles],
            Permissions = [.. permissions],
            Scope = ["api"]
        };

        var claims = userInfo.ToClaims().ToList();
        claims.Add(new Claim("name", Request.Headers["X-Test-Name"].FirstOrDefault() ?? userId));

        var identity = new ClaimsIdentity(claims, "Test");
        var principal = new ClaimsPrincipal(identity);
        var ticket = new AuthenticationTicket(principal, "Test");

        return Task.FromResult(AuthenticateResult.Success(ticket));
    }
}
```

在 Asgard 中，认证测试优先复用 `DefaultAsgardUserInfo` + `ToClaims()` 来构造标准 claims，避免测试环境和生产环境的身份结构漂移。

## Testing Database Operations

```csharp
public class DatabaseTests : IClassFixture<WebApplicationFactory<Program>>, IAsyncLifetime
{
    private readonly WebApplicationFactory<Program> _factory;
    private AsyncServiceScope _scope;
    private AppDbContext _db = null!;

    public DatabaseTests(WebApplicationFactory<Program> factory)
    {
        _factory = factory.WithWebHostBuilder(builder =>
        {
            builder.ConfigureServices(services =>
            {
                services.RemoveAll<DbContextOptions<AppDbContext>>();
                services.AddDbContext<AppDbContext>(options =>
                    options.UseInMemoryDatabase($"TestDb-{Guid.NewGuid()}"));
            });
        });
    }

    public async ValueTask InitializeAsync()
    {
        _scope = _factory.Services.CreateAsyncScope();
        _db = _scope.ServiceProvider.GetRequiredService<AppDbContext>();
        await _db.Database.EnsureCreatedAsync();
    }

    public async ValueTask DisposeAsync()
    {
        await _db.Database.EnsureDeletedAsync();
        await _scope.DisposeAsync();
    }

    [Fact]
    public async Task GetUser_ExistingUser_ReturnsUser()
    {
        // Arrange
        var user = new User { Email = "test@example.com", Name = "Test" };
        _db.Users.Add(user);
        await _db.SaveChangesAsync();

        var client = _factory.CreateClient();

        // Act
        var response = await client.GetAsync($"/api/users/{user.Id}");

        // Assert
        response.StatusCode.Should().Be(HttpStatusCode.OK);
        var result = await response.Content.ReadFromJsonAsync<UserResponse>();
        result!.Email.Should().Be("test@example.com");
    }
}
```

## Testing Endpoint Filters

```csharp
[Fact]
public async Task ValidationFilter_InvalidRequest_Returns422()
{
    var client = _factory.CreateClient();

    var invalidOrder = new { CustomerId = 0, Items = Array.Empty<object>() };

    var response = await client.PostAsJsonAsync("/api/orders", invalidOrder);

    response.StatusCode.Should().Be(HttpStatusCode.UnprocessableEntity);
    var problem = await response.Content.ReadFromJsonAsync<ValidationProblemDetails>();
    problem!.Errors.Should().NotBeEmpty();
}
```

## Test Project Setup

Asgard 9.0.0 在 `global.json` 选择 `Microsoft.Testing.Platform`。测试框架的包名仍为 `xunit.v3`，对应的 NuGet 版本是 4.0.4。实现 `IAsyncLifetime` 时，`InitializeAsync` 和 `DisposeAsync` 都返回 `ValueTask`。

集中管理版本时，在 `Directory.Packages.props` 中合并以下测试依赖。已存在的条目直接调整版本，避免重复声明。

```xml
<ItemGroup>
  <PackageVersion Include="Microsoft.AspNetCore.Mvc.Testing" Version="11.0.1" />
  <PackageVersion Include="Microsoft.NET.Test.Sdk" Version="18.13.0" />
  <PackageVersion Include="FluentAssertions" Version="8.11.0" />
  <PackageVersion Include="xunit.v3" Version="4.0.4" />
  <PackageVersion Include="xunit.runner.visualstudio" Version="4.0.2" />
  <PackageVersion Include="coverlet.collector" Version="10.1.1" />
</ItemGroup>
```

下面的测试项目引用待测 API。根据目录结构调整 `ProjectReference` 路径。只有采用上文 EF Core 内存数据库示例时，才需另加与项目匹配的 `Microsoft.EntityFrameworkCore.InMemory`。验证 Asgard 的 FreeSql 查询、租户过滤或事务时使用对应数据库提供程序。

插件的 `Asgard.Analyzers` 可能通过项目引用传入 starter 和测试项目。遇到 ASG0001 时，把命名空间导入移到 `GlobalUsings.cs` 并使用 `global using`。遇到 ASG0008 时，显式丢弃断言链的返回值，例如 `_ = result.Should().BeTrue();`。

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net11.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
    <IsTestProject>true</IsTestProject>
    <IsPackable>false</IsPackable>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.AspNetCore.Mvc.Testing" />
    <PackageReference Include="Microsoft.NET.Test.Sdk" />
    <PackageReference Include="FluentAssertions" />
    <PackageReference Include="xunit.v3" />
    <PackageReference Include="xunit.runner.visualstudio">
      <PrivateAssets>all</PrivateAssets>
      <IncludeAssets>runtime; build; native; contentfiles; analyzers; buildtransitive</IncludeAssets>
    </PackageReference>
    <PackageReference Include="coverlet.collector">
      <PrivateAssets>all</PrivateAssets>
      <IncludeAssets>runtime; build; native; contentfiles; analyzers; buildtransitive</IncludeAssets>
    </PackageReference>
  </ItemGroup>

  <ItemGroup>
    <ProjectReference Include="..\src\MyApi\MyApi.csproj" />
  </ItemGroup>
</Project>
```

在 Asgard 框架源码的 `src` 目录中运行与 CI 一致的测试。应用项目应替换为自己的解决方案路径和筛选条件。

```powershell
dotnet test --solution Test/Asgard.All.slnx --configuration Release --filter "Category!=RedisIntegration"
```

此命令排除了 Redis 集成测试。补测时在独立环境中为 `127.0.0.1:6379` 提供测试专用 Redis，将过滤器改为 `Category=RedisIntegration`。RabbitMQ 用例另需设置 `ASGARD_RABBITMQ_ENDPOINT` 指向本机独立测试实例。仅在该实例已启用延迟消息插件时设置 `ASGARD_RABBITMQ_DELAY_PLUGIN=1`。

## Integration Test Base Class

```csharp
public abstract class IntegrationTestBase : IClassFixture<WebApplicationFactory<Program>>, IAsyncLifetime
{
    protected readonly HttpClient Client;
    protected readonly IServiceProvider Services;

    protected IntegrationTestBase(WebApplicationFactory<Program> factory)
    {
        var customFactory = factory.WithWebHostBuilder(ConfigureWebHost);
        Client = customFactory.CreateClient();
        Services = customFactory.Services;
    }

    protected virtual void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.ConfigureTestServices(services =>
        {
            // Override services for all tests
        });
    }

    public virtual ValueTask InitializeAsync() => ValueTask.CompletedTask;
    public virtual ValueTask DisposeAsync() => ValueTask.CompletedTask;

    protected async Task<T> GetAsync<T>(string url)
    {
        var response = await Client.GetAsync(url);
        response.EnsureSuccessStatusCode();
        return (await response.Content.ReadFromJsonAsync<T>())!;
    }

    protected async Task<HttpResponseMessage> PostAsync<T>(string url, T content)
    {
        return await Client.PostAsJsonAsync(url, content);
    }
}
```
