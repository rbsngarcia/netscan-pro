from netscan.utils import expand_targets

def test_expand_targets_single():
    assert expand_targets("192.168.0.1") == ["192.168.0.1"]

def test_expand_targets_list():
    out = expand_targets("192.168.0.1,192.168.0.2")
    assert out == ["192.168.0.1", "192.168.0.2"]

def test_expand_targets_range():
    out = expand_targets("192.168.0.1-192.168.0.3")
    assert out == ["192.168.0.1", "192.168.0.2", "192.168.0.3"]

def test_expand_targets_cidr():
    # Apenas verifica que retorna >= 1 IP (não sabemos a rede local do runner)
    out = expand_targets("192.168.0.0/30")
    assert len(out) == 2  # /30 tem 2 hosts utilizáveis