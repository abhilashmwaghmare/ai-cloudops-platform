"""Configurable pricing catalog (USD/month estimated) for cost calculations.

NOTE: These are educational reference estimates based on public on-demand rates.
They are NOT live AWS billing data. Always check AWS Pricing Calculator for production.
"""

HOURS_PER_MONTH = 730

INSTANCE_HOURLY_RATES_USD: dict[str, float] = {
    "t3.micro": 0.0104,
    "t3.small": 0.0208,
    "t3.medium": 0.0416,
    "t3.large": 0.0832,
    "t3.xlarge": 0.1664,
    "m5.large": 0.096,
    "m5.xlarge": 0.192,
    "m5.2xlarge": 0.384,
    "c5.large": 0.085,
    "c5.xlarge": 0.17,
    "r5.large": 0.126,
    "db.t3.micro": 0.017,
    "db.t3.small": 0.034,
    "db.t3.medium": 0.068,
    "db.m5.large": 0.171,
    "gp3-500gb": 0.0548,
    "gp3-1tb": 0.1096,
    "s3-standard-500gb": 0.0158,
}

DOWNSIZE_MAP: dict[str, str] = {
    "m5.2xlarge": "m5.xlarge",
    "m5.xlarge": "m5.large",
    "m5.large": "t3.medium",
    "c5.xlarge": "c5.large",
    "c5.large": "t3.medium",
    "t3.xlarge": "t3.large",
    "t3.large": "t3.medium",
    "t3.medium": "t3.small",
    "t3.small": "t3.micro",
    "db.m5.large": "db.t3.medium",
    "db.t3.medium": "db.t3.small",
    "db.t3.small": "db.t3.micro",
    "gp3-1tb": "gp3-500gb",
}


def get_hourly_rate(instance_type: str | None) -> float:
    if not instance_type:
        return INSTANCE_HOURLY_RATES_USD["t3.micro"]
    return INSTANCE_HOURLY_RATES_USD.get(instance_type.lower(), 0.0416)


def estimate_monthly_cost(instance_type: str | None) -> float:
    return round(get_hourly_rate(instance_type) * HOURS_PER_MONTH, 2)


def suggest_downsize(instance_type: str | None) -> tuple[str | None, float]:
    if not instance_type:
        return None, 0.0
    key = instance_type.lower()
    target = DOWNSIZE_MAP.get(key)
    if not target:
        return None, 0.0
    savings = round(estimate_monthly_cost(key) - estimate_monthly_cost(target), 2)
    return target, max(savings, 0.0)
