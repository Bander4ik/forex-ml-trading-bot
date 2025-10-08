"""
Forex ML Trading System - Пакет для торгівлі на валютному ринку з використанням ML
"""

__version__ = '1.0.0'
__author__ = 'Forex ML Trading Team'

from .data_loader import ForexDataLoader
from .technical_indicators import TechnicalIndicators
from .feature_engineering import FeatureEngineer
from .model import TradingModel
from .signal_generator import SignalGenerator, TradingStrategy
from .backtester import Backtester

__all__ = [
    'ForexDataLoader',
    'TechnicalIndicators',
    'FeatureEngineer',
    'TradingModel',
    'SignalGenerator',
    'TradingStrategy',
    'Backtester'
]
