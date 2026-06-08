import xindustry


def test_package_exposes_version():
    assert isinstance(xindustry.__version__, str)
    assert xindustry.__version__
