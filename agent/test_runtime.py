import unittest
from unittest.mock import Mock
from .runtime import run


class Routing(unittest.TestCase):
    def setUp(self):
        self.tool = Mock(return_value={"cpu_pct": 12})
        self.registry = {"read": ({}, self.tool)}

    def route(self, message):
        api = Mock(side_effect=[{"message": message}, {"message": {"content":"12%"}}])
        return run("query", "test", api, self.registry)["status"]

    def test_text(self):
        self.assertEqual(self.route({"content": '{"name":"read","arguments":{}}'}), "text_call")
        self.tool.assert_not_called()

    def test_direct(self):
        self.assertEqual(self.route({"content":"answer"}), "no_call")
        self.tool.assert_not_called()

    def test_block(self):
        for name, args, count in [("write",{},1), ("read",{"x":1},1), ("read",{},2)]:
            call = {"function":{"name":name, "arguments":args}}
            self.assertEqual(self.route({"tool_calls":[call]*count}), "rejected")
        self.tool.assert_not_called()

    def test_execute(self):
        call = {"function":{"name":"read","arguments":{}}}
        self.assertEqual(self.route({"tool_calls":[call]}), "executed")
        self.tool.assert_called_once_with()
