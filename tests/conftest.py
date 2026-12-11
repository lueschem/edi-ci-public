from pytest import fixture


class DeviceInfo:
    def __init__(self, host):
        self.host = host
        self.cache = dict()

    def rootfs_type(self):
        rootfs_type = self.cache.get('rootfs_type')
        if not rootfs_type:
            cmd = self.host.run("lsblk -lno FSTYPE,MOUNTPOINTS")
            assert cmd.rc == 0
            rootfs_type = ""
            for line in cmd.stdout.splitlines():
                content = line.split()
                if len(content) == 2 and content[1] == "/":
                    rootfs_type = content[0]

            assert rootfs_type in ["ext4", "btrfs"]
            self.cache['rootfs_type'] = rootfs_type
        return rootfs_type


@fixture(scope='module')
def device_info(host):
    return DeviceInfo(host)
