import pathlib
import unittest

WORKFLOW = pathlib.Path(__file__).resolve().parents[1] / ".github/workflows/publish-blueski-webhook.yml"

class WebhookPublisherRetryContract(unittest.TestCase):
    def test_only_missing_endpoint_is_a_noop_and_503_is_retryable(self):
        source = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn('if [[ "$status" == "404" ]]; then', source)
        self.assertIn('if [[ "$status" == "503" ]]; then', source)
        self.assertIn("preserve pending work and retry on the next scheduled run", source)
        self.assertNotIn('[[ "$status" == "404" || "$status" == "503" ]]', source)

if __name__ == "__main__":
    unittest.main()
