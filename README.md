# ACL4SSR · 🐦 推特

在 [ACL4SSR_Online_Full_Google.ini](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/config/ACL4SSR_Online_Full_Google.ini) 上增加一个独立的 **🐦 推特** 策略组，让 X / Twitter 可以单独选节点。其余规则、组名、顺序和默认选项跟随上游。

## 使用

把下面的地址填入支持 subconverter 的订阅转换器的「远程配置」或「自定义配置」栏。原来的节点订阅地址保持不变。

```text
https://raw.githubusercontent.com/ZzzZJHha/ACL4SSR-Twitter/main/ACL4SSR_Online_Full_Google.ini
```

重新转换并更新订阅后，在客户端的 **🐦 推特** 里选节点。初始选项为 **🚀 节点选择**。需要单独指定地区时，可直接选日本、香港等地区组。INI 是转换模板，Clash 客户端使用转换后生成的配置。

## 分流范围

[Twitter.list](./Twitter.list) 使用 `DOMAIN-SUFFIX`，每条规则同时匹配域名本身和各级子域名。

| 用途 | 域名举例 |
| --- | --- |
| X、旧版 Twitter、接口和登录 | `x.com`、`api.x.com`、`twitter.com`、`api.twitter.com` |
| 图片、头像、视频和静态资源 | `pbs.twimg.com`、`video.twimg.com`、`abs.twimg.com`、`twvid.com` |
| 短链、直播和嵌入内容 | `t.co`、`pscp.tv`、`periscope.tv`、`syndication.twitter.com` |

- 模板只增加一条规则集引用和一个策略组。推特规则排在局域网及白名单之后、广告过滤之前，因此推特的广告和统计域名也走该组。其他域名仍按原规则匹配。
- 保留 `grok.com` 和 `x.ai` 的上游分流。避免把包含 `twitter` 字样的无关网站、共享 CDN 整域或整段 IP 划入推特组。短链跳转后的第三方网站按目标域名分流。
- 清单覆盖已收录的域名及其子域名。新增的独立域名需要规则源收录后才能自动跟进。仅有 IP、无法获取域名的连接可能无法命中域名规则。

## 每日同步

[GitHub Actions](https://github.com/ZzzZJHha/ACL4SSR-Twitter/actions/workflows/sync.yml) 计划于北京时间每天 **04:17** 运行，也可从 Actions 页面手动触发。GitHub 高负载时可能延后。服务器端更新后，客户端在下次重新转换或刷新订阅时取得新规则。

[sync.py](./sync.py) 每次都从原始模板重新生成配置。它合并 [ACL4SSR](https://github.com/ACL4SSR/ACL4SSR/blob/master/Clash/Ruleset/Twitter.list) 和 [V2Fly](https://github.com/v2fly/domain-list-community/blob/master/data/twitter) 的推特域名，补充 Netify 记录的 [twitter.co](https://www.netify.ai/resources/applications/twitter) 和 [twimg.com.akahost.net](https://www.netify.ai/documentation/data-feeds/v2/datasets/legacy-application-ips)。抓取或校验失败时，工作流不发布本次结果。配置与域名清单仅在有变化时更新。[来源校验记录](./sources.json) 保存源文件的 SHA-256、域名数量和最近校验月份，每月更新一次月份，便于核对同步状态。

## 来源与许可

由 [ACL4SSR](https://github.com/ACL4SSR/ACL4SSR) 的配置及规则改编。上述改动以及衍生的配置和规则按 [CC BY-SA 4.0](./LICENCE) 共享。V2Fly 域名数据保留 [MIT 许可与版权说明](./LICENSE-v2fly)。
