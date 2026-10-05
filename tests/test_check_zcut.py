import pytest
from unittest.mock import MagicMock
from camlib import CNCjob


def test_check_zcut_all_branches():
    job = CNCjob.__new__(CNCjob)
    job.app = MagicMock()

    # Positive zcut is converted to negative
    res_pos = job.check_zcut(1.5)
    assert res_pos == -1.5

    # Zero zcut returns 'fail' (safe sentinel, not None)
    res_zero = job.check_zcut(0)
    assert res_zero == "fail"
    assert res_zero is not None

    # Negative zcut is returned as is
    res_neg = job.check_zcut(-2.0)
    assert res_neg == -2.0
