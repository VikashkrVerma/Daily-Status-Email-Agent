from ratelimit import limits, sleep_and_retry

ONE_MINUTE = 60

def rate_limited(calls=30, period=ONE_MINUTE):
    def inner(func):
        return sleep_and_retry(limits(calls=calls, period=period)(func))
    return inner
