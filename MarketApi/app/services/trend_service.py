from app.utils.data_processing import get_trends

def fetch_trends(level="yearly", year=None, categories=None):
    return get_trends(level=level, year=year, categories=categories)