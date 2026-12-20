# RFC：Smart Object × Agent 工具协议（v0.1 最小落地稿）

日期：2026-12-20 · 状态：Draft，附可运行参考校验器 · 范围：Agent 工具与环境交互的运行时契约

本 RFC 不替代 MCP、OpenAPI 或 function calling 的传输与参数 schema，而是在其上补一层 **Smart Object profile**：把“工具存在”推进到“这个行动者此刻能否操作这个对象、谁在占用、执行后世界如何变化、失败后如何恢复”。

配套文件：`projects/agent-bt-loop-demo/protocol/example_catalog.json`、`example_instances.json`、`protocol_check.py`。

## 1. 动机与游戏 AI 原型

MCP / OpenAPI / function calling 解决“参数长什么样、如何传输调用”，却没有回答“当前实例是否可用、能否被这个行动者使用、谁在占用、调用后发生什么、失败能否回滚”。游戏 AI 在帧预算与可信行为约束下，已用四类原语处理这些问题：

| 游戏 AI 原型 | 关键机制 | 迁移到 Agent 协议 |
| --- | --- | --- |
| The Sims Smart Objects | 物件自身携带交互、槽位、条件、状态与效果；NPC 按需求选择物件，而非写死步骤 | 工具目录即智能物件库：每个 affordance 声明 `preconditions`、`effect`、`lease`；模型只选择可用交互 |
| Smart Terrain | 区域/位置携带资源、容量、前置条件与占用；行动者先找地点再使用 | 机器、端口、仓库、测试环境作为“环境槽位”实例，通过 `lease + TTL` 占用与释放 |
| Affordance | 可用性是“对象 × 行动者能力”的关系，且必须可被感知；存在但不可感知等于假 affordance | 运行时按 actor 权限、实例状态、观测时效动态过滤工具；不向模型暴露当前不可用的 affordance |
| UE AIPerception + Blackboard + EQS + BT | 感知归一为事实，黑板共享工作态，EQS 对候选打分，行为树执行；黑板快照支持回滚 | `observation` 记录来源/时间/TTL/置信度，runtime state 存工作态，selector 只做候选过滤与打分，`invoke` 做状态校验与回滚；EQS 不替代计划器 |

核心判断：智能物件解决“对象自描述”，smart terrain 解决“槽位占用”，affordance 解决“行动者相关性”，Blackboard/EQS 解决“观测、共享状态与候选选择”。四者合起来，才是可执行的工具协议。

## 2. 与现有 Agent 工具协议对比

| 维度 | MCP tool schema | OpenAPI / function calling | 本 RFC 补充 |
| --- | --- | --- | --- |
| 调用参数 | `name`、`description`、`inputSchema`；较新规范另有 `outputSchema`、`annotations`、`structuredContent` | OpenAPI 用 `operationId`、`parameters`、`requestBody`；function calling 用 `name/description/parameters` | 复用 JSON Schema，不重造参数层 |
| 权限 | 由 server / transport / 实现自行处理 | `securitySchemes` / `security` 声明鉴权方式 | 运行时从已认证上下文取得 actor，条件可引用 `actor.permissions`；不接受模型自报权限 |
| precondition | 无运行时前置条件字段；annotations 只是提示 | 无实例级运行时 guard；只声明接口与安全要求 | `preconditions[]`：对 actor、实例 state、观测 freshness 的确定性检查 |
| effect | `readOnlyHint` / `destructiveHint` 是提示，不是可验证世界差分 | `responses` 描述返回载荷，不描述世界状态变化或回滚 | `effect.changes`、`postconditions`、`rollback.strategy`，执行后验证 |
| 占用 / lease | 无标准 TTL、占用者、fencing token | 无实例锁定或占用语义 | `lease.mode/scope/resource/ttl_ms/fencing_token/on_expiry` |
| 动态可用性 | 工具列表通常相对静态，返回结果不统一表达“当前不可用” | 操作目录通常静态 | selector 按 actor × instance × observation × lease 动态过滤 |
| 观测 / 置信度 | `content` / `structuredContent` 无统一 freshness、confidence、来源字段 | 无统一观测时效模型 | `observation.source/observed_at/ttl_ms/confidence/covers` |
| 失败语义 | `isError` + 内容；错误结构由实现自定义 | HTTP 状态码 / 业务 code；是否重试、是否已产生副作用不统一 | `error.code/phase/retryable/world_changed/retry_after_ms/details` |

MCP 与 OpenAPI 都在持续演进；这里比较的是它们的**核心契约定位**，而非某个版本的字段全集。缺口可归纳为六项：

1. **precondition**：没有标准字段表达“调用前必须满足什么”，只能在实现里硬编码或靠提示词。
2. **effect**：没有机器可校验的预期世界差分与回滚策略；readOnly/destructive 只是提示。
3. **lease / lock**：没有“先占用、再执行、后释放”的排他语义、TTL 与过期后防旧持有者写入的 fencing token。
4. **动态可用性**：没有统一方式表达同一工具在不同实例、不同行动者、不同状态下为何可用或不可用。
5. **观测 / 置信度**：没有统一字段表达事实来源、采集时间、TTL 与置信度，旧观察容易被当成现况。
6. **失败语义**：缺少结构化 `phase`、`retryable`、`world_changed`、`retry_after_ms`，调用方无法区分“没做”“做了一半已回滚”“世界已改变”。

落地方式：保持 MCP / OpenAPI 作为传输与发现层，把本规范作为 sidecar 注册表或扩展元数据（如 MCP `_meta`、OpenAPI `x-` extension）附加到同一工具标识上。

## 3. 最小字段规范（v0.1）

对象分三层：**目录（静态声明）**、**实例（当前状态与观测）**、**租约/调用返回（运行时状态）**。v0.1 只支持单实例排他租约（`exclusive`）或无租约（`none`）；共享锁与多资源原子租约留待后续。

| 层级 | 必填字段 | 说明 |
| --- | --- | --- |
| Tool / Smart Object | `id`、`version`、`object_type`、`title`、`description`、`input_schema`、`output_schema`、`preconditions`、`effect`、`lease`、`failure_semantics` | 一个条目描述一个 affordance；同一 `object_type` 可有多个工具 |
| Precondition | `fact`（`actor.*` / `state.*`）、`op`（`eq / ne / in / contains / fresh`）、`value`（非 fresh）、`min_confidence`（fresh）、`reason` | 白名单操作，不做任意表达式求值；按顺序检查，返回首个失败 |
| Effect | `kind`（`mutating / read_only`）、`changes[]`（`op: set / increment`、`path`、`value` 或 `by`）、`postconditions[]`、`rollback.strategy`（`snapshot / none`） | `postconditions` 在执行后校验；`mutating` 强制 snapshot 回滚 |
| Lease | `mode`（`exclusive / none`）、`scope`（`instance`）、`resource`（`${instance_id}`）、`ttl_ms`、`renewable`、`fencing_token`、`on_expiry`（`revoke`） | 同一资源同时只允许一个持有者；TTL 到期回收；token 单调递增 |
| Instance | `id`、`object_type`、`state`、`observation`、`leases` | 实例状态以运行时权威存储为准，不采信模型自报状态 |
| Observation | `source`、`observed_at`、`ttl_ms`、`confidence`、`covers[]` | `fresh` 条件要求该 state 字段在 `covers` 中、未超 TTL、置信度达标 |
| Active Lease | `resource`、`holder`、`fencing_token`、`acquired_at`、`expires_at`、`ttl_ms` | `expires_at = acquired_at + ttl_ms`；`now >= expires_at` 即过期 |
| Failure Return | `ok=false`、`call_id`、`tool`、`instance_id`、`phase`、`error{code,message,retryable,world_changed,retry_after_ms?,details?}`、`lease` | `phase ∈ validate / precheck / lease / recheck / execute` |

工具/智能物件描述（完整可运行版本见 `example_catalog.json`）：

```json
{
  "id": "workspace.apply_patch",
  "version": "1.0.0",
  "object_type": "workspace.repo",
  "title": "Apply patch to one repo file",
  "description": "Mutating affordance: modify one file under an exclusive instance lease.",
  "input_schema": {
    "type": "object",
    "required": ["path", "unified_diff"],
    "properties": {
      "path": {"type": "string", "minLength": 1},
      "unified_diff": {"type": "string", "minLength": 1}
    },
    "additionalProperties": false
  },
  "output_schema": {
    "type": "object",
    "required": ["path", "changed", "revision"],
    "properties": {
      "path": {"type": "string"},
      "changed": {"type": "boolean"},
      "revision": {"type": "integer"}
    }
  },
  "preconditions": [
    {"fact": "actor.permissions", "op": "contains", "value": "repo.write", "reason": "actor lacks repo.write"},
    {"fact": "state.writable", "op": "eq", "value": true},
    {"fact": "state.branch_protected", "op": "eq", "value": false},
    {"fact": "state.clean", "op": "eq", "value": true},
    {"fact": "state.clean", "op": "fresh", "min_confidence": 0.8}
  ],
  "effect": {
    "kind": "mutating",
    "changes": [
      {"op": "increment", "path": "state.revision", "by": 1},
      {"op": "set", "path": "state.clean", "value": false}
    ],
    "postconditions": [{"fact": "state.clean", "op": "eq", "value": false}],
    "rollback": {"strategy": "snapshot"}
  },
  "lease": {
    "mode": "exclusive",
    "scope": "instance",
    "resource": "${instance_id}",
    "ttl_ms": 30000,
    "renewable": true,
    "fencing_token": true,
    "on_expiry": "revoke"
  },
  "failure_semantics": {
    "retryable": ["LEASE_BUSY", "OBSERVATION_STALE", "LOW_CONFIDENCE"],
    "non_retryable": ["SCHEMA_INVALID", "PERMISSION_DENIED", "PRECONDITION_FAILED", "STALE_FENCING_TOKEN", "POSTCONDITION_FAILED", "EXECUTION_FAILED", "ROLLBACK_FAILED"],
    "on_partial_effect": "rollback"
  }
}
```

字段规则：

- `fresh` 判定：`0 <= now - observed_at <= ttl_ms`，目标 state 字段包含在 `covers` 中，且 `confidence >= min_confidence`；任一不满足分别返回 `OBSERVATION_STALE` 或 `LOW_CONFIDENCE`。
- 租约判定：`now >= expires_at` 时按 `on_expiry=revoke` 回收；每次成功获取或重新获取后 `fencing_token` 单调递增；释放或提交时校验 `holder + fencing_token`，不匹配返回 `STALE_FENCING_TOKEN`。
- `world_changed` 只能由运行时在快照比对/回滚校验后填写，调用方与模型不得自行推断或覆盖。

实例状态与观测（完整版本见 `example_instances.json`）：

```json
{
  "id": "repo:agent-bt-loop-demo",
  "object_type": "workspace.repo",
  "state": {
    "readable": true,
    "writable": true,
    "branch_protected": false,
    "clean": true,
    "revision": 7,
    "test_runner_ready": true
  },
  "observation": {
    "source": "fs_probe",
    "observed_at": "2026-12-20T10:00:00Z",
    "ttl_ms": 5000,
    "confidence": 0.98,
    "covers": ["readable", "writable", "branch_protected", "clean", "revision", "test_runner_ready"]
  },
  "leases": []
}
```

一次活跃占用（TTL 由 `ttl_ms` 推导 `expires_at`）：

```json
{
  "resource": "repo:agent-bt-loop-demo",
  "holder": "agent:writer-a",
  "fencing_token": 3,
  "acquired_at": "2026-12-20T10:00:02Z",
  "expires_at": "2026-12-20T10:00:32Z",
  "ttl_ms": 30000
}
```

失败返回（示例为租约冲突，`world_changed=false` 表示尚未产生副作用）：

```json
{
  "ok": false,
  "call_id": "call-0004",
  "tool": "workspace.apply_patch",
  "instance_id": "repo:agent-bt-loop-demo",
  "phase": "lease",
  "error": {
    "code": "LEASE_BUSY",
    "message": "exclusive lease held by agent:writer-a",
    "retryable": true,
    "world_changed": false,
    "retry_after_ms": 500,
    "details": {
      "resource": "repo:agent-bt-loop-demo",
      "holder": "agent:writer-a",
      "expires_at": "2026-12-20T10:00:32Z"
    }
  },
  "lease": null
}
```

失败码与语义：

| code | phase | retryable（本例） | world_changed | 含义 |
| --- | --- | --- | --- | --- |
| `SCHEMA_INVALID` | validate | false | false | 参数缺失、类型错误或出现未声明字段；尚未获取租约 |
| `PERMISSION_DENIED` | precheck | false | false | 已认证 actor 缺少所需权限 |
| `PRECONDITION_FAILED` | precheck / recheck | false | false | 权限之外的状态前置条件不满足，如不可写、受保护分支、工作区脏 |
| `OBSERVATION_STALE` | precheck / recheck | true | false | 观测超过 TTL 或未覆盖目标状态字段；刷新观测后可重试 |
| `LOW_CONFIDENCE` | precheck / recheck | true | false | 观测置信度低于阈值；重新探测后可重试 |
| `LEASE_BUSY` | lease | true | false | 排他租约被占用；按 `retry_after_ms` 退避 |
| `STALE_FENCING_TOKEN` | lease / release / execute | false | 视阶段 | 持有者或 fencing token 不匹配；必须重新获取租约，不得继续写入 |
| `EXECUTION_FAILED` | execute | 按工具声明 | false（回滚成功时） | 执行器异常；先恢复快照再返回 |
| `POSTCONDITION_FAILED` | execute | false | false（回滚成功时） | 实际效果不符合契约，视为假 affordance；回滚并隔离该版本 |
| `ROLLBACK_FAILED` | execute | false | true | 回滚失败，调用方必须告警并人工介入 |

## 4. 运行时流程与校验伪代码

流程：**选择 → 校验参数 → 检查前置 → 原子占用 → 占用后复检 → 快照与执行 → 校验效果 → 释放；失败则回滚并释放**。选择结果只是建议，`acquire_lease` 才是权威仲裁；前置检查在占用前后各做一次，关闭检查与占用之间的 TOCTOU 窗口。

```python
def select(tool):
    candidates = [obj for obj in query(tool.object_type)
                  if preconditions_ok(tool, actor, obj, now) and lease_free(tool, obj)]
    return score(candidates)  # EQS / Utility 仅排序；不替代计划器

def invoke(tool_id, instance_id, args, actor, now):
    tool = catalog[tool_id]
    validate_schema(tool.input_schema, args)

    pre = check_preconditions(tool, actor, store[instance_id], now)
    if not pre.ok:
        return fail(pre.code, phase="precheck", observation=observe(instance_id))

    lease = acquire_lease_atomic(tool.lease, instance_id, actor.id, now)  # CAS + TTL + token
    if not lease.ok:
        return fail("LEASE_BUSY", phase="lease", retry_after_ms=500)

    snapshot = None
    try:
        if not check_preconditions(tool, actor, store[instance_id], now).ok:
            release_lease(lease.resource, actor.id, lease.fencing_token)
            return fail("PRECONDITION_FAILED", phase="recheck")

        snapshot = store.snapshot(instance_id)
        result = execute(tool_id, args, lease.fencing_token)  # 旧 token 无法提交
        store.apply(tool.effect.changes, instance_id)
        verify_postconditions(tool.effect.postconditions, store[instance_id])
        release_lease(lease.resource, actor.id, lease.fencing_token)
        return ok(result, lease, phase="done")
    except Exception as exc:
        rollback_ok = restore_snapshot(snapshot) if tool.effect.rollback.strategy == "snapshot" else False
        release_lease(lease.resource, actor.id, lease.fencing_token)
        return fail(code_for(exc), phase="execute", world_changed=not rollback_ok)
```

## 5. 边界与不安全场景

| 风险 | 失效方式 | 必做控制 | v0.1 边界 |
| --- | --- | --- | --- |
| 越权 | 模型伪造 `actor.permissions`、注入任意条件表达式、路径穿越 | actor 从已认证上下文取得；条件只允许 `actor.*` / `state.*` 与白名单 op；路径归一化 + 允许列表；权限由服务端判定 | 不支持任意表达式语言；权限模型由宿主提供 |
| 脏状态 | 过期观测误称 clean、写一半失败、成功后未刷新观测导致误用 | TTL + confidence + covers；成功后更新或失效观测；snapshot + postcondition 校验；写后 `clean=false` 自动隐藏变更 affordance | 仅内存快照；真实环境需事务/文件快照实现 |
| 并发抢占 | 两个行动者同时通过前置检查；租约过期后旧持有者继续提交；用户中断正在 Running 的任务 | 原子 acquire；TTL 回收；单调 fencing token；占用后复检；中断走回滚/释放；`LEASE_BUSY` 携带 `retry_after_ms` | 单进程租约；无跨机共识，多资源原子锁未实现 |
| 假 affordance | 目录声称可写但执行器恒失败；postcondition 与真实效果不符；工具列表长期陈旧 | 动态可用性由运行时状态生成；固定 `version`；执行后验证 postcondition；反复不符则隔离版本并告警 | 参考脚本验证 postcondition，未含熔断/隔离策略 |
| 不可回滚副作用 | 外部 API、发信、支付等无法用本地快照恢复 | 工具显式声明 `on_partial_effect=report_only` 或补偿动作；非幂等调用禁止盲重试；返回真实 `world_changed` | 示例仅仓库状态；外部副作用不在本次实现内 |
| 租约泄漏 / 饥饿 | 持有者崩溃未释放；长任务超过 TTL；高优先级任务持续抢占 | 设置 TTL 上限与心跳续租；过期自动 revoke；关键任务排队或预留；抢占前询问/取消 | 脚本采用按需惰性回收；无公平队列与心跳续租实现 |

## 6. 最小测试清单与实测

- **静态 schema**：必填字段、重复 `id`、未知 `object_type`、非法 op、mutating 缺少回滚、exclusive 缺少 TTL / fencing token。
- **选择与前置**：权限不足、不可写、受保护分支、工作区脏、`fresh` 覆盖字段缺失、仅合格候选入选。
- **观测**：TTL 过期、`observed_at` 在未来、低置信度、字段未包含于 `covers`。
- **租约**：排他冲突、错误 holder/token 释放、TTL 到期回收、fencing token 单调递增、成功与失败路径都释放租约。
- **执行与回滚**：schema 失败不占租约；成功应用 effect 并释放；写后动态隐藏 mutating affordance 而保留 read-only；执行器异常恢复快照；postcondition 不符恢复快照。
- **对抗用例**：模型伪造 actor 权限、路径穿越、假 affordance 目录、双击并发 acquire、过期持有者提交。

`protocol_check.py` 自动覆盖以下清单中的 15 项核心路径；其余项作为接入真实环境时的补测项。运行命令与真实输出（2026-12-20）：

```text
python projects/agent-bt-loop-demo/protocol/protocol_check.py
```

```text
SMART OBJECT PROTOCOL CHECK | protocol=smart-object-rfc/0.1
PASS | catalog schema | 2 tools, ids=['workspace.apply_patch', 'workspace.read_file']
PASS | instance schema | 2 instances, ids=['repo:agent-bt-loop-demo', 'repo:readonly-mirror']
PASS | selection | fresh, clean, permitted candidate only | tool=workspace.apply_patch eligible=['repo:agent-bt-loop-demo']
PASS | precondition | actor without repo.write denied | code=PERMISSION_DENIED
PASS | precondition | readonly and protected instance rejected | code=PRECONDITION_FAILED fact=state.writable
PASS | observation | expired TTL rejected | code=OBSERVATION_STALE age_ms=8000 ttl_ms=5000
PASS | observation | low-confidence observation rejected | code=LOW_CONFIDENCE confidence=0.4
PASS | lease | second holder rejected with LEASE_BUSY | holder=agent:writer-a token=1 retry_after_ms=500
PASS | lease | token-checked release and fencing increment | first_token=1 next_token=2
PASS | lease | TTL expiry revokes old holder and bumps fencing token | ttl_ms=30000 token=1->2
PASS | invoke | declared effect applied and lease released | revision=7->8 clean=true->false call_id=call-0001
PASS | dynamic availability | dirty repo hides mutation, keeps read affordance | apply_patch=[] read_file_ok=True
PASS | validation | missing argument rejected before lease | code=SCHEMA_INVALID
PASS | rollback | executor failure restores snapshot and releases lease | code=EXECUTION_FAILED revision=7 clean=true
PASS | fake affordance | postcondition mismatch rolls back | code=POSTCONDITION_FAILED snapshot_restored=true
TOTAL 15 checks PASSED | exit 0
```

限制：参考脚本是单进程内存模型，只覆盖 JSON Schema 子集、单实例排他租约与简化快照；未覆盖分布式锁、多资源事务、共享锁、真实 MCP/OpenAPI 绑定、外部不可回滚副作用补偿，也未做跨进程并发压力测试。
