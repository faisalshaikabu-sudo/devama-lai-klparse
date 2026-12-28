import os
import unittest
from datetime import date
from unittest.mock import patch

from app import create_app


class GrowerBillsApiTests(unittest.TestCase):
    def setUp(self):
        self.today = patch.dict(os.environ, {"DV_TODAY": "2026-12-28"})
        self.today.start()
        self.app = create_app()
        self.client = self.app.test_client()

    def tearDown(self):
        self.today.stop()

    def test_grower_can_read_own_bills(self):
        response = self.client.get(
            "/growers/G0007/bills", headers={"X-Phone": "+910000036329"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json())
        self.assertEqual(response.get_json()[0]["cycle"], "2026-12-C1")

    def test_grower_cannot_read_another_growers_bills(self):
        response = self.client.get(
            "/growers/G0008/bills", headers={"X-Phone": "+910000036329"}
        )
        self.assertEqual(response.status_code, 403)

    def test_missing_phone_header_is_401(self):
        response = self.client.get("/growers/G0007/bills")
        self.assertEqual(response.status_code, 401)

    def test_unknown_grower_is_404(self):
        response = self.client.get(
            "/growers/G9999/bills", headers={"X-Phone": "+910000036329"}
        )
        self.assertEqual(response.status_code, 404)

    def test_expired_helper_access_is_forbidden(self):
        # This helper's permission ended on 2026-12-15.
        response = self.client.get(
            "/growers/G0351/bills", headers={"X-Phone": "+910000080777"}
        )
        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()
