# Equation 仓库开发约定

默认使用中文沟通。

Equation 的目标是实现一个完整、可靠、可评测和可部署的 Coding Agent。项目开发以代码质量、安全边界和可验证成果为优先，不再以教学演示为主要定位。

## 目录职责

```text
equation/  产品代码、测试、eval seeds、示例和运行手册
class/     架构决策、开发路线、开发日志与历史资料
```

代码只写入 `equation/`；设计和阶段记录写入 `class/`。不要为同一内容创建重复文档。

## 开发规则

1. 开始新阶段前查看 `class/ROADMAP.md`。
2. 优先完成可验证的纵向成果，不堆积空模块或占位框架。
3. 修改前说明风险，修改后运行对应测试。
4. 保持模块单向依赖和唯一配置来源。
5. 文件、命令、密钥和网络能力必须有确定性安全边界。
6. 测试不得访问真实密钥、外部网络或修改仓库文件。
7. 阶段完成后更新 `class/notes/learning-log.md`。

## GitHub 同步

远端仓库：

```text
https://github.com/CheeseKirby/beru
```

推送前必须检查测试、`git diff --check` 和 `git status`。禁止提交 `.env`、API key、个人密钥、缓存、日志、备份和无关大文件。禁止未经授权强制推送。
