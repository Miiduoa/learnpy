def summarize(values):
    total = 0

    for value in values:
        if value > 0:
            total += value

    return total


print(summarize([3, -2, 5]))
