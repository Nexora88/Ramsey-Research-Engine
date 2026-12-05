from rre.native import native_available


def test_native_backend_status_is_boolean():
    assert isinstance(native_available(), bool)
