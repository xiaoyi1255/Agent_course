# Agent_course — 渡一「AI 大全栈」课件仓库索引

把 [渡一 AI 大全栈](https://app.duyiedu.com/toc-detail?productId=54a002b2-1227-4207-9aed-e75be9cdb590)
课程页面里挂出的所有 Git 仓库，按学科分类整合到同一个仓库中，**保留每个子仓库的完整提交历史**（通过 `git subtree`，非 squash）。

## 目录结构

| 目录 | 内容 |
|---|---|
| `python/` | Python 语言核心、Python 框架、数据科学工具包 |
| `database/` | 数据库 |
| `agent/` | Agents 底层逻辑、LangGraph / LangChain、AI 项目实战、评测、RAG、基础设施 |
| `java/` | Java 语言、Spring Boot / Spring Cloud、OAuth2、RBAC |
| `ops/` | Linux 与运维、Docker |

每个子目录是一个独立 `git subtree`，可用 `git log -- <目录>/` 查看该课程自己的提交历史。

## 克隆

```bash
git clone https://github.com/xiaoyi1255/Agent_course.git
```

仓库约 840 MB（含全部历史对象），首次克隆较慢。

## 更新（拉取上游更新）

```bash
./pull_all.sh            # 依次 subtree pull 全部子仓库，有变动手工提交
./pull_all.sh python     # 只更新指定分类
```

手工更新单个分类：

```bash
git subtree pull --prefix=java/spring-boot https://gitee.com/dev-edu/spring-boot master
```

上游仓库地址与分类映射见 `repos.json`；`clone_courses.py` 可从课程站重新抓取清单。

## 已知情况

- **`agent/ai-interview`（Agent 就业指导）未包含**：该 Gitee 仓库为私有，匿名访问返回 403，需作者授权后才能拉取。
- 以下课程在课程站上未提供仓库地址（作者标注"待定"）：AI Coding、Dify 平台实战、大模型微调实战、主流中间件与框架、Nginx 与应用服务部署、云平台架构与安全治理、监控告警与高可用优化、就业指导。
- 各子仓库中含 `sk-…` / `lsv2_pt_…` 形态的演示密钥（`.env.example`、`docker-compose.yml` 内），本仓库对应内容已替换为占位符；但**上游历史提交中仍保留原始值**，因上游 Gitee 仓库本身公开，此处不再重复暴露新增风险。

## 数据来源

课程站为纯静态 SPA，数据托管于 `https://course-resource.duyiedu.com`，无需登录即可读取：

```
/app-data/manifest.json
  └─ shards/products  → product-detail → courses[]
  └─ shards/courses   → course-detail → resourceUrl   ← 仓库地址
```
