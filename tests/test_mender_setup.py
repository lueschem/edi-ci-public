import pytest
import json


def test_upgrade_available(host):
    with host.sudo():
        cmd = host.run("fw_printenv upgrade_available")
        assert cmd.rc == 0
        assert "upgrade_available=0" in cmd.stdout


@pytest.mark.parametrize("config_key, min_value",  [
    ("InventoryPollIntervalSeconds", 28800),
    ("UpdatePollIntervalSeconds", 1800),
])
def test_poll_intervals(host, config_key, min_value):
    with host.sudo():
        mender_config = json.loads(host.file("/etc/mender/mender.conf").content_string)
        assert mender_config[config_key] >= min_value, f"invalid poll interval for {config_key}, must be >= {min_value}"
