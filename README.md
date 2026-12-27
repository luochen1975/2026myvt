# 2026myvt - IPTV 源处理器

读取 m3u / txt / json 订阅源 → 清洗重命名 → 去重 → 分层测速 → 输出 txt / m3u。

针对浙江宁波移动网络优化，支持组播优先、移动源保留、Clash 代理测外网。

## 目录结构

```
iptv-processor/
├── .github/workflows/
│   └── update.yml              # GitHub Actions 手动/定时更新
├── config/
│   ├── settings.py             # 主配置
│   ├── sources.json            # 订阅源列表
│   ├── name_rules.yaml         # ★ 频道重命名 + 分组规则（核心）
│   ├── template.txt            # 模板（可选）
│   ├── blacklist.txt           # URL / 名称黑名单
│   └── aliases.json            # 简单别名（备用）
├── core/
│   ├── parser.py               # 解析器 + SourceLoader
│   ├── name_rules.py           # ★ 名称规则加载与应用
│   ├── merger.py               # 去重与数量限制
│   ├── speed_tester.py         # 分层测速
│   └── exporter.py             # M3U / TXT 导出
├── utils/
│   ├── cache.py
│   └── logger.py
├── output/                     # 自动生成
│   ├── result.m3u
│   ├── result.txt
│   └── ...
├── main.py                     # 唯一入口
├── requirements.txt
└── README.md
```

## 快速使用

```bash
# 安装依赖
pip install -r requirements.txt

# 本地运行
python main.py

# 输出在 output/ 目录
```

## 核心改进（本次统一改造）

1. **真正启用 `name_rules.yaml`**
   - 加载 → 清洗画质后缀 → 精确重命名 → 设置分组
   - 规则文件位于 `config/name_rules.yaml`，按顺序匹配

2. **统一重命名 + 分组流水线**
   - 先应用 yaml 规则
   - 未命中的频道走关键词兜底分组（`fallback_group_by_keywords`）
   - 避免硬编码与规则文件互相打架

3. **清理与可维护性**
   - 删除多余实验入口（保留 `main.py`）
   - 补全 `NAME_RULES_FILE` 配置
   - 代理开关支持环境变量
   - 更新本 README

## 配置说明

### sources.json
支持 txt / m3u / json 三类源，可指定 `isp`、`proxy`、`enabled`。

### name_rules.yaml
```yaml
# 清洗
- filter: '(?i)\s*(?:hd|高清)$'
  replace: ''

# 重命名 + 分组
- filter: '(?i)^CCTV[\s_-]*1(?!\d)'
  rename: 'CCTV-1'
  group: '央视/综合'
```

规则从上到下执行，更具体的规则请放在前面（例如 CCTV-5+ 在 CCTV-5 之前）。

### 代理
```bash
# 关闭代理
PROXY_ENABLED=false python main.py

# 自定义代理
PROXY_URL=http://127.0.0.1:7890 python main.py
```

GitHub Actions 中已自动 unset 代理变量。

## GitHub Actions

- 默认手动触发（`workflow_dispatch`）
- 需要定时可取消 `update.yml` 里 cron 的注释

## 输出文件

| 文件 | 说明 |
|------|------|
| `result.m3u` / `result.txt` | 按分组整理后的主结果 |
| `result-all.m3u` | 全部测速通过的频道 |
| `result-mobile-first.*` | 移动源优先排序 |
| `logs/speed_test.log` | 测速日志 |

## 注意事项

- 组播地址仅在对应运营商内网可用
- 大量源时建议开启缓存（默认 24h）
- 修改 `name_rules.yaml` 后重新运行即可生效，无需改代码
