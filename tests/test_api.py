
import json
import os
import unittest
import urllib.request
import urllib.error

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8080")


def api_request(path, method="GET", data=None):
    request = urllib.request.Request(
        BASE_URL + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type": "application/json"},
        method=method
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read())


class TestFormFlow(unittest.TestCase):

    def test_health(self):
        status, body = api_request("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "healthy")
        self.assertEqual(body["database"], "connected")

    def test_version(self):
        status, body = api_request("/api/version")
        self.assertEqual(status, 200)
        self.assertEqual(body["application"], "FormFlow")
        self.assertTrue(body["version"])

    def test_invalid_submission(self):
        status, body = api_request(
            "/api/submissions", "POST", {}
        )
        self.assertEqual(status, 400)

    def test_create_and_retrieve(self):
        data = {
            "name": "Automated Test User",
            "email": "automation@example.com",
            "message": "Automated integration test"
        }

        status, body = api_request(
            "/api/submissions", "POST", data
        )
        self.assertEqual(status, 201)
        submission_id = body["id"]

        status, records = api_request("/api/submissions")
        self.assertEqual(status, 200)
        self.assertTrue(
            any(record["id"] == submission_id for record in records)
        )


if __name__ == "__main__":
    unittest.main()
