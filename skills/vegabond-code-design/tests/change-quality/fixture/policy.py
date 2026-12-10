DEFAULT = [(9, 17)]


def permits(venue, hour):
    windows = venue.get("booking_windows") or DEFAULT
    return any(start <= hour <= end for start, end in windows)
