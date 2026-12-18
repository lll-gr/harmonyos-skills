# Quality Gate

回复前必须通过：

- [ ] 已完成触发判断与问题分类
- [ ] 已读取 `reference/INDEX.md`（排障类还需读取 `reference/TROUBLESHOOTING_INDEX.md`）
- [ ] 若命中账号专题，已优先用 Read 加载 `harmonyos-ascf-login/SKILL.md` 并回收其结论到 knowledge 输出
- [ ] 若登录走 mock 对接后台扩展路径，收尾已包含「真实环境修改清单」及用户工程内 mock 占位位置
- [ ] 若命中排障专题，已加载 `harmonyos-ascf-troubleshooting/SKILL.md`
- [ ] 若命中隐私专题，已加载 `harmonyos-ascf-privacy/SKILL.md`，并读取隐私托管与隐私 API 文档
- [ ] 若实现隐私接入，已核对 JSON 回调解析、查询成功字段校验、异常时不误放行业务，以及查询/事件交错时的状态与重复初始化处理
- [ ] 若涉及隐私与登录/定位衔接，已确认业务启动顺序且未将隐私同意当作具体权限授权；未新增自定义或重复隐私弹窗
- [ ] 隐私专题的控制台待办、已验证场景和未验证项已明确说明
- [ ] 若命中消息推送专题，已加载 `harmonyos-ascf-message-subscription/SKILL.md` 并按消息类型读取对应依据
- [ ] 若实现订阅通知，已核对真实模板、一次最多 3 个和各模板 accept/reject/ban/filter 状态，未把接口 success 当作全部订阅同意
- [ ] 若涉及 Token 或服务动态，已核对版本、字段与权益，未混用登录 code、服务动态 code、AAID 和 Push Token
- [ ] 消息专题已分开说明端侧接入、服务端发送与真机接收结果，云侧待办和未验证项明确
- [ ] 产出 3-5 条可执行步骤
- [ ] 给出明确结论，不泛泛而谈
- [ ] 使用 >=2 个 `reference/*.md` 引用，但无需输出
- [ ] reference 无直接结论时，明确说明并给出替代路径与补充信息清单

## 排障附加闸门

- [ ] 按“环境 -> 配置 -> 代码 -> 工具链”顺序给建议
- [ ] 给出最小复现与验证动作
- [ ] 若报错为 `ReferenceError` / `is not defined`，已检查对应 `.hxml` 与 `.js` 是否配套
- [ ] 若涉及按钮或页面事件，已用本地 `reference/常用事件使用方式.md`、`reference/button.md`、`reference/Page.md` 核对事件绑定语法与方法定义
