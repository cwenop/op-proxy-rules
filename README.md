# op-proxy-rules

个人自用的 Clash / Mihomo 与 Quantumult X 规则镜像及自定义分流仓库，由 GitHub Actions 每日定时从上游开源社区同步，并在同步时自动处理已知冲突规则。

> **安全提醒**：本仓库为**公开仓库**，仅托管纯分流规则、常规去广告/功能增强镜像与同步脚本，**绝对禁止提交任何节点服务器、UUID、密码、订阅链接或 MITM 证书私钥**。

## 目录结构

- `custom/clash/`：个人自定义 Clash / Mihomo 规则（`my-proxy.yaml`、`my-direct.yaml`）
- `custom/qx/`：个人自定义 Quantumult X 规则（`my-proxy.list`、`my-direct.list`）
- `rules/clash/`：每日自动同步的 Clash / Mihomo 规则集（含 `.mrs` 广告规则）
- `rules/qx/`：每日自动同步的 Quantumult X 分流规则集
- `rewrites/qx/`：每日自动同步的 Quantumult X 常规去广告与功能增强重写（不包含任何付费会员/VIP 绕过类脚本）
- `scripts/qx/`：Quantumult X 辅助脚本（资源解析器、流媒体/节点检测）
- `sources.json` & `scripts/sync.py`：上游清单与同步脚本（支持多镜像回退与异常页面拦截）
- `.github/workflows/sync-rules.yml`：每日 12:00（UTC+8）自动同步工作流，也支持在 Actions 页面手动点击 `Run workflow` 立即同步

## 自动裁剪说明

同步脚本在拉取 `Unbreak.list` 与 `Direct.yaml` 时，会自动注释掉以下 4 个 Chrome 地区检测与更新域名，防止与代理分流冲突导致 Chrome Ask Gemini 地区误判：

- `clientservices.googleapis.com`
- `update.googleapis.com`
- `dl.google.com`
- `dl.l.google.com`

## Raw 引用示例（后续切换配置时可用）

基础前缀：`https://raw.githubusercontent.com/cwenop/op-proxy-rules/main/`

- 个人代理规则（Clash）：`https://raw.githubusercontent.com/cwenop/op-proxy-rules/main/custom/clash/my-proxy.yaml`
- 个人直连规则（Clash）：`https://raw.githubusercontent.com/cwenop/op-proxy-rules/main/custom/clash/my-direct.yaml`
- 已自动剔除 Chrome 冲突项的 Unbreak：`https://raw.githubusercontent.com/cwenop/op-proxy-rules/main/rules/clash/unbreak.list`
- 广告规则（Mihomo MRS）：`https://raw.githubusercontent.com/cwenop/op-proxy-rules/main/rules/clash/adrules-mihomo.mrs`
- 个人代理规则（QX）：`https://raw.githubusercontent.com/cwenop/op-proxy-rules/main/custom/qx/my-proxy.list`


## 未镜像项说明

- 以下两类内容**不在本仓库镜像范围**，在 Quantumult X 中保持原有直连上游即可：
  1. 付费会员 / VIP 绕过类第三方脚本；
  2. 墨鱼自建站（`ddgksf2013.top/rewrite/*` 与 `ddgksf2013.top/scripts/*`）中限制自动化抓取的 6 个私有/受限脚本（`StartUpAds.conf`、`BiliBiliAdsLite.conf`、`XiaoHongShuAds.conf`、`zhihu.ads.js`、`bdpan.ads.js`、`server-info-pure.js`）。

## 上游致谢

本仓库镜像同步的公共规则与脚本版权及维护归原作者所有，仅作个人备份与稳定访问使用，并完整保留原文件头部声明：

- [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script)
- [ddgksf2013/Filter](https://github.com/ddgksf2013/Filter) & [ddgksf2013/Rewrite](https://github.com/ddgksf2013/Rewrite)
- [Cats-Team/AdRules](https://github.com/Cats-Team/AdRules)
- [ACL4SSR/ACL4SSR](https://github.com/ACL4SSR/ACL4SSR)
- [soffchen/GeoIP2-CN](https://github.com/soffchen/GeoIP2-CN)
- [ConnersHua/RuleGo](https://github.com/ConnersHua/RuleGo)
- [VirgilClyne/GetSomeFries](https://github.com/VirgilClyne/GetSomeFries)
- [NSRingo/WeatherKit](https://github.com/NSRingo/WeatherKit) & [DualSubs/YouTube](https://github.com/DualSubs/YouTube)
- [KOP-XIAO/QuantumultX](https://github.com/KOP-XIAO/QuantumultX) & [Yswag/for-own-use](https://github.com/Yswag/for-own-use)
