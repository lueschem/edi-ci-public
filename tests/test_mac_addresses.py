def test_mac_address_uniqueness(host):
    cmd = host.run("readlink -f /sys/class/net/*")
    assert cmd.rc == 0
    mac_addresses = list()
    for line in cmd.stdout.splitlines():
        if "/virtual/" not in line and "net/can" not in line:
            mac_address = host.file(f"{ line }/address").content_string.strip()
            assert mac_address not in mac_addresses, f"{mac_address} is not unique"
            mac_addresses.append(mac_address)

    assert len(mac_addresses) >= 1
