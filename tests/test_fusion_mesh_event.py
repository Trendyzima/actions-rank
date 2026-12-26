import unittest

from tool.build_fusion_mesh_event import build_event


def fixtures():
    ids = ["main", "flutter", "api-contracts", "actions-rank", "federation", "cdn-compat", "algorithm", "community-notes", "video-staging", "data-centre"]
    repos = [
        "Trendyzima/blogger-and-GitHub-",
        "Trendyzima/testagram-flutter-client-",
        "Trendyzima/testagram-api",
        "Trendyzima/actions-rank",
        "Trendyzima/federation",
        "Trendyzima/cdn-",
        "Trendyzima/the-algorithm",
        "Trendyzima/communitynotes",
        "Trendyzima/Testagram-backend-",
        "Trendyzima/Testagram-data-centre-",
    ]
    nodes = [{"id": node_id, "repository": repo} for node_id, repo in zip(ids, repos)]
    edges = [
        {"from": "actions-rank", "to": target, "channel": "test"}
        for target in ("main", "flutter", "federation", "cdn-compat", "algorithm", "community-notes", "data-centre")
    ]
    registry = {"status": "active", "nodes": nodes, "edges": edges}
    schema = {
        "properties": {
            "producer": {"enum": ids},
            "event_type": {"enum": ["repository.changed", "contract.released"]},
        }
    }
    return registry, schema


class FusionMeshEventBuilderTests(unittest.TestCase):
    def setUp(self):
        self.registry, self.schema = fixtures()
        self.args = {
            "producer": "actions-rank",
            "source_commit": "a" * 40,
            "event_type": "repository.changed",
            "contract_version": "v1",
            "correlation_id": "actions-rank:123456789",
        }

    def test_event_contains_only_schema_envelope_and_direct_recipients(self):
        event, recipients = build_event(self.registry, self.schema, **self.args)
        self.assertEqual(event["schema_version"], 1)
        self.assertEqual(event["producer"], "actions-rank")
        self.assertEqual(len(event["event_id"]), 36)
        self.assertEqual(len(recipients), 7)
        self.assertNotIn("Trendyzima/testagram-api", recipients)
        self.assertNotIn("Trendyzima/Testagram-backend-", recipients)
        self.assertIn("Trendyzima/Testagram-data-centre-", recipients)

    def test_unknown_producer_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Producer is not registered"):
            build_event(self.registry, self.schema, **{**self.args, "producer": "unknown"})

    def test_mutable_source_ref_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "full immutable"):
            build_event(self.registry, self.schema, **{**self.args, "source_commit": "main"})

    def test_unknown_event_type_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Event type is not allowed"):
            build_event(self.registry, self.schema, **{**self.args, "event_type": "deploy.production"})

    def test_registry_node_set_must_match_schema(self):
        self.registry["nodes"].pop()
        with self.assertRaisesRegex(ValueError, "exact ten-node"):
            build_event(self.registry, self.schema, **self.args)


    def test_proposed_registry_blocks_publication(self):
        self.registry["status"] = "proposed"
        with self.assertRaisesRegex(ValueError, "registry is not active"):
            build_event(self.registry, self.schema, **self.args)

    def test_producer_without_direct_edges_is_rejected(self):
        self.registry["edges"] = [edge for edge in self.registry["edges"] if edge["from"] != "actions-rank"]
        with self.assertRaisesRegex(ValueError, "no direct recipients"):
            build_event(self.registry, self.schema, **self.args)

    def test_github_event_orchestrator_is_authenticated_and_read_only(self):
        from pathlib import Path
        workflow = Path(".github/workflows/blueski-event-orchestrator.yml").read_text(encoding="utf-8")
        self.assertIn("repository_dispatch:", workflow)
        self.assertIn("workflow_call:", workflow)
        self.assertIn("inputs.source_commit", workflow)
        self.assertIn("Producer commit mismatch", workflow)
        self.assertIn("matrix.repository == github.repository && github.sha || 'main'", workflow)
        self.assertIn("workflow_dispatch:", workflow)
        self.assertIn("permissions:\n  contents: read", workflow)
        self.assertIn("verify_fusion_mesh_node.py", workflow)
        self.assertIn("repository-event-v1.schema.json", workflow)
        self.assertIn("max-parallel: 10", workflow)
        self.assertIn("fail-fast: false", workflow)
        self.assertIn("timeout-minutes: 8", workflow)
        self.assertIn("event_payload_b64", workflow)
        self.assertNotIn("contents: write", workflow)
        self.assertNotIn("secrets.", workflow)

    def test_event_matrix_contains_exact_ten_registered_nodes(self):
        from pathlib import Path
        workflow = Path(".github/workflows/blueski-event-orchestrator.yml").read_text(encoding="utf-8")
        expected = [
            "main", "flutter", "api-contracts", "actions-rank", "federation",
            "cdn-compat", "algorithm", "community-notes", "video-staging", "data-centre"
        ]
        for node_id in expected:
            self.assertIn("node_id: " + node_id, workflow)
        self.assertEqual(workflow.count("node_id:"), 10)


if __name__ == "__main__":
    unittest.main()
