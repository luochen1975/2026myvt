# 最终版本 - 直接替换说明

所有文件均为可直接覆盖的最终版本，无需再手动改代码。

## 替换清单

在仓库根目录执行（或手动复制）：

```bash
# 配置
cp 2026myvt_fixed/config/settings.py       config/settings.py
cp 2026myvt_fixed/config/name_rules.yaml   config/name_rules.yaml

# 核心代码
cp 2026myvt_fixed/core/name_rules.py       core/name_rules.py
cp 2026myvt_fixed/core/parser.py           core/parser.py
cp 2026myvt_fixed/main.py                  main.py

# 文档与依赖
cp 2026myvt_fixed/README.md                README.md
cp 2026myvt_fixed/requirements.txt         requirements.txt
```

## 文件说明

| 文件 | 操作 | 说明 |
|------|------|------|
| `config/settings.py` | 替换 | 增加 `NAME_RULES_FILE`，代理支持环境变量 |
| `config/name_rules.yaml` | 替换 | 补全四川 + 主要省份，强化清洗规则 |
| `core/name_rules.py` | **新增** | 规则加载、应用、兜底分组 |
| `core/parser.py` | 替换 | 移除旧规则代码，改为调用 `name_rules` |
| `main.py` | 替换 | 第6步改用规则分组，删除 `auto_group_by_name` 依赖 |
| `README.md` | 替换 | 更新后的项目说明 |
| `requirements.txt` | 替换 | 依赖列表 |

## 可选清理

```bash
# 删除实验性入口（建议）
rm -f main2.py main3.py main4.py

# 确认 .gitignore
cat >> .gitignore << 'EOT'
__pycache__/
*.pyc
output/
.env
EOT
```

## 验证

```bash
python main.py
```

期望日志包含：

```
[INFO] 已加载 xxx 条名称规则
[6/6] 分组与导出...
  共 xx 个分组
    - 央视/综合: ...
    - 卫视: ...
    - 浙江地方: ...
```

检查 `output/result.txt` / `result.m3u` 中频道名是否已统一（如 `CCTV-1`）。

## 后续扩展

只需编辑 `config/name_rules.yaml` 追加规则即可，更具体的规则请放在更通用规则前面。
