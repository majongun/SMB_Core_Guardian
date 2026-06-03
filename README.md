# SMB Core Guardian

SMB Core Guardian 是一个面向 CI/CD 的 SMB 协议健康检查框架。

它不是完整的 SMB 规范测试套件，而是一个 **30 分钟内完成的 Smoke Guardian**：
快速确认 SMB 服务端的核心命令、文件系统语义、权限和锁相关能力是否还活着。

## 项目定位

SMB 比对象存储 API 更容易因为小改动产生连锁回归：

- SMB 是强状态、长连接协议。
- 文件句柄、Share Mode、Lock、Delete On Close 等行为存在上下文。
- ACL、元数据、目录、Rename、Delete 等文件系统语义复杂。
- Linux 客户端和 Windows 客户端的表现可能不同。

本项目关注的是：

```text
功能是否被破坏
核心语义是否还能工作
提交后能否快速发现明显回归
```

它暂时不关注：

```text
极限性能
完整协议覆盖
大规模并发压测
10GB/100GB 文件测试
```

## 覆盖范围

当前第一层 smoke cases 覆盖：

- `CREATE`
- `READ`
- `WRITE`
- `QUERY_DIRECTORY`
- `SET_INFO`，用于 Rename 和 Delete
- 可选 `ACL`
- 可选 `LOCK`
- 可选 Alternate Data Stream

默认执行层使用 `smbclient`，因为它稳定、真实、接近 Linux 客户端行为。
更底层的 Share Mode、Byte Range Lock、Delete On Close 等用例后续适合使用
`smbprotocol` 扩展。

## 快速开始

安装依赖：

```bash
python -m pip install -e .
```

复制测试床配置：

```bash
cp config/testbed.example.yaml config/testbed.yaml
```

编辑 `config/testbed.yaml`，填入 SMB Server、Share、用户名和密码。

运行全部 smoke checks：

```bash
python -m smb_guardian --config config/testbed.yaml
```

只运行部分用例：

```bash
python -m smb_guardian --config config/testbed.yaml --case rename
```

## 配置说明

示例配置位于 [config/testbed.example.yaml](config/testbed.example.yaml)。

建议使用一个可清理的专用测试 share。Runner 会创建唯一工作目录，并在执行结束后删除。
如果需要保留现场，可以设置：

```yaml
runtime:
  keep_workdir: true
```

默认关闭需要额外测试床准备的能力：

- `features.acl`
- `features.lock`
- `features.streams`

## 报告

Runner 会在终端输出摘要，并在 `reports/` 下生成 JSON 报告：

```text
PASS CREATE          create file
PASS READ            read empty file
PASS SET_INFO        rename file

Total:
Pass: 8
Fail: 0
Skip: 3
```

## 适合放进 CI 的方式

建议在 SMB 服务端代码提交后运行：

```bash
python -m smb_guardian --config config/testbed.yaml
```

如果有失败用例，进程退出码为 `1`，可以直接作为 CI gate。

## License 建议

这个项目建议加开源许可证，否则即使代码放在 GitHub 上，别人也没有明确的复制、修改和使用授权。

推荐选择：

- **MIT License**：最简单宽松，适合工具类项目，企业和个人都容易采用。
- **Apache License 2.0**：也很宽松，并额外包含专利授权条款，适合更偏企业或基础设施类项目。
- **GPLv3**：要求衍生作品继续开源，保护性更强，但企业采用门槛更高。

对 SMB Core Guardian 这种 CI 工具，我建议使用 **MIT License**。
它能最大化传播和采用，后续别人把它接入自己的测试环境也最没有心理负担。

## 路线图

- 使用 `smbprotocol` 增加真实 Byte Range Lock 和 Share Mode 用例。
- 增加 Delete On Close、Flush、Query Info、Set Info 元数据检查。
- 增加 Windows 客户端对比任务。
- 增加 JUnit XML 输出，方便 Jenkins、GitHub Actions 等 CI 系统集成。
- 增加更完整的 ACL 多用户矩阵。

---

## English

SMB Core Guardian is a CI-oriented smoke guardian for SMB protocol health checks.
It is intentionally not a full SMB specification test suite. The goal is to
finish in about 30 minutes and catch regressions that usually break core
file-system semantics after SMB server changes.

### Scope

The first layer covers operations that most often expose regressions:

- `CREATE`
- `READ`
- `WRITE`
- `QUERY_DIRECTORY`
- `SET_INFO` for rename and delete
- Optional `ACL`
- Optional `LOCK`
- Optional alternate data streams

The default runner uses `smbclient` because it behaves like a real Linux SMB
client and is stable enough for smoke coverage. Lower-level cases can be added
later with `smbprotocol`.

### Quick Start

Install dependencies:

```bash
python -m pip install -e .
```

Create a testbed config:

```bash
cp config/testbed.example.yaml config/testbed.yaml
```

Edit `config/testbed.yaml`, then run:

```bash
python -m smb_guardian --config config/testbed.yaml
```

Run a subset:

```bash
python -m smb_guardian --config config/testbed.yaml --case rename
```

### Reports

The runner prints a terminal summary and writes a JSON report under `reports/`.

### License

MIT License is recommended for this project because it is simple, permissive,
and friendly to both personal and enterprise adoption.

