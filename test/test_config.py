from py_connect_etl.config import TomorrowApiConfig, RetryPolicy


def test_config_api_key():
    api_key = TomorrowApiConfig.api_key()

    assert api_key is not None 
    assert isinstance(api_key, str)

def test_config_base_endpoint():
    base_endpoint = TomorrowApiConfig.base_endpoint()

    assert base_endpoint is not None 
    assert isinstance(base_endpoint, str)
    assert base_endpoint.endswith("/")

def test_config_retry_policy():
    retry_policy = TomorrowApiConfig.retry_policy()

    assert retry_policy is not None 
    assert isinstance(retry_policy, RetryPolicy)
    assert isinstance(retry_policy.max_attempts, int)
    assert isinstance(retry_policy.delay_seconds, float)
    assert isinstance(retry_policy.slowdown_multiplier, float)
    assert isinstance(retry_policy.max_delay_seconds, float)
    assert type(retry_policy.exponential_slowdown) == bool
