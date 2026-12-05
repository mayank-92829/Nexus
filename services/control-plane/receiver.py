import heapq
import hmac
import json
import os
import time


class ValidationResult:
    def __init__(self, valid: bool, order_json: str, error_code: str):
        self._valid = valid
        self._order_json = order_json
        self._error_code = error_code

    @property
    def valid(self) -> bool:
        return self._valid

    @property
    def order_json(self) -> str:
        return self._order_json

    @property
    def error_code(self) -> str:
        return self._error_code


class ProviderResult:
    def __init__(self, challenge: str, provider_id: str):
        self._challenge = challenge
        self._provider_id = provider_id

    @property
    def challenge(self) -> str:
        return self._challenge

    @property
    def provider_id(self) -> str:
        return self._provider_id


def _authenticate(role, token):
    expected = os.getenv(f"NEXUS_{role}_TOKEN", "")
    other = "USER" if role == "PROVIDER" else "PROVIDER"
    try:
        expires = int(os.getenv("NEXUS_EXPIRES_AT", "0"))
    except ValueError:
        expires = 0
    if (not expected or expected == os.getenv(f"NEXUS_{other}_TOKEN")
            or expires <= time.time() or not isinstance(token, str)
            or not hmac.compare_digest(token.encode(), expected.encode())):
        raise PermissionError("Unauthorized")


def _invalid(code):
    return ValidationResult(False, "[]", code)


class NexusReceiver:
    @staticmethod
    def validate_workflow(token: str, workflow_json: str) -> ValidationResult:
        _authenticate("USER", token)
        try:
            graph = json.loads(workflow_json)
        except (ValueError, TypeError, RecursionError):
            return _invalid("INVALID_JSON")
        if not isinstance(graph, dict):
            return _invalid("INVALID_GRAPH")
        nodes = graph.get("nodes")
        edges = graph.get("edges")
        if not isinstance(nodes, list) or not isinstance(edges, list):
            return _invalid("INVALID_GRAPH")
        if not nodes:
            return _invalid("EMPTY_GRAPH")
        if any(not isinstance(node, str) or not node.strip() for node in nodes):
            return _invalid("INVALID_NODE")
        incoming = dict.fromkeys(nodes, 0)
        if len(incoming) != len(nodes):
            return _invalid("DUPLICATE_NODE")
        outgoing = {node: [] for node in nodes}
        for edge in edges:
            if (not isinstance(edge, list) or len(edge) != 2
                    or not all(isinstance(node, str) for node in edge)):
                return _invalid("INVALID_EDGE")
            source, target = edge
            if source not in incoming or target not in incoming:
                return _invalid("UNKNOWN_NODE")
            incoming[target] += 1
            outgoing[source].append(target)
        ready = [node for node in nodes if incoming[node] == 0]
        heapq.heapify(ready)
        order = []
        while ready:
            node = heapq.heappop(ready)
            order.append(node)
            for target in outgoing[node]:
                incoming[target] -= 1
                if incoming[target] == 0:
                    heapq.heappush(ready, target)
        if len(order) != len(nodes):
            return _invalid("CYCLE")
        return ValidationResult(True, json.dumps(order), "")

    @staticmethod
    def probe_provider(token: str, challenge: str) -> ProviderResult:
        _authenticate("PROVIDER", token)
        if not isinstance(challenge, str) or not challenge.strip():
            raise ValueError("Missing challenge")
        identity = os.environ.get("NEXUS_PROVIDER_ID")
        if not identity:
            raise RuntimeError("Provider identity is not configured")
        return ProviderResult(challenge, identity)
