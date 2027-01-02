import json
import tempfile
import unittest
import uuid
from argparse import Namespace
from pathlib import Path

from tool.mesh_ledger import create_event, make_ack, reconcile, reconcile_all, canonical

NODES = [
    ("main", "Trendyzima/blogger-and-GitHub-"),
    ("flutter", "Trendyzima/testagram-flutter-client-"),
    ("api-contracts", "Trendyzima/testagram-api"),
    ("actions-rank", "Trendyzima/actions-rank"),
    ("federation", "Trendyzima/federation"),
    ("cdn-compat", "Trendyzima/cdn-"),
    ("algorithm", "Trendyzima/the-algorithm"),
    ("community-notes", "Trendyzima/communitynotes"),
    ("video-staging", "Trendyzima/Testagram-backend-"),
    ("federated-content", "Trendyzima/federated-content"),
]

EVENT_SCHEMA = {
    "additionalProperties": False,
    "required": ["schema_version", "event_id", "event_type", "producer", "source_commit", "contract_version", "occurred_at", "correlation_id"],
    "properties": {
        "schema_version": {"const": 1},
        "event_id": {"type": "string", "format": "uuid"},
        "event_type": {"enum": ["repository.changed", "webhook.received"]},
        "producer": {"enum": [n[0] for n in NODES]},
        "source_commit": {"pattern": "^[a-f0-9]{40}$"},
        "contract_version": {"type": "string"},
        "occurred_at": {"type": "string", "format": "date-time"},
        "correlation_id": {"type": "string"},
    },
}
ACK_REQUIRED = ["schema_version", "event_id", "event_digest", "node_id", "repository", "ack_status", "received_at", "source_commit", "receiver_commit", "verifier_commit", "correlation_id"]
ACK_SCHEMA = {
    "additionalProperties": False,
    "required": ACK_REQUIRED,
    "properties": {
        "schema_version": {"const": 1},
        "event_id": {"type": "string", "format": "uuid"},
        "event_digest": {"type": "string", "pattern": "^[a-f0-9]{64}$"},
        "node_id": {"enum": [n[0] for n in NODES]},
        "repository": {"enum": [n[1] for n in NODES]},
        "ack_status": {"enum": ["accepted", "rejected"]},
        "rejection_code": {"enum": ["unknown_event_type", "schema_mismatch", "producer_not_registered", "source_commit_invalid", "event_expired", "digest_mismatch", "duplicate_conflict", "repository_identity_mismatch"]},
        "received_at": {"type": "string", "format": "date-time"},
        "source_commit": {"type": "string", "pattern": "^[a-f0-9]{40}$"},
        "receiver_commit": {"type": "string", "pattern": "^[a-f0-9]{40}$"},
        "verifier_commit": {"type": "string", "pattern": "^[a-f0-9]{40}$"},
        "correlation_id": {"type": "string"},
    },
}
REGISTRY = {
    "status": "ci-control-plane-active-runtime-event-transport-not-implemented",
    "nodes": [{"id": n, "repository": r} for n, r in NODES],
}

class MeshLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for name, value in (("registry.json", REGISTRY), ("schema.json", EVENT_SCHEMA), ("ack-schema.json", ACK_SCHEMA)):
            (self.root / name).write_text(json.dumps(value))
        self.event_path = self.root / "event.json"
        create_event(Namespace(
            registry=str(self.root / "registry.json"),
            schema=str(self.root / "schema.json"),
            source_commit="a" * 40,
            correlation_id="test-run:123456789012",
            event_type="repository.changed",
            output=str(self.event_path),
            controlled_test=True,
            event_id=None,
            payload_ref=None,
        ))
        self.event = json.loads(self.event_path.read_text())

    def tearDown(self):
        self.temp.cleanup()

    def write_ack(self, node_id, filename=None, digest_event=None):
        repository = dict(NODES)[node_id]
        path = self.root / (filename or f"{node_id}.json")
        make_ack(Namespace(
            event=str(self.event_path),
            schema=str(self.root / "schema.json"),
            ack_schema=str(self.root / "ack-schema.json"),
            registry=str(self.root / "registry.json"),
            node_id=node_id,
            repository=repository,
            receiver_commit="b" * 40,
            verifier_commit="c" * 40,
            output=str(path),
        ))
        return path


    def test_webhook_event_preserves_deterministic_identity_and_opaque_reference(self):
        event_id = "123e4567-e89b-12d3-a456-426614174000"
        output = self.root / "webhook-event.json"
        create_event(Namespace(
            registry=str(self.root / "registry.json"),
            schema=str(self.root / "schema.json"),
            source_commit="a" * 40,
            correlation_id="webhook:delivery-1234567890",
            event_type="webhook.received",
            output=str(output),
            controlled_test=True,
            event_id=event_id,
            payload_ref="blueski:webhook:main:123e4567-e89b-12d3-a456-426614174001:push:" + "a" * 64,
        ))
        event = json.loads(output.read_text())
        self.assertEqual(event["event_id"], event_id)
        self.assertEqual(event["event_type"], "webhook.received")
        self.assertEqual(event["payload_ref"], "blueski:webhook:main:123e4567-e89b-12d3-a456-426614174001:push:" + "a" * 64)
        self.assertEqual(event["producer"], "actions-rank")

    def test_inactive_registry_allows_only_explicit_controlled_test(self):
        args = Namespace(
            registry=str(self.root / "registry.json"),
            schema=str(self.root / "schema.json"),
            source_commit="a" * 40,
            correlation_id="test-run:123456789012",
            event_type="repository.changed",
            output=str(self.root / "blocked.json"),
            controlled_test=False,
        )
        with self.assertRaisesRegex(ValueError, "transport is inactive"):
            create_event(args)

    def test_non_actions_rank_ledger_producer_is_rejected(self):
        event = dict(self.event)
        event["producer"] = "federation"
        bad_event = self.root / "bad-event.json"
        bad_event.write_text(json.dumps(event))
        with self.assertRaisesRegex(ValueError, "only Actions Rank"):
            make_ack(Namespace(
                event=str(bad_event), schema=str(self.root / "schema.json"),
                ack_schema=str(self.root / "ack-schema.json"), registry=str(self.root / "registry.json"),
                node_id="main", repository=dict(NODES)["main"], receiver_commit="b" * 40,
                verifier_commit="c" * 40, output=str(self.root / "bad-ack.json"),
            ))

    def test_only_poll_job_receives_contents_write(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/reusable-fusion-check.yml").read_text()
        verify = workflow.split("\n  poll:", 1)[0]
        poll = workflow.split("\n  poll:", 1)[1]
        self.assertIn("permissions:\n  contents: read", workflow)
        self.assertIn("permissions:\n      contents: read", verify)
        self.assertIn("if: ${{ github.event_name == 'schedule' || github.event_name == 'workflow_dispatch' || github.event_name == 'push' || github.event_name == 'repository_dispatch' || github.event_name == 'pull_request' }}", poll)
        self.assertIn("permissions:\n      contents: write", poll)
        self.assertNotIn("contents: write", verify)

    def test_data_centre_d1_continuity_is_pinned_and_verified(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/integration-contract.yml").read_text()
        contract = json.loads((root / "integration-contract.json").read_text())
        self.assertIn("ref: 788140cb69100721ea08a0ed813c2a5d2c078a86", workflow)
        self.assertIn("python3 data-centre-source/scripts/validate-d1-continuity-boundary.py", workflow)
        self.assertIn("MAIN_SOURCE_ROOT: testagram-source", workflow)
        self.assertEqual(contract["contract_version"], 126)
        self.assertEqual(contract["data_centre_integration"]["source_commit"], "788140cb69100721ea08a0ed813c2a5d2c078a86")
        self.assertEqual(contract["vps_video_ingestion"]["source_commit"], "d007497138ab4d8bd34f0441d7f8dbb1465de567")
        self.assertFalse(contract["data_centre_integration"]["production_runtime"])

    def test_event_is_metadata_only_and_uses_uuid(self):
        self.assertEqual(str(uuid.UUID(self.event["event_id"])), self.event["event_id"])
        self.assertEqual(self.event["producer"], "actions-rank")
        self.assertNotIn("token", self.event)
        self.assertNotIn("secret", self.event)

    def test_ten_independent_receipts_reconcile_to_complete(self):
        ack_dir = self.root / "acks"
        ack_dir.mkdir()
        for node_id, _ in NODES:
            self.write_ack(node_id, str(ack_dir / f"{node_id}.json"))
        result = reconcile(Namespace(
            event=str(self.event_path),
            registry=str(self.root / "registry.json"),
            ack_schema=str(self.root / "ack-schema.json"),
            ack_dir=str(ack_dir),
            output=str(self.root / "result.json"),
        ))
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["accepted_receivers"], 10)
        self.assertEqual(result["missing_nodes"], [])

    def test_missing_receipt_is_pending_not_complete(self):
        ack_dir = self.root / "acks"
        ack_dir.mkdir()
        for node_id, _ in NODES[:-1]:
            self.write_ack(node_id, str(ack_dir / f"{node_id}.json"))
        result = reconcile(Namespace(
            event=str(self.event_path),
            registry=str(self.root / "registry.json"),
            ack_schema=str(self.root / "ack-schema.json"),
            ack_dir=str(ack_dir),
            output=str(self.root / "result.json"),
        ))
        self.assertEqual(result["status"], "pending")
        self.assertEqual(result["accepted_receivers"], 9)
        self.assertEqual(result["missing_nodes"], ["federated-content"])

    def test_duplicate_receiver_receipt_is_a_conflict(self):
        ack_dir = self.root / "acks"
        ack_dir.mkdir()
        self.write_ack("main", str(ack_dir / "main-a.json"))
        self.write_ack("main", str(ack_dir / "main-b.json"))
        with self.assertRaisesRegex(ValueError, "conflict"):
            reconcile(Namespace(
                event=str(self.event_path),
                registry=str(self.root / "registry.json"),
                ack_schema=str(self.root / "ack-schema.json"),
                ack_dir=str(ack_dir),
                output=str(self.root / "result.json"),
            ))


    def test_ack_source_commit_must_match_the_event(self):
        ack_dir = self.root / "acks"
        ack_dir.mkdir()
        path = self.write_ack("main", str(ack_dir / "main.json"))
        ack = json.loads(path.read_text())
        ack["source_commit"] = "d" * 40
        path.write_text(json.dumps(ack))
        with self.assertRaisesRegex(ValueError, "conflict"):
            reconcile(Namespace(event=str(self.event_path), registry=str(self.root / "registry.json"),
                ack_schema=str(self.root / "ack-schema.json"), ack_dir=str(ack_dir),
                output=str(self.root / "result.json")))

    def test_ack_correlation_id_must_match_the_event(self):
        ack_dir = self.root / "acks"
        ack_dir.mkdir()
        path = self.write_ack("main", str(ack_dir / "main.json"))
        ack = json.loads(path.read_text())
        ack["correlation_id"] = "other-correlation:123456"
        path.write_text(json.dumps(ack))
        with self.assertRaisesRegex(ValueError, "conflict"):
            reconcile(Namespace(event=str(self.event_path), registry=str(self.root / "registry.json"),
                ack_schema=str(self.root / "ack-schema.json"), ack_dir=str(ack_dir),
                output=str(self.root / "result.json")))

    def test_duplicate_is_detected_even_when_first_receipt_is_invalid(self):
        ack_dir = self.root / "acks"
        ack_dir.mkdir()
        first = self.write_ack("main", str(ack_dir / "a-invalid.json"))
        bad = json.loads(first.read_text())
        bad["unexpected"] = "invalid-schema-field"
        first.write_text(json.dumps(bad))
        self.write_ack("main", str(ack_dir / "z-valid.json"))
        with self.assertRaisesRegex(ValueError, "conflict"):
            reconcile(Namespace(event=str(self.event_path), registry=str(self.root / "registry.json"),
                ack_schema=str(self.root / "ack-schema.json"), ack_dir=str(ack_dir),
                output=str(self.root / "result.json")))
        result = json.loads((self.root / "result.json").read_text())
        self.assertTrue(any("duplicate receipt for node main" in item for item in result["conflicts"]))

    def test_accepted_receipt_cannot_carry_rejection_code(self):
        ack_dir = self.root / "acks"
        ack_dir.mkdir()
        path = self.write_ack("main", str(ack_dir / "main.json"))
        ack = json.loads(path.read_text())
        ack["rejection_code"] = "digest_mismatch"
        path.write_text(json.dumps(ack))
        with self.assertRaisesRegex(ValueError, "conflict"):
            reconcile(Namespace(event=str(self.event_path), registry=str(self.root / "registry.json"),
                ack_schema=str(self.root / "ack-schema.json"), ack_dir=str(ack_dir),
                output=str(self.root / "result.json")))


    def test_malformed_json_receipt_is_a_conflict_not_a_crash(self):
        ack_dir = self.root / "acks"
        ack_dir.mkdir()
        (ack_dir / "broken.json").write_text("{not-json")
        with self.assertRaisesRegex(ValueError, "conflict"):
            reconcile(Namespace(event=str(self.event_path), registry=str(self.root / "registry.json"),
                ack_schema=str(self.root / "ack-schema.json"), ack_dir=str(ack_dir),
                output=str(self.root / "result.json")))
        result = json.loads((self.root / "result.json").read_text())
        self.assertTrue(any("unreadable acknowledgment" in item for item in result["conflicts"]))


    def test_webhook_publisher_binds_source_node_delivery_and_payload_digest(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/publish-blueski-webhook.yml").read_text()
        self.assertIn('cron: "*/5 * * * *"', workflow)
        self.assertIn("OUTBOX_URL: https://api.blueski.top/api/webhooks/github/outbox/pending?limit=25", workflow)
        self.assertIn("GH_TOKEN: ${{ github.token }}", workflow)
        self.assertIn('[[ "$digest" =~ ^[a-f0-9]{64}$ ]]', workflow)
        self.assertIn('payload_ref="blueski:webhook:$source_node:$delivery_id:$event_name:$digest"', workflow)
        self.assertIn("Trendyzima/federated-content) source_node=federated-content", workflow)
        self.assertIn("Trendyzima/blogger-and-GitHub-) source_node=main", workflow)
        self.assertNotIn("repository_dispatch:", workflow)
        self.assertNotIn("ACTIONS_RANK_DISPATCH_TOKEN", workflow)

    def test_receiver_rollout_pin_is_allowed_by_mesh_sweep_verifier(self):
        verifier = (Path(__file__).resolve().parent / "verify_fusion_mesh_adapter.py").read_text()
        self.assertIn('LEDGER_ORCHESTRATOR_REF = "68d0df9df6811b34bb85cac00b67c68a1da402a0"', verifier)
        self.assertIn('DEFAULT_ORCHESTRATOR_REF = "68d0df9df6811b34bb85cac00b67c68a1da402a0"', verifier)
        self.assertIn('parser.add_argument("--require-current-verifier"', verifier)
        self.assertIn("if not args.require_current_verifier:", verifier)
        self.assertIn("allowed_refs = {args.expected_actions_rank_ref}", verifier)
        mesh_workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/fusion-mesh.yml").read_text()
        self.assertIn("--require-current-verifier", mesh_workflow)
        self.assertIn("node_id: federated-content", mesh_workflow)
        self.assertNotIn("node_id: data-centre", mesh_workflow)
        self.assertIn("matrix.expected_actions_rank_ref", mesh_workflow)
        self.assertEqual(mesh_workflow.count("expected_actions_rank_ref: 35616a576243babd1775ffa9ea67a42de988508b"), 7)
        self.assertEqual(mesh_workflow.count("expected_actions_rank_ref: 7cbf2312d505ccbdd20b7a1e3bc7b7d7dcb72c8f"), 1)
        self.assertEqual(mesh_workflow.count("expected_actions_rank_ref: 45636a1fdfb4219d8093930fa9fb9bd7d2cd074e"), 1)
        self.assertNotIn("expected_actions_rank_ref: 230ebc1c3a7c78bebee9131cc7a05b9b1816349c", mesh_workflow)
        expected_api_refs = {
            ".github/workflows/fusion-mesh.yml": ("ref: 2995cc1525990116971147c40d4ac6b3eb141812",),
            ".github/workflows/publish-fusion-event.yml": ("ref: 2995cc1525990116971147c40d4ac6b3eb141812",),
            ".github/workflows/reconcile-fusion-acks.yml": ("ref: 2995cc1525990116971147c40d4ac6b3eb141812",),
            ".github/workflows/integration-contract.yml": ("ref: 2995cc1525990116971147c40d4ac6b3eb141812",),
            ".github/workflows/publish-blueski-webhook.yml": ("ref: 2995cc1525990116971147c40d4ac6b3eb141812",),
        }
        for path, refs in expected_api_refs.items():
            workflow = (Path(__file__).resolve().parents[1] / path).read_text()
            for expected_api_ref in refs:
                self.assertIn(expected_api_ref, workflow, path)
        reusable = (Path(__file__).resolve().parents[1] / ".github/workflows/reusable-fusion-check.yml").read_text()
        self.assertIn("ref: 2995cc1525990116971147c40d4ac6b3eb141812", reusable)


    def test_non_string_receiver_identity_is_a_conflict_not_a_crash(self):
        ack_dir = self.root / "acks"
        ack_dir.mkdir()
        (ack_dir / "bad-node.json").write_text(json.dumps({"node_id": []}))
        with self.assertRaisesRegex(ValueError, "conflict"):
            reconcile(Namespace(event=str(self.event_path), registry=str(self.root / "registry.json"),
                ack_schema=str(self.root / "ack-schema.json"), ack_dir=str(ack_dir),
                output=str(self.root / "result.json")))
        result = json.loads((self.root / "result.json").read_text())
        self.assertTrue(any("unknown receiver" in item for item in result["conflicts"]))

    def test_non_object_receipt_is_a_conflict_not_a_crash(self):
        ack_dir = self.root / "acks"
        ack_dir.mkdir()
        (ack_dir / "array.json").write_text(json.dumps(["not", "an", "ack"]))
        with self.assertRaisesRegex(ValueError, "conflict"):
            reconcile(Namespace(event=str(self.event_path), registry=str(self.root / "registry.json"),
                ack_schema=str(self.root / "ack-schema.json"), ack_dir=str(ack_dir),
                output=str(self.root / "result.json")))
        result = json.loads((self.root / "result.json").read_text())
        self.assertTrue(any("not an object" in item for item in result["conflicts"]))


    def test_central_reconciler_collects_ten_receipts_for_the_same_event(self):
        events = self.root / "events"
        sources = self.root / "ack-sources"
        output = self.root / "reconciliation"
        events.mkdir()
        event_path = events / (self.event["event_id"] + ".json")
        event_path.write_text(json.dumps(self.event))
        for node_id, _ in NODES:
            ack_dir = sources / node_id / ".testagram" / "mesh" / "acks"
            ack_dir.mkdir(parents=True)
            self.write_ack(node_id, str(ack_dir / (self.event["event_id"] + ".json")))
        summary = reconcile_all(events, sources, self.root / "registry.json", self.root / "ack-schema.json", output)
        self.assertEqual(summary["status"], "complete")
        self.assertEqual(summary["events"][0]["accepted_receivers"], 10)

    def test_central_reconciler_keeps_missing_receipts_pending(self):
        events = self.root / "events"
        sources = self.root / "ack-sources"
        output = self.root / "reconciliation"
        events.mkdir()
        (events / (self.event["event_id"] + ".json")).write_text(json.dumps(self.event))
        for node_id, _ in NODES[:-1]:
            ack_dir = sources / node_id / ".testagram" / "mesh" / "acks"
            ack_dir.mkdir(parents=True)
            self.write_ack(node_id, str(ack_dir / (self.event["event_id"] + ".json")))
        summary = reconcile_all(events, sources, self.root / "registry.json", self.root / "ack-schema.json", output)
        self.assertEqual(summary["status"], "pending")
        self.assertEqual(summary["events"][0]["missing_nodes"], ["federated-content"])

    def test_central_reconciler_detects_duplicate_receipts_from_one_repository(self):
        events = self.root / "events"
        sources = self.root / "ack-sources"
        output = self.root / "reconciliation"
        events.mkdir()
        (events / (self.event["event_id"] + ".json")).write_text(json.dumps(self.event))
        for node_id, _ in NODES:
            ack_dir = sources / node_id / ".testagram" / "mesh" / "acks"
            ack_dir.mkdir(parents=True)
            self.write_ack(node_id, str(ack_dir / (self.event["event_id"] + ".json")))
        main_ack_dir = sources / "main" / ".testagram" / "mesh" / "acks"
        self.write_ack("main", str(main_ack_dir / "duplicate.json"))
        summary = reconcile_all(events, sources, self.root / "registry.json", self.root / "ack-schema.json", output)
        self.assertEqual(summary["status"], "conflict")
        self.assertTrue(any("duplicate receipt for node main" in item for item in summary["events"][0]["conflicts"]))

    def test_central_reconciler_marks_unavailable_repository_unverified(self):
        events = self.root / "events"
        sources = self.root / "ack-sources"
        output = self.root / "reconciliation"
        events.mkdir()
        (events / (self.event["event_id"] + ".json")).write_text(json.dumps(self.event))
        for node_id, _ in NODES:
            ack_dir = sources / node_id / ".testagram" / "mesh" / "acks"
            ack_dir.mkdir(parents=True)
            self.write_ack(node_id, str(ack_dir / (self.event["event_id"] + ".json")))
        failures = self.root / "fetch-failures.tsv"
        failures.write_text("video-staging\tcould not fetch acknowledgment branch\n")
        summary = reconcile_all(events, sources, self.root / "registry.json", self.root / "ack-schema.json", output, failures)
        self.assertEqual(summary["status"], "unverified")
        self.assertEqual(summary["events"][0]["repository_fetch_failures"][0]["node_id"], "video-staging")

    def test_reconciliation_workflow_is_read_only_and_runs_after_receiver_polls(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/reconcile-fusion-acks.yml").read_text()
        self.assertIn('cron: "7,22,37,52 * * * *"', workflow)
        self.assertIn("permissions:\n  contents: read", workflow)
        self.assertNotIn("contents: write", workflow)
        self.assertIn("Fail on conflicting acknowledgments", workflow)
        self.assertIn('result["status"] in ("conflict", "unverified", "pending")', workflow)
        self.assertIn("fetch --depth=1 --no-tags origin refs/heads/testagram-mesh-events", workflow)
        self.assertIn("fetch --depth=1 --no-tags origin refs/heads/testagram-mesh-acknowledgments", workflow)
        self.assertNotIn("raw.githubusercontent.com", workflow)
        self.assertNotIn("api.github.com/repos/Trendyzima/actions-rank/git/trees", workflow)
        for node_id, repository in NODES:
            self.assertIn(f"{node_id}|{repository}", workflow)


    def test_central_reconciler_marks_invalid_utf8_ack_as_conflict(self):
        events = self.root / "events"
        sources = self.root / "ack-sources"
        output = self.root / "reconciliation"
        events.mkdir()
        (events / (self.event["event_id"] + ".json")).write_text(json.dumps(self.event))
        for node_id, _ in NODES:
            ack_dir = sources / node_id / ".testagram" / "mesh" / "acks"
            ack_dir.mkdir(parents=True)
            if node_id == "main":
                (ack_dir / (self.event["event_id"] + ".json")).write_bytes(b"\xff\xfe")
            else:
                self.write_ack(node_id, str(ack_dir / (self.event["event_id"] + ".json")))
        summary = reconcile_all(events, sources, self.root / "registry.json", self.root / "ack-schema.json", output)
        self.assertEqual(summary["status"], "conflict")
        self.assertTrue(any("unreadable acknowledgment" in item for item in summary["events"][0]["conflicts"]))

if __name__ == "__main__":
    unittest.main()

class WebhookPublisherContractTests(unittest.TestCase):
    def test_publisher_binds_source_node_and_exact_signed_payload_digest(self):
        workflow = Path(".github/workflows/publish-blueski-webhook.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "*/5 * * * *"', workflow)
        self.assertIn("OUTBOX_URL: https://api.blueski.top/api/webhooks/github/outbox/pending?limit=25", workflow)
        self.assertIn("GH_TOKEN: ${{ github.token }}", workflow)
        self.assertIn('payload_ref="blueski:webhook:$source_node:$delivery_id:$event_name:$digest"', workflow)
        self.assertIn("repository-scoped GITHUB_TOKEN", workflow)
        self.assertNotIn("repository_dispatch:", workflow)
        self.assertNotIn("ACTIONS_RANK_DISPATCH_TOKEN", workflow)
        for node_id, repository in NODES:
            self.assertIn(f"{repository}) source_node={node_id} ;;", workflow)

