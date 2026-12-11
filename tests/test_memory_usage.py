def test_oom_counter(host):
    cmd = host.run("awk '$1 == \"oom_kill\" { print $2 }' /proc/vmstat")
    assert cmd.rc == 0
    oom_kill_counter = cmd.stdout.strip()
    assert oom_kill_counter, "oom_kill counter missing from /proc/vmstat"
    assert int(oom_kill_counter) == 0


def _read_meminfo_kb(host):
    cmd = host.run("cat /proc/meminfo")
    assert cmd.rc == 0

    meminfo = {}
    for line in cmd.stdout.splitlines():
        key, _, value = line.partition(":")
        parts = value.strip().split()
        if parts:
            meminfo[key] = int(parts[0])

    return meminfo


def test_ram_usage_below_70_percent(host):
    meminfo = _read_meminfo_kb(host)
    mem_total_kb = meminfo.get("MemTotal", 0)
    assert mem_total_kb > 0, "MemTotal missing or invalid in /proc/meminfo"

    mem_available_kb = meminfo.get("MemAvailable")
    assert mem_available_kb, "MemAvailable missing or invalid in /proc/meminfo"

    mem_available_kb = max(0, min(mem_available_kb, mem_total_kb))
    mem_used_kb = mem_total_kb - mem_available_kb
    mem_used_percent = (mem_used_kb * 100.0) / mem_total_kb

    assert mem_used_percent < 70.0, (
        f"RAM usage is too high: {mem_used_percent:.2f}% "
        f"(used={mem_used_kb}kB total={mem_total_kb}kB)"
    )

