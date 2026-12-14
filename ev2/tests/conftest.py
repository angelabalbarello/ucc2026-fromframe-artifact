def pytest_configure(config):
    config.addinivalue_line("markers", "slow: generates one EV2 development seed (14001)")
