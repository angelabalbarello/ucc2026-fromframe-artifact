def pytest_configure(config):
    config.addinivalue_line("markers", "slow: generates the retired integration seed 14001 (never a selection seed)")
