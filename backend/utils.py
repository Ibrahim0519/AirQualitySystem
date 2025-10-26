def categorize_aqi(aqi):
    """Convert numerical AQI into category and health message."""
    if aqi <= 50:
        return "Good", "Air quality is considered satisfactory."
    elif aqi <= 100:
        return "Moderate", "Acceptable, but some pollutants may affect sensitive people."
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups", "People with respiratory issues should limit outdoor activity."
    elif aqi <= 200:
        return "Unhealthy", "Everyone may begin to experience health effects."
    else:
        return "Very Unhealthy", "Health alert: everyone may experience more serious effects."
