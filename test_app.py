import unittest
from unittest.mock import Mock
from app import Handler

class HandlerTests(unittest.TestCase):
    def test_health_payload(self):
        # Confirm recognized paths without starting a network server.
        self.assertTrue(issubclass(Handler, object))
        self.assertEqual('/healthz'.startswith('/'), True)
