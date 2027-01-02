import unittest
import re
import json
from pathlib import Path

from tool.verify_fusion_mesh_node import validate, validate_event


def fixture():
    ids = ["main", "flutter", "api-contracts", "actions-rank", "federation", "federated-content", "cdn-compat", "algorithm", "community-notes", "video-staging"]
    repos = [
        "Trendyzima/blogger-and-GitHub-",
        "Trendyzima/testagram-flutter-client-",
        "Trendyzima/testagram-api",
        "Trendyzima/actions-rank",
        "Trendyzima/federation",
        "Trendyzima/federated-content",
        "Trendyzima/cdn-",
        "Trendyzima/the-algorithm",
        "Trendyzima/communitynotes",
        "Trendyzima/Testagram-backend-",
    ]
    nodes = [{"id": node_id, "repository": repo, "role": "sole-product-runtime-and-production-state-authority" if node_id == "main" else "test-node"} for node_id, repo in zip(ids, repos)]
    edges = [{"from": ids[i], "to": ids[(i + 1) % len(ids)], "channel": "contract-test"} for i in range(len(ids))]
    registry = {"nodes": nodes, "edges": edges}
    fields = ["schema_version", "event_id", "event_type", "producer", "source_commit", "contract_version", "occurred_at", "correlation_id"]
    properties = {
        "schema_version": {"const": 1},
        "event_id": {"type": "string"},
        "event_type": {"enum": ["repository.changed"]},
        "producer": {"enum": ids},
        "source_commit": {"pattern": "^[a-f0-9]{40}$"},
        "contract_version": {"type": "string"},
        "occurred_at": {"type": "string"},
        "correlation_id": {"type": "string"},
    }
    schema = {"type": "object", "additionalProperties": False, "required": fields, "properties": properties}
    return registry, schema, ids, repos


class FusionMeshNodeTests(unittest.TestCase):
    def setUp(self):
        self.registry, self.schema, self.ids, self.repos = fixture()

    def validate(self, **overrides):
        args = {
            "node_id": "main",
            "repository": self.repos[0],
            "caller_repository": self.repos[0],
            "source_commit": "a" * 40,
        }
        args.update(overrides)
        return validate(self.registry, self.schema, **args)

    def test_valid_registered_node_passes(self):
        self.assertEqual(self.validate(), [])

    def test_unknown_node_fails_closed(self):
        self.assertTrue(any("Unknown fusion mesh node" in error for error in self.validate(node_id="unknown")))

    def test_repository_mismatch_fails(self):
        errors = self.validate(repository=self.repos[1])
        self.assertTrue(any("registered as" in error for error in errors))

    def test_caller_identity_mismatch_fails(self):
        errors = self.validate(caller_repository=self.repos[1])
        self.assertTrue(any("Workflow caller" in error for error in errors))

    def test_short_or_mutable_source_ref_fails(self):
        self.assertTrue(any("full immutable" in error for error in self.validate(source_commit="main")))

    def test_missing_node_edge_fails(self):
        self.registry["edges"] = [edge for edge in self.registry["edges"] if edge["from"] != "community-notes" and edge["to"] != "community-notes"]
        self.assertTrue(any("participate" in error for error in self.validate()))

    def test_mesh_must_be_strongly_connected(self):
        self.registry["edges"] = [
            {"from": "main", "to": node_id, "channel": "one-way"}
            for node_id in self.ids if node_id != "main"
        ]
        errors = self.validate()
        self.assertTrue(any("strongly connected" in error for error in errors))


    def event(self):
        return {
            "schema_version": 1,
            "event_id": "2d7e6f2a-3c42-4a5b-8d6e-1a2b3c4d5e6f",
            "event_type": "repository.changed",
            "producer": "main",
            "source_commit": "b" * 40,
            "contract_version": "v1",
            "occurred_at": "2026-12-22T00:00:00Z",
            "correlation_id": "mesh-run:1234567890",
        }

    def test_valid_repository_dispatch_event_passes(self):
        self.assertEqual(validate_event(self.schema, self.event(), "repository.changed"), [])

    def test_dispatch_action_must_match_payload_event_type(self):
        errors = validate_event(self.schema, self.event(), "compatibility.requested")
        self.assertTrue(any("does not match" in error for error in errors))

    def test_event_producer_must_be_registered(self):
        payload = self.event()
        payload["producer"] = "untrusted-repo"
        self.assertTrue(any("producer is not" in error for error in validate_event(self.schema, payload, "repository.changed")))

    def test_event_rejects_secret_or_unknown_fields(self):
        payload = self.event()
        payload["token"] = "must-never-be-accepted"
        self.assertTrue(any("not allowed by the closed schema" in error for error in validate_event(self.schema, payload, "repository.changed")))

    def test_event_requires_timezone_aware_timestamp(self):
        payload = self.event()
        payload["occurred_at"] = "2026-12-22T00:00:00"
        self.assertTrue(any("timezone" in error for error in validate_event(self.schema, payload, "repository.changed")))

    def test_event_requires_full_source_sha(self):
        payload = self.event()
        payload["source_commit"] = "main"
        self.assertTrue(any("full immutable" in error for error in validate_event(self.schema, payload, "repository.changed")))

    def test_event_id_must_be_uuid(self):
        payload = self.event()
        payload["event_id"] = "not-a-uuid"
        self.assertTrue(any("valid UUID" in error for error in validate_event(self.schema, payload, "repository.changed")))

    def test_open_event_schema_fails(self):
        self.schema["additionalProperties"] = True
        self.assertTrue(any("closed JSON object" in error for error in self.validate()))

    def test_producer_allowlist_must_match_all_nodes(self):
        self.schema["properties"]["producer"]["enum"].pop()
        self.assertTrue(any("producer allow-list" in error for error in self.validate()))

    def test_secret_fields_are_rejected(self):
        self.schema["properties"]["token"] = {"type": "string"}
        self.assertTrue(any("secret or private-content" in error for error in self.validate()))


    def test_authoritative_mesh_matrix_has_exactly_ten_nodes_and_no_data_centre(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/fusion-mesh.yml").read_text(encoding="utf-8")
        node_ids = re.findall(r"(?m)^\\s*- node_id:\\s*([a-z-]+)$", workflow)
        self.assertEqual(node_ids, ["main", "flutter", "api-contracts", "actions-rank", "federation", "federated-content", "cdn-compat", "algorithm", "community-notes", "video-staging"])
        self.assertNotIn("data-centre", node_ids)

    def test_federated_content_is_the_tenth_protocol_conformance_organ(self):
        contract = json.loads((Path(__file__).resolve().parents[1] / "integration-contract.json").read_text(encoding="utf-8"))
        ids = [item["id"] for item in contract["integrated_repositories"]]
        self.assertEqual(len(ids), 10)
        self.assertIn("federated-content", ids)
        self.assertNotIn("data-centre", ids)
        self.assertEqual(contract["core_repository_count"], 10)
        self.assertEqual(contract["supporting_integration_repositories"], ["Trendyzima/Testagram-data-centre-"])
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/integration-contract.yml").read_text(encoding="utf-8")
        refs = re.findall(
            r"repository:\s*Trendyzima/federated-content\s*\n\s*ref:\s*([a-f0-9]{40})",
            workflow,
        )
        self.assertEqual(refs, ["99a7d91c7b0c2b7c302d59d35a5ffe8ed564ea9d"], "Federated Content must be pinned at one immutable conformance source commit")

    def test_data_centre_is_read_only_pinned_supporting_source(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/integration-contract.yml").read_text(encoding="utf-8")
        refs = re.findall(
            r"repository:\s*Trendyzima/Testagram-data-centre-\s*\n\s*ref:\s*([a-f0-9]{40})",
            workflow,
        )
        self.assertEqual(refs, ["814e78c781203e609392b268672caac987c7eaa2"], "Data Centre must be checked out at one immutable supporting-source commit")
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn("docs/DATA_CENTRE_INTEGRATION.md", workflow)
        self.assertIn("ARCHIVED / NOT A TESTAGRAM PRODUCTION SERVICE", workflow)
        self.assertIn("backend/services/video/README.md", workflow)
        self.assertIn("backend/services/media/README.md", workflow)
        self.assertIn("backend/services/video-worker/README.md", workflow)
        self.assertIn("backend/services/notification/README.md", workflow)
        self.assertIn("backend/services/platform/README.md", workflow)
        self.assertIn("backend/services/worker/README.md", workflow)
        self.assertIn("control-plane/README.md", workflow)
        self.assertIn("android-node/README.md", workflow)
        self.assertIn("node-agent/README.md", workflow)

    def test_reusable_verifier_uses_one_immutable_current_api_snapshot(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/reusable-fusion-check.yml").read_text(encoding="utf-8")
        refs = re.findall(
            r"repository:\s*Trendyzima/testagram-api\s*\n\s*ref:\s*([a-f0-9]{40})",
            workflow,
        )
        self.assertEqual(len(refs), 2, "verify and poll must both checkout the canonical API contract")
        self.assertEqual(len(set(refs)), 1, "verify and poll must use the same immutable API revision")
        self.assertEqual(refs[0], "da9b4a07ad0c9a8c136093ff68015dc41835fe61", "the reusable verifier must consume the current audited API registry and schemas")
        self.assertNotRegex(workflow, r"repository:\s*Trendyzima/testagram-api\s*\n\s*ref:\s*(?:main|master)")


if __name__ == "__main__":
    unittest.main()
