import copy
import os
import unittest
from pathlib import Path

TEST_DIR = Path(__file__).resolve().parents[1] / ".test-runtime"
TEST_DIR.mkdir(exist_ok=True)
os.environ["PI_GPIO_GATEWAY_MOCK_GPIO"] = "1"
os.environ["PI_GPIO_GATEWAY_CONFIG"] = str(TEST_DIR / "config.json")
os.environ["PI_GPIO_GATEWAY_LOG"] = str(TEST_DIR / "gateway.log")

import app  # noqa: E402


class GatewayTests(unittest.TestCase):
    def test_dashboard_renders(self):
        response = app.app.test_client().get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"GPIO inputs", response.data)

    def test_output_commands(self):
        config = copy.deepcopy(app.gateway.config)
        config["gpos"][0]["enabled"] = True
        app.gateway.validate_config(config)
        app.gateway.config = config
        app.gateway.configure_gpio()
        ok, _ = app.gateway.handle_command("GPO1 ON", "127.0.0.1")
        self.assertTrue(ok)
        self.assertTrue(app.gateway.output_status[0]["state"])
        ok, _ = app.gateway.handle_command("GPO1 OFF", "127.0.0.1")
        self.assertTrue(ok)
        self.assertFalse(app.gateway.output_status[0]["state"])

    def test_gpio_collision_is_rejected(self):
        config = copy.deepcopy(app.gateway.config)
        config["gpos"][0]["enabled"] = True
        config["gpos"][0]["pin"] = 17
        with self.assertRaises(ValueError):
            app.gateway.validate_config(config)

    def test_source_ip_restriction(self):
        config = copy.deepcopy(app.gateway.config)
        config["gpos"][0].update(enabled=True, pin=18, allowed_source="10.0.0.25")
        app.gateway.config = config
        app.gateway.configure_gpio()
        ok, _ = app.gateway.handle_command("GPO1 ON", "10.0.0.99")
        self.assertFalse(ok)
        self.assertFalse(app.gateway.output_status[0]["state"])


if __name__ == "__main__":
    unittest.main()
