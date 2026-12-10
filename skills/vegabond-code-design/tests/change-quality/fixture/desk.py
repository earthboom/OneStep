from policy import permits


def available(venue, hour):
    return permits(venue, hour)
