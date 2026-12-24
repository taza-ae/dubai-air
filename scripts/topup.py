"""Top up a daily table without damaging the days it already holds. Used by the monthly update."""


def merge_days(old, new, counts=("hours",)):
    """Return old and new daily rows joined, both as {date: row}.

    A new row replaces the old one only when it rests on at least as many reports, in every column of `counts`.
    A partial download therefore cannot thin out a finished day. The usual case is 1 January: the archives keep files
    by UTC year, so the first four local hours of the year stand in the file of the year before.
    """
    out = dict(old)
    for day, row in new.items():
        have = out.get(day)
        if have and any(int(row[c] or 0) < int(have.get(c) or 0) for c in counts):
            continue
        out[day] = row
    return out
