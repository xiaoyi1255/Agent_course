#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
渡一「AI 大全栈」课程仓库批量克隆工具
================================================

数据来源
    课程站前端是纯静态 SPA，所有课程数据托管在
        https://course-resource.duyiedu.com/app-data/manifest.json
    逐级展开：manifest -> shards/products -> product-detail -> courses 列表
             shards/courses  -> course-detail -> resourceUrl（即仓库地址）
    整个过程无需登录、无需 Cookie。

用法
    python clone_courses.py                # 克隆全部仓库到当前目录（分类存放）
    python clone_courses.py --refresh      # 先联网刷新仓库清单，再克隆
    python clone_courses.py --dry-run      # 只打印计划，不动磁盘
    python clone_courses.py --update       # 已存在的仓库执行 git pull
    python clone_courses.py --shallow      # 浅克隆（--depth 1），省时省流量
    python clone_courses.py --only python,agent   # 只克隆指定分类
    python clone_courses.py --list         # 只列出清单

目录约定（可用 CATEGORIES 改名）
    python/     Python 语言、框架、数据科学工具包
    database/   数据库
    agent/     Agents、LangGraph/LangChain、AI 项目、评测、RAG
    java/      Java、Spring、权限与认证
    ops/       运维、Linux、Docker、Nginx、云平台

依赖：Python 3.8+、git。仅用标准库。
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

# --------------------------------------------------------------------------- #
# 配置区
# --------------------------------------------------------------------------- #

RESOURCE_BASE = "https://course-resource.duyiedu.com"
PRODUCT_ID = "54a002b2-1227-4207-9aed-e75be9cdb590"  # AI 大全栈

ROOT = Path(__file__).resolve().parent
CACHE_FILE = ROOT / "repos.json"

# 分类目录：key 为目录名，value 为用于匹配课程标题的关键词（按顺序匹配，先命中先生效）
CATEGORIES: dict[str, list[str]] = {
    "python": ["Python", "数据科学"],
    "database": ["数据库"],
    "agent": [
        "Agent", "Agents", "LangGraph", "LangChain", "DeepAgent",
        "RAG", "Dify", "微调", "短视频", "AI Coding", "FDE", "商机智航",
    ],
    "java": ["Java", "Spring", "OAuth", "RBAC", "中间件", "单体系统"],
    "ops": ["Linux", "运维", "Docker", "Nginx", "云平台", "监控"],
}
FALLBACK_CATEGORY = "_other"

# --------------------------------------------------------------------------- #
# 1. 从课程站抓取仓库清单
# --------------------------------------------------------------------------- #


def _get_json(path_or_url: str) -> dict:
    url = path_or_url if path_or_url.startswith("http") else RESOURCE_BASE + path_or_url
    req = urllib.request.Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) clone_courses/1.0",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_repos(product_id: str = PRODUCT_ID) -> list[dict]:
    """返回 [{title, author, repo, owner, name, category}, ...]"""
    manifest = _get_json("/app-data/manifest.json")
    shards = manifest["shards"]

    product_path = _get_json(shards["products"])["product-detail"].get(product_id)
    if not product_path:
        raise SystemExit(f"未找到 productId={product_id} 的产品资源")
    product = _get_json(product_path)

    course_index = _get_json(shards["courses"])["course-detail"]

    repos: list[dict] = []
    for course in product.get("courses", []):
        detail_path = course_index.get(course["id"])
        if not detail_path:
            continue
        detail = _get_json(detail_path)
        url = (detail.get("resourceUrl") or "").strip().rstrip("/")
        if url.endswith(".git"):
            url = url[: -len(".git")]
        record = {
            "title": course.get("title", "").strip(),
            "author": course.get("author", "").strip(),
            "repo": url,
            "category": classify(course.get("title", "")),
        }
        if url:
            parts = url.replace("https://", "").split("/")
            record["owner"] = parts[1] if len(parts) > 1 else ""
            record["name"] = parts[-1]
        repos.append(record)
    return repos


def classify(title: str) -> str:
    for category, keywords in CATEGORIES.items():
        for kw in keywords:
            if kw.lower() in title.lower():
                return category
    return FALLBACK_CATEGORY


# --------------------------------------------------------------------------- #
# 2. 克隆
# --------------------------------------------------------------------------- #


def git(*args: str, cwd: Path | None = None) -> tuple[int, str]:
    # core.longpaths=true：部分仓库含超长文件名（>260 字符），Windows 默认无法检出。
    # 该配置按单次调用传入，不写入任何 git 配置文件。
    proc = subprocess.run(
        ["git", "-c", "core.longpaths=true", *args],
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, (proc.stdout + proc.stderr).strip()


def first_error(out: str) -> str:
    """从 git 输出中挑出最有信息量的一行。"""
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    for ln in lines:
        low = ln.lower()
        if low.startswith("fatal:") or low.startswith("error:"):
            return ln[:200]
    return (lines[-1] if lines else "git 执行失败")[:200]


def index_file_count(target: Path) -> int:
    code, out = git("-C", str(target), "ls-files")
    return len(out.splitlines()) if code == 0 else -1


def clone_one(rec: dict, shallow: bool, update: bool) -> dict:
    target = ROOT / rec["category"] / rec["name"]
    result = {"title": rec["title"], "name": rec["name"], "category": rec["category"],
              "path": str(target), "status": "", "detail": ""}

    if (target / ".git").exists():
        # 检出中断会留下空的索引（文件全部显示为已删除），这里自动修复
        if index_file_count(target) <= 0:
            code, out = git("-C", str(target), "reset", "--hard", "HEAD")
            result["status"] = "repaired" if code == 0 else "error"
            result["detail"] = "" if code == 0 else first_error(out)
            return result
        if not update:
            result["status"] = "skipped"
            result["detail"] = "已存在"
            return result
        code, out = git("-C", str(target), "pull", "--ff-only", "--quiet")
        result["status"] = "updated" if code == 0 else "error"
        result["detail"] = "" if code == 0 else first_error(out)
        return result

    if target.exists() and any(target.iterdir()):
        result["status"] = "conflict"
        result["detail"] = "目录非空且不是 git 仓库，已跳过"
        return result

    target.parent.mkdir(parents=True, exist_ok=True)
    args = ["clone", "--quiet"]
    if shallow:
        args += ["--depth", "1", "--single-branch"]
    args += [rec["repo"], str(target)]

    code, out = git(*args)
    if code == 0:
        result["status"] = "cloned"
        return result

    result["status"] = "error"
    result["detail"] = first_error(out)
    return result


def run(refresh: bool, shallow: bool, update: bool, only: set[str] | None,
        dry_run: bool) -> int:
    if refresh or not CACHE_FILE.exists():
        print("· 正在从课程站拉取仓库清单…")
        repos = fetch_repos()
        CACHE_FILE.write_text(
            json.dumps(repos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"· 清单已缓存到 {CACHE_FILE.name}（共 {len(repos)} 门课程）")
    else:
        repos = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        print(f"· 使用本地清单 {CACHE_FILE.name}（加 --refresh 可更新）")

    targets = [r for r in repos if r.get("repo")]
    skipped_courses = [r for r in repos if not r.get("repo")]

    by_cat: dict[str, list[dict]] = {}
    for rec in targets:
        by_cat.setdefault(rec["category"], []).append(rec)

    if only:
        by_cat = {k: v for k, v in by_cat.items() if k in only}
        if not by_cat:
            print(f"! --only 指定的分类无匹配：{sorted(only)}")
            return 1

    print(f"· 待处理仓库 {sum(len(v) for v in by_cat.values())} 个，"
          f"分类 {len(by_cat)} 个\n")
    for cat in sorted(by_cat):
        print(f"  [{cat}]")
        for rec in sorted(by_cat[cat], key=lambda r: r["name"]):
            print(f"    - {rec['name']:<32} {rec['title']}  ({rec['author']})")
    print()

    if dry_run:
        print("· --dry-run：未执行任何克隆")
        return 0

    results: list[dict] = []
    started = time.time()
    total = sum(len(v) for v in by_cat.values())
    idx = 0
    for cat in sorted(by_cat):
        for rec in sorted(by_cat[cat], key=lambda r: r["name"]):
            idx += 1
            print(f"[{idx}/{total}] {cat}/{rec['name']} … ", end="", flush=True)
            t0 = time.time()
            res = clone_one(rec, shallow=shallow, update=update)
            cost = time.time() - t0
            print(f"{res['status']} ({cost:.1f}s)"
                  + (f" — {res['detail']}" if res["detail"] else ""))
            results.append(res)

    # ---- 汇总 ----
    print("\n" + "=" * 72)
    ok = [r for r in results if r["status"] in ("cloned", "updated", "repaired")]
    cached = [r for r in results if r["status"] == "skipped"]
    bad = [r for r in results if r["status"] in ("error", "conflict")]
    print(f"完成：新增/更新 {len(ok)}，已存在跳过 {len(cached)}，失败 {len(bad)}，"
          f"耗时 {time.time() - started:.0f}s")

    if bad:
        print("\n失败明细：")
        for r in bad:
            print(f"  ✗ {r['category']}/{r['name']}: {r['detail']}")
        private = [r for r in bad if "denied" in r["detail"].lower()
                   or "403" in r["detail"]]
        if private:
            print("\n提示：以上仓库为私有仓库，需要 Gitee 账号且已被授权。"
                  "配置好凭证后重跑本脚本即可（git 会复用 credential.helper）。")

    if skipped_courses:
        print("\n以下课程暂未提供仓库地址（课程站标注为待定）：")
        for r in skipped_courses:
            print(f"  · {r['title']}（{r['author']}）")

    # 目录树预览
    print("\n目录结构：")
    on_disk = [r for r in results if (Path(r["path"]) / ".git").exists()]
    for cat in sorted({r["category"] for r in on_disk}):
        names = sorted(r["name"] for r in on_disk if r["category"] == cat)
        print(f"  {cat}/")
        for n in names:
            print(f"    ├─ {n}")
    return 0 if not bad else 2


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="批量克隆渡一课程仓库，按学科分类存放",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("--refresh", action="store_true", help="强制联网刷新仓库清单")
    ap.add_argument("--shallow", action="store_true", help="浅克隆 --depth 1")
    ap.add_argument("--update", action="store_true", help="已存在的仓库执行 git pull")
    ap.add_argument("--only", default="", help="只处理指定分类，逗号分隔，如 python,agent")
    ap.add_argument("--dry-run", action="store_true", help="只打印计划不执行")
    ap.add_argument("--list", action="store_true", help="只列出清单后退出")
    args = ap.parse_args(argv)

    only = {s.strip() for s in args.only.split(",") if s.strip()} or None
    if args.list:
        args.dry_run = True
    return run(args.refresh, args.shallow, args.update, only, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
