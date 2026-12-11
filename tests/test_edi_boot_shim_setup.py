import pytest


@pytest.mark.parametrize("variable, unexpected_values",  [
    ("BOOTLOADER_DIRECTORY", ["", "/boot/image-kernel"]),
    ("BOOT_COMMAND_TEMPLATE", [""]),
])
def test_edi_boot_shim_configuration(host, variable, unexpected_values):
    cmd = host.run(f"DEBIAN_ARCHITECTURE=""$(dpkg --print-architecture)""; "
                   f"source /etc/edi-boot-shim/edi-boot-shim.cfg.d/multiboot.cfg && echo ${{{ variable }}}")
    assert cmd.rc == 0

    file_name = cmd.stdout.strip()
    assert file_name not in unexpected_values
    assert host.file(file_name).exists
