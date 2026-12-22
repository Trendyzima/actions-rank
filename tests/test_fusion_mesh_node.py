import unittest

from tool.verify_fusion_mesh_node import validate


def fixture():
    ids = ["main", "flutter", "api-contracts", "actions-rank", "federation", "cdn-compat", "algorithm", "community-notes", "video-staging"]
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

    def test_open_event_schema_fails(self):
        self.schema["additionalProperties"] = True
        self.assertTrue(any("closed JSON object" in error for error in self.validate()))

    def test_producer_allowlist_must_match_all_nodes(self):
        self.schema["properties"]["producer"]["enum"].pop()
        self.assertTrue(any("producer allow-list" in error for error in self.validate()))

    def test_secret_fields_are_rejected(self):
        self.schema["properties"]["token"] = {"type": "string"}
        self.assertTrue(any("secret or private-content" in error for error in self.validate()))


if __name__ == "__main__":
    unittest.main()
