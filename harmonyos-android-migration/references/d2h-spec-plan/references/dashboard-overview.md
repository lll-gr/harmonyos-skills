# 总览板块与分析通知

看板总览采用四层：状态总览；当前任务 / Spec / 功能摘要；安卓工程 / 环境检查；阻塞与准备缺口。总览不展开完整清单。新增“工程与环境”分页承接代码统计、技术栈、SDK/SO、工具和完整阻塞；分层交付放在规格分页。功能/任务来源保持 F/P/E，不在项目摘要中再建一份任务表。信息少的板块并排，正在实施或记录进行中的分析可显示活动动画；动画不作为百分比或 worker 在线证明，过期快照暂停动画，尊重系统减少动态效果设置。

## 导出

```bash
python3 <skill>/scripts/spec_runtime.py dashboard \
  --plan <pages.json> --features <features.json> --execution <execution.json> \
  --overview <migration-root>/.migration/dashboard/overview.json \
  --analysis-progress <run-directory>/analysis.jsonl \
  --output <same-plan-directory>/dashboard.html
```

两个新参数均可省略。缺少摘要时对应板块显示未采集，不猜代码量、技术栈、依赖或预检结果。缺少分析文件时不显示假进度。导出命令不运行分析或预检；实时浏览仍由 CLI 调用导出逻辑并提供同源快照端点。

## overview.json：d2h-overview/v1

摘要是可重建的报告视图，不是 Facts、功能计划或执行账本。主 Agent 从实际工具产物和已核验配置归并；把事实来源与迁移处置理由分开。

- schema 固定 d2h-overview/v1，generated_at 为带时区 ISO8601，source_revision 记录实际源版本，candidate 可选且用于失效判断。
- sources 数组：source_id、path（绝对报告/配置文件路径）、sha256（文件字节 SHA256）。代码块和每个条目用非空 source_refs 引用这些 ID。导出检查文件身份；文件丢失/改变或绑定候选变化会标记摘要过期，不自动把旧工具 PASS 当当前通过。
- code 可省略/null；存在时有 files、lines（非负整数或 null）、method（统计口径）、languages（name/files/lines）、source_refs。
- tech_stack 数组：name、version/scope（可选）、source_refs。语言、UI、框架、存储、架构和构建工具按真实配置列出，不根据目录名猜。
- dependencies 数组：name、kind=sdk/so/library、platform（可选）、provision=self-build/provide-binary/platform-sdk/replace/unknown、status（准备情况文字）、reason（迁移处置依据）、source_refs。
- tools 数组：name、status=passed/failed/missing/unknown、version/message（可选）、source_refs。版本输出可执行、版本范围合规、目标 SDK 可用、签名就绪及设备可用分别核验，不以 Node/Git 可执行代替 HarmonyOS 预检。

SO 信息需核对 Gradle/CMake/OHPM、ABI/架构、源文件或供应商产物。self-build 表示拟基于现有源码适配编译，不表示已编译成功；provide-binary 必须说明缺哪一目标平台/架构产物。Android .so 存在不能视为 HarmonyOS 可用，无法判定时用 unknown，写清缺口。SDK 的源码声明与本机已安装也分开。

代码统计可执行只读辅助程序：

```bash
python3 <skill>/scripts/collect_code_metrics.py --project <source-project>
```

stdout 为 d2h-code-metrics/v1。统计已知源码扩展的 LF 物理行数，包含空行/注释，跳过符号链接和报告列出的生成/依赖目录；不等于有效代码量、功能量或完成度。--exclude-dir 可重复传入，显式替换默认排除目录。unreadable_files 非空时必须显示降级，不把漏计称作完整统计。保存实际报告后，在 overview.code 复制 code 部分并添加 source_refs，不改写原始报告。

## AppGraph 事件

appgraph build/spec-analysis 的 --progress-file 输出 appgraph-progress/v1 NDJSON。每个运行使用新文件，run_id 相同、sequence 从 1 连续；只有换行完成的记录才消费，追加中的末尾半行忽略。中间格式错误、序号缺口或混入其他 run 不静默吞掉，导出失败保留原 HTML。

total=null 是总量未知，不算百分比；phase/status 为具体阶段通知。analysis.completed 是整个选用命令结束，warning/unresolved 不因此消失；没有 terminal 不能默认完成。超过 30 秒没有新通知显示暂无新事件并暂停活动动画，不宣称进程已死亡。SIGKILL/宿主失联的判断仍需 CLI 观察进程或心跳。

该分析记录独立于迁移 candidate，不修改已验收状态。主 Agent 显示 source project/run_id/更新时间，避免将其他项目或历史运行冒充当前分析。

## 四层展示口径

阶段条使用分析事件、已有清单/Spec 和当前执行派生值；已有产物不等于人工确认或验收完成。Review 未持久化人工结果时保持待复核。总用时及缺少起止记录的阶段用时显示未记录，不累加并行任务耗时或用文件修改时间补造。分析用时仅为最近接入运行的 elapsed_ms（复用图烟测不代表首次完整分析耗时）。

snapshot.timing.task_started_at 只投影正在执行成员最后一次 start 事件；页面显示起点至 captured_at 的本次派发跨度，不是净工作时长。离线快照不继续累计，在线刷新后更新；总用时仍需后续明确的项目生命周期记录。

Spec 摘要的完成采用当前有效验收，进行中采用 running。功能完成采用所有未排除范围通过；功能进行中为关联任一 running Spec 且该功能尚未全部完成。总数保留清单所有项，存在排除项时提示统计口径。

overview.blockers 为可选数组，每项有 name、category、status=open/resolved、reason、action（可选）及非空 source_refs。用于闭源 SDK/SO、平台接入、App ID / 签名 / 权限等明确缺口；不放凭据本身。dependencies 可用显式 blocking=true 表明阻塞及 action；provide-binary 不自动视为阻塞。总览合并这些记录、失败/缺失工具、任务 external_blockers 和工作包 readiness_gaps，至多显示三条，详情列全。不把正常未完成的 requires 前置一概当外部阻塞。

## feature-list-analysis 接入

`dashboard --feature-analysis <inventory.json>` 读取新功能清单（兼容旧 feature-analysis.json），要求 features.json 绑定其绝对路径、字节哈希和全部功能行。清单阶段/逐仓实现与证据在分析分页展示；总览功能进度仍按规划与 Spec 派生。技术栈、SDK/SO 和 user_inputs 为报告视图，不自动认定适配产物已可用。--overview 可补充实测代码量和工具；已解决的待办需同报告绑定的 blockers 覆盖。详见 feature-list-analysis/references/spec-handoff.md。
