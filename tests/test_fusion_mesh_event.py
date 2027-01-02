import unittest

from tool.build_fusion_mesh_event import build_event
from tool.verify_fusion_mesh_node import validate_event


def fixtures():
    ids = ["main", "flutter", "api-contracts", "actions-rank", "federation", "cdn-compat", "algorithm", "community-notes", "video-staging", "federated-content"]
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
        "Trendyzima/federated-content",
    ]
    nodes = [{"id": node_id, "repository": repo} for node_id, repo in zip(ids, repos)]
    edges = [
        {"from": "actions-rank", "to": target, "channel": "test"}
        for target in ("main", "flutter", "federation", "cdn-compat", "algorithm", "community-notes", "federated-content")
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
        self.assertIn("Trendyzima/federated-content", recipients)
        self.assertNotIn("Trendyzima/Testagram-data-centre-", recipients)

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


class FusionMeshPayloadReferenceTests(unittest.TestCase):
    def setUp(self):
        self.schema = {
            "required": ["schema_version", "event_id", "event_type", "producer", "source_commit", "contract_version", "occurred_at", "correlation_id"],
            "properties": {
                "schema_version": {"const": 1},
                "event_id": {"format": "uuid"},
                "event_type": {"enum": ["repository.changed"]},
                "producer": {"enum": ["main"]},
                "source_commit": {"pattern": "^[a-f0-9]{40}$"},
                "contract_version": {"pattern": "^[A-Za-z0-9][A-Za-z0-9._-]*$"},
                "occurred_at": {"format": "date-time", "maxLength": 64},
                "correlation_id": {"pattern": "^[A-Za-z0-9._:-]+$"},
                "payload_ref": {
                    "type": "string",
                    "maxLength": 188,
                    "pattern": "^blueski:[A-Za-z0-9._:-]{1,180}$",
                },
            },
        }
        self.event = {
            "schema_version": 1,
            "event_id": "00000000-0000-4000-8000-000000000000",
            "event_type": "repository.changed",
            "producer": "main",
            "source_commit": "a" * 40,
            "contract_version": "1",
            "occurred_at": "2026-12-26T00:00:00Z",
            "correlation_id": "github:Trendyzima:main:123456",
        }

    def test_opaque_metadata_reference_is_allowed(self):
        event = {**self.event, "payload_ref": "blueski:asset:abc123"}
        self.assertEqual(validate_event(self.schema, event, "repository.changed"), [])

    def test_public_media_url_and_data_uri_are_rejected(self):
        for value in (
            "https://blogger.googleusercontent.com/media/photo.jpg",
            "data:image/png;base64,AAAA",
        ):
            with self.subTest(value=value):
                event = {**self.event, "payload_ref": value}
                errors = validate_event(self.schema, event, "repository.changed")
                self.assertTrue(any("opaque Blueski metadata reference" in error for error in errors))

    def test_payload_reference_is_optional(self):
        self.assertEqual(validate_event(self.schema, self.event, "repository.changed"), [])

    def test_oversized_timestamp_is_rejected(self):
        event = {**self.event, "occurred_at": "2026-12-26T00:00:00Z" + ("x" * 100)}
        errors = validate_event(self.schema, event, "repository.changed")
        self.assertTrue(any("bounded ISO-8601" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
