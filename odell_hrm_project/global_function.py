import math

def custom_round(value):
    if value - int(value) >= 0.5:
        return math.ceil(value)  # Always round up
    else:
        return math.floor(value)  # Always round down
