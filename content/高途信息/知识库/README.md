# 页面接口知识库

查工单用：**页面地址 → 定位接口 → 定位后端服务/字段**，不用每次人工给接口地址。

## 目录约定

```
知识库/
  README.md                        # 本文件：用法 + 模板
  index.json                       # 机读索引（页面/tab → 接口），供自动检索
  <前端仓库>/
    <页面路由>/
      _page.md                     # 页面级：路由链路、tab 列表、页面级接口
      <tabKey>.md                  # 每个 tab 一个文件（一个页面可多 tab，不混在一起）
```

- 一个页面一个目录；页面级信息放 `_page.md`；**每个 tab 单独一个文件**。
- 命名用前端路由/文件名（如 `clazzRosterOL`），tab 文件用 `tabKey`（如 `continuationService`）。

## 已收录页面

| 页面路由 | 名称 | 仓库 | tab |
|---|---|---|---|
| `/kafka/topic/topic-all` | [Kafka Topic 集群查询与消费组直链](kafkamanager/topic-all/_page.md) | Kafka Manager | 消费组信息 |
| `https://sms.baijia.com/?mobile=<手机号>` | [测试环境短信查询与固定验证码（12 开头 → 1001）](sms/message/_page.md) | 未核实（平台标识 sms） | — |
| `/crm/cronus/clazzRosterOL` | 班级花名册 | cronus | default / stageFeedback / refundPrevention / continuationService |
| `/crm/cronus/lessonList` | 课节管理 | cronus | default / lessonprepare / lessonAfter / emLessonAfter / prepareRelationLesson |
| `/crm/cronus/lessonStudentList` | 课节学员 | cronus | default / prepareUser / lessonAfterUser / emLessonAfterUser / prepareRelationLessonUser |
| `/crm/cronus/microLessonStudentList` | 小班课节学员 | cronus | — |
| `/crm/cronus/microClazzManage` | 小班课管理 | cronus | — |
| `/crm/cronus/microClazzRoster` | 小班课花名册 | cronus | default / continuationService |
| `/crm/cronus/onebyOneRoster` | 一对一花名册 | cronus | — |
| `/crm/cronus/examManagement` | 考试管理 | cronus | — |
| 学员档案 / 学员详情抽屉（共享组件，非独立路由） | 学员档案 | cronus | orderInfo（订单信息） |
| `/crm/microFairy/tutoringClassManage` | 辅导班管理 | boss-counselor | — |
| `/ark/app-promotions/continuation-classes` | 续班计划管理（OES，含问卷绑定） | gaotu-fe-promotions | list / renewalProcess |
| `/ark/app-promotions/continuation-classes/pre-register-activity` | 预报名活动 | gaotu-fe-promotions | — |
| `/ark/app-yunfan/newJudgeConfig` | 判单配置 | gaotu_yunfan_fe | judgeOrderConfig / protectionPeriodConfig |
| `/ark/app-yunfan/orderRecall` | 订单可续回溯 | gaotu_yunfan_fe | — |
| `/ark/app-activity/organization` | [组织架构（含员工二讲标签存储与添加时间查询）](boss-activity/organization/_page.md) | boss-activity | — |
| `/ark/app-goods/normalOrdermanage/list` | 课程类订单 | gaotu-fe-goodsmanage | normal / soloclazz / lessonpackage / miniclass |
| `/ark/app-goods/ordermanage/list` | 非课程类订单 | gaotu-fe-goodsmanage | — |
| `/ark/app-goods/payRecord/list` | 付款记录 | gaotu-fe-goodsmanage | — |
| `/ark/app-goods/goodsrefund` | 售后管理 | gaotu-fe-goodsmanage | 列表 / aftersaledetail |
| `/ark/app-goods/achievementDetail` | 业绩看板 | gaotu-fe-goodsmanage | course / physical / statistics |
| `/ark/app-solo/smallClazzProduct/overview` | 小班课商品大全 | gaotu-fe-solo | — |
| `/ark/app-goods/CourseManagePro/list` | 课程管理 | gaotu-fe-goodsmanage | — |
| `/ark/app-goods/clazzManagePro/list` | 班级管理 | gaotu-fe-goodsmanage | clazzList / arrangeClazzList |
| `/ark/app-goods/clazzEncyclopedia` | 班级大全 | gaotu-fe-goodsmanage | — |
| 学员详情页 AI 分析 tab（GAIA 微组件，非独立路由） | AI 分析 / 意向预测 | aianalysisinformations | — |
| `/fe/sketchpad/projectManage` | 问卷/CDS 平台 · 项目管理 | sketchpad | — |
| `/gps/prism/groupList` | GPS 我的组 | prism | — |
| `/gps/prism/studentList` | GPS 学员花名册 | prism | — |
| `/gps/prism/operation/{leave,reschedule,transfer}` | GPS 请假/调课/转班 | prism | — |
| `/gps/prism/clazzList` | GPS 我的班级 | prism | — |
| `/gps/distribution/student-assignment` | GPS 学员分配 | gps-distribution | — |
| `/gps/distribution/teacher-assignment` | GPS 老师分配 | gps-distribution | omo / one-to-one |
| `/gps/ces-teach/product-line` | GPS 产品线 | ces-teach | — |
| `/gps/ces-teach/category-master-data` | GPS 门类主数据/价值管理 | ces-teach | 客户价值(type=1) / 产品包装(type=2) |
| `/gps/app-operation/clazzManageNew/list` | GPS 班级管理 | gps-operation | — |
| `/gps/app-operation/arrangeResult` | GPS 排课结果 | gps-operation | — |
| `/gps/app-finance/mainManagement` | GPS 企业主体管理 | ecommerce-fe-finance | — |
| 企微侧边栏（AI途途，企微客户端 webview 内嵌，非独立路由） | [登录身份与写跟进链路](企微侧边栏/侧边栏登录身份与写跟进链路.md) | 未核实（壳FE；内容页=cronus StudentProfile） | — |

| `/bigAlarm/appMonitor/alarm` | [青舟应用告警](qingzhou/appMonitor/alarm/_page.md) | qingzhou | 8 个 tab 已查看，查询接口已抓包 |
| `/bigAlarm/appMonitor/gapm` | [GAPM 实时性能与上下游链路](qingzhou/appMonitor/gapm/_page.md) | qingzhou | [按接口查上游调用方/其他使用方](qingzhou/appMonitor/gapm/upLink.md)；性能/上下游/trace 已抓包 |

## 数据平台（非页面条目）

| 主题 | 文件 |
|---|---|
| 天工2 数仓：任务类型 / 执行机制 / 代码从「资源管理」上传 / 续班·退费分层原因数据链 | [数据平台/天工数仓任务与代码.md](数据平台/天工数仓任务与代码.md) |

## 后端系统（非页面条目）

| 主题 | 文件 |
|---|---|
| 业绩归因系统：判单链路 / 判单开关 / 三层策略 / 存储 / 已知坑 / 已核口径 | [业绩归因/业绩归因系统全景与判单链路.md](业绩归因/业绩归因系统全景与判单链路.md) |
| 续班/扩科「科目」字段口径（大班续班 · 小班续班：在读/续班/扩科/系列课/专题课/预报名/预售；源表·计算·ML·口径差异） | [续班科目/大班与小班续班科目字段口径.md](续班科目/大班与小班续班科目字段口径.md) |
| 续班推荐业务逻辑（纯续/扩科/推荐排除：三类定义·推荐排除解决什么·在读口径·展示 vs 排除口径不一致） | [续班科目/续班推荐业务逻辑（纯续-扩科-推荐排除）.md](续班科目/续班推荐业务逻辑（纯续-扩科-推荐排除）.md) |
| 续班商品链路：C 端/B 端/下单接口清单 + **新增商品类型（如膨胀券 8014）改哪些接口** | [续班商品/续班商品链路接口清单.md](续班商品/续班商品链路接口清单.md) |

| 青舟/轻舟告警：死信阈值 / 告警屏蔽 / 告警暂停 / 创建人追溯 | [告警屏蔽与暂停排查](青舟告警/告警屏蔽与暂停排查.md) |

## tab 文件模板

```md
# <页面> / <tab 中文名>（<tabKey>）

## 定位
| 项 | 值 |
|---|---|
| tab URL | ... |
| 前端仓库 | ... |
| 页面组件 | ... |
| tab 组件 | ... |
| 后端主服务 | ... |

## 接口清单
| 触发 | 前端方法 | 前端调用路径 | 前端代码位置 | 后端服务 | 后端 path | 接口名 | 说明 |
|---|---|---|---|---|---|---|---|

## 关键字段（可选）
- ...

## 排查提示
- <症状> → <看哪个接口>

## 青舟接口详情页
- [METHOD /path](url)
```

## 列含义

| 列 | 含义 |
|---|---|
| 触发 | 何时调：进页面 / 筛选 / 翻页 / hover / 点击 / 保存 |
| 前端调用路径 | 前端代码里写的路径（`request('...')`），**不是**后端路径 |
| 前端代码位置 | 该调用所在的文件（排查前端用） |
| 后端服务 | 青舟 appId（= 后端服务名），如 `student-center` |
| 后端 path | 后端 Controller 路径（青舟接口文档里的 path） |
| 接口名 | 青舟接口文档里的中文名 |

## 怎么用（查工单）

1. 拿到页面地址 → 去掉基座前缀，得到 `<仓库>/<页面>/<tabKey>`。
2. 打开对应 tab 文件，看「接口清单」。
3. 或直接读 `index.json`（机读），按页面/接口名/path 检索。
4. 需要字段/入参 → 用青舟 apidoc 查 `interfaceId`（详情页链接已附）。

## 维护方式

- 数据来源：**前端仓库静态代码**（找 `request()` / `@/services/*`）+ **青舟 apidoc**（补后端服务/path/接口名）。
- 前端仓库：`/Users/gaotu/IdeaProjects/WebProject/<repo>`（cronus / epic / boss-counselor…）。
- 前端仓库不知道地址：青舟 `getAllServiceCode` 模糊搜（前端服务多叫 `gaotu-fe-<名>`，`qingzhou_find_service_code` 只做精确匹配会漏），再 `qingzhou_get_service_info` 取 `gitlabUrl` / `gitCloneCmd`（GitLab 未登录也能 clone）。
- 青舟 apidoc CLI：`python3 ~/.claude/skills/qingzhou-apidoc-url/apidoc.py search -i <关键词>`。

## 注意

- 以 `master` 分支代码为准；test 环境可能跑功能分支，接口可能有出入。
- 共享组件（`@/components/*`）的接口被多页面复用，本库只记页面自有/直连的接口，公共组件接口后续单独归档。
- 后端路径由前端 `request` 路径 + 网关路由推导；网关前缀见各服务（如 `component/student-center` → `student-center`）。

## 操作手册

- [[Agent Kit 知识库操作手册]]
