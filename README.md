[打开交互看盘网页](https://jiyang-google-v.github.io/bsc-radar/) · 每 5 分钟检查行情，支持手动刷新与数据过期提示。

[打开手机行情榜](https://github.com/jiyang-google-v/bsc-radar/blob/radar-data/README.md)

# BSC 热门榜只读扫描
本项目公开运行，推送到 main 会触发首轮扫描。在 Actions → BSC Radar → Run workflow 手动首跑，打开 Summary 查看报告，Artifacts 下载原始数据（保存两天）。每小时第 03、08、13 … 58 分钟触发，可能延迟。无需密钥，无交易和推送。先在本地运行也可以，在项目目录执行 python3 test.py 和 python3 radar.py（Python 3.11+、curl）。接口错误会导致任务失败，不能当成零结果。

## 复核
examples/report.md 是实际采集，examples/snapshot.json 可离线回放。examples/diagnostic.json 仅诊断，单独提高到 20000 美元后截图 9 个名称均出现，定时扫描不使用此设置。reference.json 是 15:29 首屏名称及人民币市值，可替换，同名不能确认同一合约。修改策略或基准后应更新对应回放和测试。

strategy.json 用截图推算汇率 6.68 将人民币换成美元。币龄按分钟传并按 launchTime 时间戳本地复核。币安持币人数以 kycHolders 近似。审计依赖服务端 auditFilter [1,2]，隐藏 Alpha 使用 tagFilter [0]。不额外限制交易笔数。BSC 热门列表没有明确外盘迁移标记，未独立验证迁移。socials [0] 表示至少一个，严格版再按链接去重，大于一个才入选，网站也计入，无法确认独立账号。APP 缓存、汇率、排名刷新及分页变化均可能造成差异。每次独立快照，不自动跟踪落榜币。

接口参考 https://github.com/binance/binance-skills-hub/blob/main/skills/binance-web3/crypto-market-rank/references/cli.md

## 看盘页面
请从最近成功的运行下载 index.html。每次 Actions 运行生成独立 index.html，下载最新运行的 Artifacts 解压打开即可。缓存可用时比较最近两轮，首次或缓存缺失时只显示本轮。静态预览与 GitHub 不会自动同步。可在页面一次选择两份 snapshot.json，按采集时间比较，导入不上传。自选按合约保存在当前浏览器，离榜时不显示。
本地执行 python3 radar.py 后执行 python3 build.py 生成页面，也可以 python3 build.py examples/snapshot.json snapshot.json。dashboard.html 是模板。净买入按交易方向汇总，非真实新增资金。新入榜含重返榜单，非新发行。

## 在线更新
每轮成功后仅将面板使用的字段写入独立 radar-data 分支 latest.json。Actions 的 contents: write 用于发布数据，不会改写 main。在线版每五分钟读取该文件，有缓存和调度延迟，以采集时间为准。手动导入会暂停在线更新，刷新页面恢复。下载的 HTML 保持离线快照模式。
online.html 为联网版，index.html 为离线报告。

## 历史高点与叙事
点开「历史最高价与回撤筛选」可输入 ATH 美元区间、回撤百分比区间，默认不限。现价 0.00004 美元、ATH 0.0001 美元对应 60% 回撤。仅过滤本轮候选，不改变原始扫描。按合约获取币安 Web3 使用的 Sintral 小时线，覆盖不连续时尝试日线，以 launchTime 起至扫描所在周期全部 K 线的最高价及快照价中的最大值估算。时间为该 K 线起点，并非最高价成交时刻。可能包括内盘，不保证涵盖所有交易池。历史不全时不参与区间筛选。叙事来自币安 AI，非官方背书。详情仅显示 HTTPS 外链。

## 1 小时成交额门槛
页面和 Actions 报告默认仅展示历史单根 1h K 线成交额达到 250000 美元的候选，含当前小时累计。排除与上线首 60 分钟重叠的整点小时线。例如 10:20 上线，从 12:00 开始计算；10:00 上线，从 11:00 开始计算。ATH 仍含首小时。以历史可用小时线为准，不能用日线替代。网页支持切换最近 60 分钟、上一完整小时和当前小时。原始候选保留在 JSON 中便于切换，缺值不入选。

## 历史入选与策略复盘
radar-data 分支持久化 history.json。首次运行回放已有 latest.json 的各版历史，此后只处理新快照。每个版本按合约去重，首次入选按首次记录的采集时间计，非实际首次触发时间。仅按默认策略入册，临时网页筛选不影响历史。历史媒体和叙事有时来自后续资料补全。离榜后继续查询 15 分钟收盘价至 48 小时，另留 24 小时重试缺口。按北京时间展示。最高收益和最大回撤采用已观测收盘价序列；到期取下一 15 分钟整点，缺失留空。缺少完整序列的合约不计入倍数率。快照不连续可能漏掉入选、离榜及交投事件。

## 同步与调度
每轮从 radar-data 读取上一轮和完整历史，不依赖 Actions 缓存。采集或整体增强超时则任务失败，保留最后成功的数据；数据与历史同一提交发布为 radar.json，同时保留 latest.json、history.json 和手机报告。网页尝试同域快照及 GitHub 数据源，必要时使用旧接口或 GitHub API，拒绝旧版本覆盖。手动刷新/回到前台可重新检查。GitHub cron 每小时第 03、08、13 … 58 分钟请求调度，并非实时 SLA；GitHub 可能延迟或跳过任务。Actions 页面仍可手动运行。公开只读，无交易。
