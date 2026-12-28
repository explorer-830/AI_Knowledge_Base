import unittest
from unittest.mock import patch

from fastapi import HTTPException
from backend.utils import api_errors


class ApiErrorTests(unittest.TestCase):
    def test_preserves_http_errors(self):
        for status in (400, 404, 413):
            error = HTTPException(status_code=status, detail="业务错误")
            with self.assertRaises(HTTPException) as caught:
                with api_errors.handle_api_errors("操作失败"):
                    raise error
            self.assertIs(caught.exception, error)

    def test_logs_unexpected_error_without_exposing_details(self):
        error = RuntimeError("internal details")
        with patch.object(api_errors, "logger") as logger:
            with self.assertRaises(HTTPException) as caught:
                with api_errors.handle_api_errors("操作失败"):
                    raise error
        logger.exception.assert_called_once()
        self.assertEqual(caught.exception.status_code, 500)
        self.assertEqual(caught.exception.detail, "操作失败")
        self.assertIs(caught.exception.__cause__, error)
