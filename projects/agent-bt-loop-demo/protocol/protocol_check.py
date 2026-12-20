from __future__ import annotations

import copy
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CATALOG_PATH = ROOT / "example_catalog.json"
INSTANCES_PATH = ROOT / "example_instances.json"
PROTOCOL = "smart-object-rfc/0.1"
ALLOWED_OPS = {"eq", "ne", "in", "contains", "fresh"}
ALLOWED_LEASE_MODES = {"exclusive", "none"}
ALLOWED_FAILURE_CODES = {
    "SCHEMA_INVALID",
    "PERMISSION_DENIED",
    "PRECONDITION_FAILED",
    "OBSERVATION_STALE",
    "LOW_CONFIDENCE",
    "LEASE_BUSY",
    "STALE_FENCING_TOKEN",
    "POSTCONDITION_FAILED",
    "EXECUTION_FAILED",
    "ROLLBACK_FAILED",
}
NOW = datetime(2026, 12, 20, 10, 0, 2, tzinfo=timezone.utc)
PASSED = []


class ProtocolFailure(Exception):
    def __init__(self, code, message, details=None, retry_after_ms=None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}
        self.retry_after_ms = retry_after_ms


def parse_ts(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def iso_ts(value):
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def load_json(path):
    with path.open("r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_condition(condition, allow_fresh=True):
    require(isinstance(condition, dict), "condition must be an object")
    fact = condition.get("fact")
    require(isinstance(fact, str) and fact.startswith(("actor.", "state.")), "condition fact must be actor.* or state.*")
    op = condition.get("op")
    require(op in ALLOWED_OPS, f"unsupported condition op: {op}")
    if op == "fresh":
        require(allow_fresh, "fresh condition is not allowed in postconditions")
        require(isinstance(condition.get("min_confidence", 0), (int, float)), "min_confidence must be numeric")
    else:
        require("value" in condition, f"condition op {op} requires value")


def validate_catalog(doc):
    require(doc.get("protocol") == PROTOCOL, f"protocol must be {PROTOCOL}")
    tools = doc.get("tools")
    require(isinstance(tools, list) and tools, "tools must be a non-empty list")
    seen = set()
    object_types = set()
    required_fields = {
        "id",
        "version",
        "object_type",
        "title",
        "description",
        "input_schema",
        "output_schema",
        "preconditions",
        "effect",
        "lease",
        "failure_semantics",
    }
    for tool in tools:
        require(isinstance(tool, dict), "tool must be an object")
        missing = sorted(required_fields - set(tool))
        require(not missing, f"tool missing fields: {missing}")
        tool_id = tool["id"]
        require(tool_id not in seen, f"duplicate tool id: {tool_id}")
        seen.add(tool_id)
        object_types.add(tool["object_type"])
        for schema_name in ("input_schema", "output_schema"):
            schema = tool[schema_name]
            require(isinstance(schema, dict) and schema.get("type") == "object", f"{tool_id}.{schema_name} must be an object schema")
            props = schema.get("properties")
            require(isinstance(props, dict) and props, f"{tool_id}.{schema_name}.properties must be non-empty")
            required_args = schema.get("required", [])
            require(isinstance(required_args, list), f"{tool_id}.{schema_name}.required must be a list")
            require(all(name in props for name in required_args), f"{tool_id}.{schema_name}.required references unknown property")
        preconditions = tool["preconditions"]
        require(isinstance(preconditions, list) and preconditions, f"{tool_id} needs preconditions")
        for condition in preconditions:
            validate_condition(condition)
        effect = tool["effect"]
        require(effect.get("kind") in {"mutating", "read_only"}, f"{tool_id}.effect.kind is invalid")
        changes = effect.get("changes")
        postconditions = effect.get("postconditions")
        require(isinstance(changes, list) and isinstance(postconditions, list), f"{tool_id}.effect lists are invalid")
        if effect["kind"] == "mutating":
            require(changes, f"{tool_id} mutating effect needs changes")
            require(effect.get("rollback", {}).get("strategy") == "snapshot", f"{tool_id} mutating effect needs snapshot rollback")
        else:
            require(not changes, f"{tool_id} read_only effect cannot change state")
            require(effect.get("rollback", {}).get("strategy") == "none", f"{tool_id} read_only rollback must be none")
        for change in changes:
            require(change.get("op") in {"set", "increment"}, f"{tool_id} change op is invalid")
            require(isinstance(change.get("path"), str) and change["path"].startswith("state."), f"{tool_id} change path must start with state.")
            if change["op"] == "set":
                require("value" in change, f"{tool_id} set change needs value")
            else:
                require(isinstance(change.get("by"), int), f"{tool_id} increment change needs integer by")
        for condition in postconditions:
            validate_condition(condition, allow_fresh=False)
        lease = tool["lease"]
        mode = lease.get("mode")
        require(mode in ALLOWED_LEASE_MODES, f"{tool_id} lease mode must be exclusive or none")
        if mode == "exclusive":
            require(lease.get("scope") == "instance", f"{tool_id} lease scope must be instance")
            require(lease.get("resource") == "$" + "{instance_id}", f"{tool_id} lease resource must be the instance placeholder")
            require(isinstance(lease.get("ttl_ms"), int) and lease["ttl_ms"] > 0, f"{tool_id} lease needs positive ttl_ms")
            require(lease.get("on_expiry") == "revoke", f"{tool_id} lease on_expiry must be revoke")
            require(isinstance(lease.get("fencing_token"), bool), f"{tool_id} lease needs fencing_token boolean")
        failure = tool["failure_semantics"]
        for key in ("retryable", "non_retryable"):
            values = failure.get(key)
            require(isinstance(values, list), f"{tool_id} failure_semantics.{key} must be a list")
            require(set(values) <= ALLOWED_FAILURE_CODES, f"{tool_id} failure_semantics.{key} has unknown code")
        require(failure.get("on_partial_effect") in {"rollback", "report_only"}, f"{tool_id} on_partial_effect is invalid")
    return tools, object_types


def validate_instances(doc, object_types):
    require(doc.get("protocol") == PROTOCOL, f"protocol must be {PROTOCOL}")
    instances = doc.get("instances")
    require(isinstance(instances, list) and instances, "instances must be a non-empty list")
    seen = set()
    for instance in instances:
        require(isinstance(instance, dict), "instance must be an object")
        for field in ("id", "object_type", "state", "observation", "leases"):
            require(field in instance, f"instance missing {field}")
        instance_id = instance["id"]
        require(instance_id not in seen, f"duplicate instance id: {instance_id}")
        seen.add(instance_id)
        require(instance["object_type"] in object_types, f"{instance_id} has unknown object_type")
        require(isinstance(instance["state"], dict), f"{instance_id}.state must be an object")
        observation = instance["observation"]
        require(isinstance(observation.get("source"), str) and observation["source"], f"{instance_id} observation needs source")
        parse_ts(observation["observed_at"])
        require(isinstance(observation.get("ttl_ms"), int) and observation["ttl_ms"] > 0, f"{instance_id} observation needs positive ttl_ms")
        confidence = observation.get("confidence")
        require(isinstance(confidence, (int, float)) and 0 <= confidence <= 1, f"{instance_id} confidence must be 0..1")
        covers = observation.get("covers", [])
        require(isinstance(covers, list) and all(name in instance["state"] for name in covers), f"{instance_id} observation covers unknown state field")
        require(isinstance(instance["leases"], list), f"{instance_id}.leases must be a list")
    return instances

class SmartObjectRuntime:
    def __init__(self, catalog_doc, instances_doc, now=NOW):
        self.tools = {tool["id"]: copy.deepcopy(tool) for tool in catalog_doc["tools"]}
        self.instances = {instance["id"]: copy.deepcopy(instance) for instance in instances_doc["instances"]}
        self.now = now
        self.leases = {}
        self.fencing = {}
        self.call_seq = 0

    def advance(self, milliseconds):
        self.now = self.now + timedelta(milliseconds=milliseconds)

    def observation_status(self, instance):
        observation = instance["observation"]
        age_ms = int((self.now - parse_ts(observation["observed_at"])).total_seconds() * 1000)
        return {
            "source": observation["source"],
            "observed_at": observation["observed_at"],
            "age_ms": age_ms,
            "ttl_ms": observation["ttl_ms"],
            "confidence": observation["confidence"],
            "covers": list(observation.get("covers", [])),
            "fresh": 0 <= age_ms <= observation["ttl_ms"],
        }

    @staticmethod
    def resolve_fact(context, fact):
        current = context
        for part in fact.split("."):
            if not isinstance(current, dict) or part not in current:
                return None, False
            current = current[part]
        return current, True

    def check_condition(self, condition, context, instance):
        fact = condition["fact"]
        op = condition["op"]
        if op == "fresh":
            observation = self.observation_status(instance)
            field_name = fact.split(".", 1)[1] if fact.startswith("state.") else fact
            min_confidence = condition.get("min_confidence", 0)
            if not observation["fresh"]:
                return False, "OBSERVATION_STALE", {
                    "fact": fact,
                    "age_ms": observation["age_ms"],
                    "ttl_ms": observation["ttl_ms"],
                }
            if field_name not in observation["covers"]:
                return False, "OBSERVATION_STALE", {
                    "fact": fact,
                    "reason": "observation_does_not_cover_fact",
                }
            if observation["confidence"] < min_confidence:
                return False, "LOW_CONFIDENCE", {
                    "fact": fact,
                    "confidence": observation["confidence"],
                    "min_confidence": min_confidence,
                }
            return True, None, None
        actual, found = self.resolve_fact(context, fact)
        if not found:
            return False, "PRECONDITION_FAILED", {"fact": fact, "reason": "missing_fact"}
        expected = condition["value"]
        if op == "eq":
            matched = actual == expected
        elif op == "ne":
            matched = actual != expected
        elif op == "in":
            try:
                matched = actual in expected
            except TypeError:
                matched = False
        elif op == "contains":
            try:
                matched = expected in actual
            except TypeError:
                matched = False
        else:
            matched = False
        if matched:
            return True, None, None
        code = "PERMISSION_DENIED" if fact == "actor.permissions" else "PRECONDITION_FAILED"
        return False, code, {"fact": fact, "expected": expected, "actual": actual}

    def check_preconditions(self, tool, instance, actor, args=None):
        context = {"actor": actor, "state": instance["state"], "args": args or {}}
        for condition in tool["preconditions"]:
            matched, code, details = self.check_condition(condition, context, instance)
            if not matched:
                return {
                    "ok": False,
                    "code": code,
                    "message": condition.get("reason", "precondition failed"),
                    "details": details,
                }
        return {"ok": True}

    @staticmethod
    def validate_args(schema, args):
        if not isinstance(args, dict):
            raise ProtocolFailure("SCHEMA_INVALID", "arguments must be an object")
        for field_name in schema.get("required", []):
            if field_name not in args:
                raise ProtocolFailure("SCHEMA_INVALID", f"missing required argument: {field_name}", {"field": field_name})
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extra = sorted(set(args) - set(properties))
            if extra:
                raise ProtocolFailure("SCHEMA_INVALID", f"unexpected argument(s): {', '.join(extra)}", {"fields": extra})
        for key, value in args.items():
            spec = properties.get(key)
            if spec is None:
                continue
            expected_type = spec.get("type")
            valid_type = True
            if expected_type == "string":
                valid_type = isinstance(value, str)
            elif expected_type == "integer":
                valid_type = isinstance(value, int) and not isinstance(value, bool)
            elif expected_type == "number":
                valid_type = isinstance(value, (int, float)) and not isinstance(value, bool)
            elif expected_type == "boolean":
                valid_type = isinstance(value, bool)
            elif expected_type == "object":
                valid_type = isinstance(value, dict)
            elif expected_type == "array":
                valid_type = isinstance(value, list)
            if not valid_type:
                raise ProtocolFailure("SCHEMA_INVALID", f"argument {key} must be {expected_type}", {"field": key, "expected_type": expected_type})
            if expected_type == "string" and len(value) < spec.get("minLength", 0):
                raise ProtocolFailure("SCHEMA_INVALID", f"argument {key} is shorter than minLength", {"field": key, "minLength": spec["minLength"]})

    def resource_for(self, tool, instance_id):
        lease = tool["lease"]
        if lease["mode"] == "none":
            return None
        return lease["resource"].replace("$" + "{instance_id}", instance_id)

    def reap_lease(self, resource):
        existing = self.leases.get(resource)
        if existing is not None and self.now >= existing["expires_at"]:
            del self.leases[resource]
            return True
        return False

    def lease_free(self, tool, instance_id):
        resource = self.resource_for(tool, instance_id)
        if resource is None:
            return True
        self.reap_lease(resource)
        return resource not in self.leases

    def acquire_lease(self, tool, instance_id, holder):
        resource = self.resource_for(tool, instance_id)
        if resource is None:
            return {"ok": True, "lease": None}
        self.reap_lease(resource)
        existing = self.leases.get(resource)
        if existing is not None:
            return {
                "ok": False,
                "code": "LEASE_BUSY",
                "message": f"exclusive lease held by {existing['holder']}",
                "details": {
                    "resource": resource,
                    "holder": existing["holder"],
                    "expires_at": iso_ts(existing["expires_at"]),
                },
                "retry_after_ms": 500,
            }
        token = self.fencing.get(resource, 0) + 1
        self.fencing[resource] = token
        lease = {
            "resource": resource,
            "holder": holder,
            "fencing_token": token,
            "acquired_at": self.now,
            "expires_at": self.now + timedelta(milliseconds=tool["lease"]["ttl_ms"]),
            "ttl_ms": tool["lease"]["ttl_ms"],
        }
        self.leases[resource] = lease
        return {"ok": True, "lease": lease}

    def release_lease(self, resource, holder, fencing_token):
        if resource is None:
            return {"ok": True, "released": False}
        self.reap_lease(resource)
        existing = self.leases.get(resource)
        if existing is None:
            return {"ok": True, "released": False, "already_free": True}
        if existing["holder"] != holder or existing["fencing_token"] != fencing_token:
            return {
                "ok": False,
                "code": "STALE_FENCING_TOKEN",
                "message": "lease holder or fencing token mismatch",
                "details": {
                    "resource": resource,
                    "holder": existing["holder"],
                    "fencing_token": existing["fencing_token"],
                    "provided_holder": holder,
                    "provided_token": fencing_token,
                },
            }
        del self.leases[resource]
        return {"ok": True, "released": True}

    def lease_view(self, lease, released=None):
        if lease is None:
            return None
        view = {
            "resource": lease["resource"],
            "holder": lease["holder"],
            "fencing_token": lease["fencing_token"],
            "acquired_at": iso_ts(lease["acquired_at"]),
            "expires_at": iso_ts(lease["expires_at"]),
            "ttl_ms": lease["ttl_ms"],
        }
        if released is not None:
            view["released"] = released
        return view

    def select_instances(self, tool_id, actor):
        tool = self.tools[tool_id]
        eligible = []
        for instance_id in sorted(self.instances):
            instance = self.instances[instance_id]
            if instance["object_type"] != tool["object_type"]:
                continue
            if not self.check_preconditions(tool, instance, actor)["ok"]:
                continue
            if not self.lease_free(tool, instance_id):
                continue
            eligible.append(instance_id)
        return eligible

    @staticmethod
    def apply_changes(effect, instance):
        applied = []
        for change in effect["changes"]:
            parts = change["path"].split(".")
            target = instance
            for part in parts[:-1]:
                target = target[part]
            leaf = parts[-1]
            if change["op"] == "set":
                target[leaf] = change["value"]
            elif change["op"] == "increment":
                target[leaf] = target[leaf] + change["by"]
            applied.append(copy.deepcopy(change))
        return applied

    def verify_postconditions(self, tool, instance, actor, args):
        context = {"actor": actor, "state": instance["state"], "args": args}
        for condition in tool["effect"]["postconditions"]:
            matched, _, details = self.check_condition(condition, context, instance)
            if not matched:
                raise ProtocolFailure(
                    "POSTCONDITION_FAILED",
                    condition.get("reason", "postcondition failed"),
                    details,
                )
    def is_retryable(self, tool, code):
        return code in tool["failure_semantics"]["retryable"]

    def error_response(self, tool, instance_id, phase, code, message, details=None, world_changed=False, retry_after_ms=None, lease=None, observation=None):
        self.call_seq += 1
        error = {
            "code": code,
            "message": message,
            "retryable": self.is_retryable(tool, code),
            "world_changed": world_changed,
        }
        if retry_after_ms is not None:
            error["retry_after_ms"] = retry_after_ms
        if details is not None:
            error["details"] = details
        response = {
            "ok": False,
            "call_id": f"call-{self.call_seq:04d}",
            "tool": tool["id"],
            "instance_id": instance_id,
            "phase": phase,
            "error": error,
        }
        if observation is not None:
            response["observation"] = observation
        response["lease"] = lease
        return response

    def invoke(self, tool_id, instance_id, args, actor, executor):
        tool = self.tools[tool_id]
        instance = self.instances[instance_id]
        try:
            self.validate_args(tool["input_schema"], args)
        except ProtocolFailure as exc:
            return self.error_response(tool, instance_id, "validate", exc.code, exc.message, exc.details)
        observation = self.observation_status(instance)
        precheck = self.check_preconditions(tool, instance, actor, args)
        if not precheck["ok"]:
            return self.error_response(
                tool,
                instance_id,
                "precheck",
                precheck["code"],
                precheck["message"],
                precheck["details"],
                observation=observation,
            )
        acquired = self.acquire_lease(tool, instance_id, actor["id"])
        if not acquired["ok"]:
            return self.error_response(
                tool,
                instance_id,
                "lease",
                acquired["code"],
                acquired["message"],
                acquired.get("details"),
                retry_after_ms=acquired.get("retry_after_ms"),
                observation=observation,
            )
        lease = acquired["lease"]
        resource = lease["resource"] if lease else None
        fencing_token = lease["fencing_token"] if lease else None
        recheck = self.check_preconditions(tool, self.instances[instance_id], actor, args)
        if not recheck["ok"]:
            release_result = self.release_lease(resource, actor["id"], fencing_token)
            return self.error_response(
                tool,
                instance_id,
                "recheck",
                recheck["code"],
                recheck["message"],
                recheck["details"],
                lease=self.lease_view(lease, released=release_result.get("released", False)),
                observation=self.observation_status(self.instances[instance_id]),
            )
        snapshot = copy.deepcopy(instance)
        try:
            result = executor(self, self.instances[instance_id], args, lease)
            if not isinstance(result, dict):
                raise ProtocolFailure("EXECUTION_FAILED", "executor must return an object")
            applied = self.apply_changes(tool["effect"], self.instances[instance_id])
            self.verify_postconditions(tool, self.instances[instance_id], actor, args)
            release_result = self.release_lease(resource, actor["id"], fencing_token)
            self.call_seq += 1
            return {
                "ok": True,
                "call_id": f"call-{self.call_seq:04d}",
                "tool": tool_id,
                "instance_id": instance_id,
                "phase": "done",
                "result": result,
                "effect": {"applied": True, "changes": applied},
                "lease": self.lease_view(lease, released=release_result.get("released", False)),
                "observation": self.observation_status(self.instances[instance_id]),
            }
        except Exception as exc:
            self.instances[instance_id] = snapshot
            rollback_ok = self.instances[instance_id] == snapshot
            release_result = self.release_lease(resource, actor["id"], fencing_token)
            if isinstance(exc, ProtocolFailure):
                code = exc.code
                message = exc.message
                details = exc.details
            else:
                code = "EXECUTION_FAILED"
                message = str(exc)
                details = {"rolled_back": rollback_ok}
            if code != "ROLLBACK_FAILED" and not rollback_ok:
                code = "ROLLBACK_FAILED"
                message = "rollback verification failed"
                details = {"original_error": message}
            return self.error_response(
                tool,
                instance_id,
                "execute",
                code,
                message,
                details,
                world_changed=not rollback_ok,
                lease=self.lease_view(lease, released=release_result.get("released", False)),
                observation=self.observation_status(self.instances[instance_id]),
            )


def executor_apply_patch(runtime, instance, args, lease):
    next_revision = instance["state"]["revision"] + 1
    return {"path": args["path"], "changed": True, "revision": next_revision}


def executor_read_file(runtime, instance, args, lease):
    return {"path": args["path"], "content": "demo-content"}


def executor_partial_failure(runtime, instance, args, lease):
    instance["state"]["revision"] += 99
    instance["state"]["clean"] = False
    raise RuntimeError("simulated disk full after partial write")


def check(condition, label, detail=""):
    if not condition:
        raise AssertionError(f"{label}: {detail}")
    PASSED.append(label)
    suffix = f" | {detail}" if detail else ""
    print(f"PASS | {label}{suffix}")

def run_checks():
    catalog_doc = load_json(CATALOG_PATH)
    instances_doc = load_json(INSTANCES_PATH)
    tools, object_types = validate_catalog(catalog_doc)
    instances = validate_instances(instances_doc, object_types)
    check(len(tools) == 2, "catalog schema", f"{len(tools)} tools, ids={[tool['id'] for tool in tools]}")
    check(len(instances) == 2, "instance schema", f"{len(instances)} instances, ids={[instance['id'] for instance in instances]}")

    writer_a = {"id": "agent:writer-a", "permissions": ["repo.read", "repo.write"]}
    writer_b = {"id": "agent:writer-b", "permissions": ["repo.read", "repo.write"]}
    reader = {"id": "agent:reader", "permissions": ["repo.read"]}
    apply_tool = "workspace.apply_patch"
    read_tool = "workspace.read_file"
    repo_main = "repo:agent-bt-loop-demo"
    readonly_mirror = "repo:readonly-mirror"
    patch_args = {"path": "bt_agent/bt_core.py", "unified_diff": "demo unified diff"}

    runtime = SmartObjectRuntime(catalog_doc, instances_doc, now=NOW)
    selected = runtime.select_instances(apply_tool, writer_a)
    check(selected == [repo_main], "selection | fresh, clean, permitted candidate only", f"tool={apply_tool} eligible={selected}")

    denied = runtime.invoke(apply_tool, repo_main, patch_args, reader, executor_apply_patch)
    check(
        not denied["ok"]
        and denied["error"]["code"] == "PERMISSION_DENIED"
        and denied["error"]["retryable"] is False
        and denied["error"]["world_changed"] is False,
        "precondition | actor without repo.write denied",
        f"code={denied['error']['code']}",
    )

    blocked = runtime.invoke(apply_tool, readonly_mirror, patch_args, writer_a, executor_apply_patch)
    check(
        not blocked["ok"]
        and blocked["error"]["code"] == "PRECONDITION_FAILED"
        and blocked["error"]["world_changed"] is False,
        "precondition | readonly and protected instance rejected",
        f"code={blocked['error']['code']} fact={blocked['error']['details']['fact']}",
    )

    stale_runtime = SmartObjectRuntime(catalog_doc, instances_doc, now=NOW + timedelta(seconds=6))
    stale = stale_runtime.invoke(apply_tool, repo_main, patch_args, writer_a, executor_apply_patch)
    check(
        not stale["ok"]
        and stale["error"]["code"] == "OBSERVATION_STALE"
        and stale["error"]["retryable"] is True,
        "observation | expired TTL rejected",
        f"code={stale['error']['code']} age_ms={stale['observation']['age_ms']} ttl_ms={stale['observation']['ttl_ms']}",
    )

    low_runtime = SmartObjectRuntime(catalog_doc, instances_doc, now=NOW)
    low_runtime.instances[repo_main]["observation"]["confidence"] = 0.4
    low = low_runtime.invoke(apply_tool, repo_main, patch_args, writer_a, executor_apply_patch)
    check(
        not low["ok"]
        and low["error"]["code"] == "LOW_CONFIDENCE"
        and low["error"]["retryable"] is True,
        "observation | low-confidence observation rejected",
        f"code={low['error']['code']} confidence={low['observation']['confidence']}",
    )

    lease_runtime = SmartObjectRuntime(catalog_doc, instances_doc, now=NOW)
    lease_tool = lease_runtime.tools[apply_tool]
    acquired_a = lease_runtime.acquire_lease(lease_tool, repo_main, writer_a["id"])
    conflict = lease_runtime.acquire_lease(lease_tool, repo_main, writer_b["id"])
    check(
        acquired_a["ok"]
        and not conflict["ok"]
        and conflict["code"] == "LEASE_BUSY"
        and conflict.get("retry_after_ms") == 500,
        "lease | second holder rejected with LEASE_BUSY",
        f"holder={acquired_a['lease']['holder']} token={acquired_a['lease']['fencing_token']} retry_after_ms={conflict.get('retry_after_ms')}",
    )
    release_bad = lease_runtime.release_lease(
        acquired_a["lease"]["resource"],
        writer_b["id"],
        acquired_a["lease"]["fencing_token"],
    )
    release_good = lease_runtime.release_lease(
        acquired_a["lease"]["resource"],
        writer_a["id"],
        acquired_a["lease"]["fencing_token"],
    )
    acquired_b = lease_runtime.acquire_lease(lease_tool, repo_main, writer_b["id"])
    check(
        not release_bad["ok"]
        and release_bad["code"] == "STALE_FENCING_TOKEN"
        and release_good.get("released") is True
        and acquired_b["ok"]
        and acquired_b["lease"]["fencing_token"] == acquired_a["lease"]["fencing_token"] + 1,
        "lease | token-checked release and fencing increment",
        f"first_token={acquired_a['lease']['fencing_token']} next_token={acquired_b['lease']['fencing_token']}",
    )

    ttl_runtime = SmartObjectRuntime(catalog_doc, instances_doc, now=NOW)
    first_lease = ttl_runtime.acquire_lease(lease_tool, repo_main, writer_a["id"])
    ttl_runtime.advance(lease_tool["lease"]["ttl_ms"] + 1)
    next_lease = ttl_runtime.acquire_lease(lease_tool, repo_main, writer_b["id"])
    check(
        next_lease["ok"]
        and next_lease["lease"]["fencing_token"] == first_lease["lease"]["fencing_token"] + 1,
        "lease | TTL expiry revokes old holder and bumps fencing token",
        f"ttl_ms={lease_tool['lease']['ttl_ms']} token={first_lease['lease']['fencing_token']}->{next_lease['lease']['fencing_token']}",
    )
    run_runtime = SmartObjectRuntime(catalog_doc, instances_doc, now=NOW)
    patched = run_runtime.invoke(apply_tool, repo_main, patch_args, writer_a, executor_apply_patch)
    main_instance = run_runtime.instances[repo_main]
    check(
        patched["ok"]
        and main_instance["state"]["revision"] == 8
        and main_instance["state"]["clean"] is False
        and patched["lease"]["released"] is True
        and not run_runtime.leases,
        "invoke | declared effect applied and lease released",
        f"revision=7->8 clean=true->false call_id={patched['call_id']}",
    )

    selected_after = run_runtime.select_instances(apply_tool, writer_b)
    read_result = run_runtime.invoke(read_tool, repo_main, {"path": "bt_agent/bt_core.py"}, reader, executor_read_file)
    check(
        selected_after == []
        and read_result["ok"]
        and read_result["lease"] is None,
        "dynamic availability | dirty repo hides mutation, keeps read affordance",
        f"apply_patch={selected_after} read_file_ok={read_result['ok']}",
    )

    invalid = run_runtime.invoke(apply_tool, repo_main, {"path": "bt_agent/bt_core.py"}, writer_a, executor_apply_patch)
    check(
        not invalid["ok"]
        and invalid["error"]["code"] == "SCHEMA_INVALID"
        and invalid["error"]["world_changed"] is False,
        "validation | missing argument rejected before lease",
        f"code={invalid['error']['code']}",
    )

    rollback_runtime = SmartObjectRuntime(catalog_doc, instances_doc, now=NOW)
    failed = rollback_runtime.invoke(apply_tool, repo_main, patch_args, writer_a, executor_partial_failure)
    rollback_instance = rollback_runtime.instances[repo_main]
    check(
        not failed["ok"]
        and failed["error"]["code"] == "EXECUTION_FAILED"
        and failed["error"]["world_changed"] is False
        and rollback_instance["state"]["revision"] == 7
        and rollback_instance["state"]["clean"] is True
        and not rollback_runtime.leases,
        "rollback | executor failure restores snapshot and releases lease",
        f"code={failed['error']['code']} revision=7 clean=true",
    )

    bad_catalog = copy.deepcopy(catalog_doc)
    for tool in bad_catalog["tools"]:
        if tool["id"] == apply_tool:
            tool["effect"]["postconditions"] = [{"fact": "state.clean", "op": "eq", "value": True}]
    post_runtime = SmartObjectRuntime(bad_catalog, instances_doc, now=NOW)
    post_failed = post_runtime.invoke(apply_tool, repo_main, patch_args, writer_a, executor_apply_patch)
    post_instance = post_runtime.instances[repo_main]
    check(
        not post_failed["ok"]
        and post_failed["error"]["code"] == "POSTCONDITION_FAILED"
        and post_instance["state"]["revision"] == 7
        and post_instance["state"]["clean"] is True
        and not post_runtime.leases,
        "fake affordance | postcondition mismatch rolls back",
        f"code={post_failed['error']['code']} snapshot_restored=true",
    )


def main():
    print("SMART OBJECT PROTOCOL CHECK | protocol=smart-object-rfc/0.1")
    try:
        run_checks()
    except Exception as exc:
        print(f"FAIL | {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(f"TOTAL {len(PASSED)} checks PASSED | exit 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())