import os

class Config:
    SECRET_KEY = os.environ.get('FLASK_SECRET_KEY') or 'fallback_weak_key'


NEWS_API_KEY = "5a7ab86910324f9892f07f6acc531a7c"