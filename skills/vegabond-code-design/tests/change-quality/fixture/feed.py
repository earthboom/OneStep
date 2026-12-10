from desk import available


def slots(venue):
    return [hour for hour in range(24) if available({}, hour)]
