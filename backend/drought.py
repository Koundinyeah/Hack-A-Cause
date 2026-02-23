# drought.py

def calculate_rainfall_deviation(rainfall, normal):
    return ((rainfall - normal) / normal) * 100


def calculate_groundwater_decline(current, previous):
    return current - previous


def calculate_wsi(rainfall_dev, groundwater_decline):
    wsi = abs(rainfall_dev) * 0.