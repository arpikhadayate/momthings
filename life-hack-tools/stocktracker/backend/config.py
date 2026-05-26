import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration"""
    FMP_API_KEY = os.getenv('FMP_API_KEY')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///portfolio.db')
    CACHE_TTL = 24 * 3600  # 24 hours in seconds
    
    if not FMP_API_KEY:
        raise ValueError("FMP_API_KEY environment variable is not set. Please add it to .env file or Render environment variables.")

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'

# Select config based on environment
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig
}

def get_config():
    env = os.getenv('FLASK_ENV', 'development')
    return config.get(env, DevelopmentConfig)
