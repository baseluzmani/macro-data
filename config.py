# FRED API Configuration
# Get your free API key at: https://fred.stlouisfed.org/docs/api/api_key.html

FRED_API_KEY = "35ce71d413d818e6a115ec2a4e53241f"  # Replace with your actual key

# Series definitions
# Each series: (id, name, units, frequency, category)
FRED_SERIES = [
    # Treasury Yields
    ("DGS2", "2-Year Treasury Constant Maturity Rate", "Percent", "Daily", "Treasury Yield"),
    ("DGS5", "5-Year Treasury Constant Maturity Rate", "Percent", "Daily", "Treasury Yield"),
    ("DGS10", "10-Year Treasury Constant Maturity Rate", "Percent", "Daily", "Treasury Yield"),
    ("DGS30", "30-Year Treasury Constant Maturity Rate", "Percent", "Daily", "Treasury Yield"),
    
    # Spreads
    ("T10Y2Y", "10-Year Treasury Minus 2-Year Treasury", "Percent", "Daily", "Spread"),
    ("T10Y3M", "10-Year Treasury Minus 3-Month Treasury", "Percent", "Daily", "Spread"),
    
    # Policy Rates
    ("DFEDTARU", "Federal Funds Target Range - Upper Limit", "Percent", "Daily", "Policy Rate"),
    ("DFEDTARL", "Federal Funds Target Range - Lower Limit", "Percent", "Daily", "Policy Rate"),
    
    # Inflation
    ("CPIAUCSL", "Consumer Price Index for All Urban Consumers: All Items", 
     "Index 1982-1984=100", "Monthly", "Inflation"),
    
    # Recession Indicator
    ("USREC", "NBER based Recession Indicators for the United States", 
     "Binary (1=Recession)", "Monthly", "Economic Indicator"),
]

# Database path
DB_PATH = "data/macro.db"

# Fetch settings
FIRST_RUN_DAYS = None  # None = fetch all history on first run
REIMPORT_DAYS = 30     # Always reimport last 30 days to catch revisions
