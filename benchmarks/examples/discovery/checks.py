from orders import checkout


def test_boundary():
    assert checkout(9)
    assert not checkout(10)
