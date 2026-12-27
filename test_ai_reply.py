"""Run with: python -m unittest"""

import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock

import ai_reply


class FakeModel(BaseHTTPRequestHandler):
    """Answers like an AI service, and refuses the key "expired"."""

    def send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.send(200, {"object": "list", "data": [{"id": "small-model", "object": "model"}]})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.headers["Authorization"] == "Bearer expired":
            return self.send(401, {"error": {"message": "bad key"}})
        text = f"answer from {body['model']}"
        self.send(200, {"choices": [{"index": 0, "message": {"role": "assistant", "content": text}}]})

    def log_message(self, *args):
        pass


class ReplyTest(unittest.TestCase):
    def setUp(self):
        server = HTTPServer(("127.0.0.1", 0), FakeModel)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.url = f"http://127.0.0.1:{server.server_port}/v1"

        self.saved = {}
        services = [{**service, "url": self.url} for service in ai_reply.SERVICES]
        for patch in (
            mock.patch.object(ai_reply, "SERVICES", services),
            mock.patch.object(ai_reply, "LOCAL_URL", self.url),
            mock.patch.dict(ai_reply.os.environ, clear=True),
            mock.patch.object(ai_reply.details.my_details, "API_KEYS", {"groq": "ENTER API KEY HERE"}),
            mock.patch.object(ai_reply.keyring, "get_password", lambda service, name: self.saved.get(name)),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def test_uses_the_key_saved_on_the_computer(self):
        self.saved["groq"] = "good"
        self.assertEqual(ai_reply.Reply("hello"), "answer from openai/gpt-oss-20b")

    def test_uses_the_key_entered_in_my_details(self):
        ai_reply.details.my_details.API_KEYS["groq"] = "good"
        self.assertEqual(ai_reply.Reply("hello"), "answer from openai/gpt-oss-20b")

    def test_finds_only_mobile_numbers_that_are_entered(self):
        contacts = {"friend": "+910000000000", "mummy": "ENTER MOBILE NUMBER HERE"}
        with mock.patch.object(ai_reply.details.my_details, "CONTACTS", contacts):
            self.assertEqual(ai_reply.details.mobile_number("Friend"), "+910000000000")
            self.assertIsNone(ai_reply.details.mobile_number("mummy"))
            self.assertIsNone(ai_reply.details.mobile_number("someone else"))

    def test_uses_the_name_only_when_it_is_entered(self):
        for entered, shown in (("ENTER YOUR NAME HERE", "You"), ("Asha", "Asha")):
            with mock.patch.object(ai_reply.details.my_details, "YOUR_NAME", entered):
                self.assertEqual(ai_reply.details.user_name(), shown)

    def test_uses_a_key_from_the_environment(self):
        ai_reply.os.environ["GEMINI_API_KEY"] = "good"
        self.assertEqual(ai_reply.Reply("hello"), "answer from gemini-3.5-flash-lite")

    def test_tries_the_next_key_when_one_has_expired(self):
        self.saved.update(groq="expired", openrouter="good")
        self.assertEqual(ai_reply.Reply("hello"), "answer from openrouter/free")

    def test_uses_the_local_model_without_a_key(self):
        self.assertEqual(ai_reply.Reply("hello"), "answer from small-model")

    def test_says_so_when_nothing_is_available(self):
        with mock.patch.object(ai_reply, "LOCAL_URL", "http://127.0.0.1:9/v1"):
            self.assertEqual(ai_reply.Reply("hello"), ai_reply.NOTHING_FOUND)


if __name__ == "__main__":
    unittest.main()
