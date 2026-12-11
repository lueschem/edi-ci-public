import pytest


def _extract_subvolume_names(command_output):
    subvolumes = list()
    for line in command_output.splitlines():
        line = line.strip()
        if not line:
            continue
        subvolume_info = line.split()
        assert len(subvolume_info) == 9
        subvolume_name = subvolume_info[-1]
        subvolumes.append(subvolume_name)

    return subvolumes


def test_machine_id(host):
    assert host.file("/etc/machine-id").exists


def test_snapshot_setup(host, device_info):
    if device_info.rootfs_type() != "btrfs":
        pytest.skip("Not a btrfs device")

    mender_provides = {}
    available_subvolumes = list()
    ro_subvolumes = list()

    with host.sudo():
        cmd = host.run("mender-update show-provides")
        assert cmd.rc == 0

        for line in cmd.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            if "=" in line:
                key, value = line.split("=", 1)
                mender_provides[key.strip()] = value.strip()

        cmd = host.run("btrfs subvolume list /")
        assert cmd.rc == 0
        available_subvolumes = _extract_subvolume_names(cmd.stdout)
        cmd = host.run("btrfs subvolume list -r /")
        assert cmd.rc == 0
        ro_subvolumes = _extract_subvolume_names(cmd.stdout)


    assert "factory" in available_subvolumes
    assert "factory" in ro_subvolumes
    assert "@" in available_subvolumes
    assert "@" not in ro_subvolumes
    factory = mender_provides.get("rootfs-image.factory")
    baseline = mender_provides.get("rootfs-image.baseline")
    version = mender_provides.get("rootfs-image.version")
    assert baseline
    assert factory
    assert version
    if factory != baseline:
        assert "baseline" in available_subvolumes
        assert "baseline" in ro_subvolumes


def test_btrfs_mount_options(host, device_info):
    if device_info.rootfs_type() != "btrfs":
        pytest.skip("Not a btrfs device")

    cmd = host.run("findmnt -n -o options /")
    assert cmd.rc == 0

    mount_options = cmd.stdout.strip().split(",")
    assert "subvol=/@" in mount_options
    assert "noatime" in mount_options
    assert "rw" in mount_options
