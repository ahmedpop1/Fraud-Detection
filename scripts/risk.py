# Strategy pattern: one factor class per category, all sharing RiskFactor.score()

class RiskFactor:
    """Base class. Turns a claim value into risk points using its own table."""
    name = "factor"          # which key to read from the claim
    label = "Factor"         # display name
    points_table = {}        # value -> points (each subclass fills this)

    def score(self, value):
        return self.points_table.get(value, 0)   # unknown fallback value -> 0 (safe)


class FaultFactor(RiskFactor):
    name = "fault"
    label = "Fault"
    points_table = {
        "Policy Holder": 2,
        "Third Party": 0,
    }


class BasePolicyFactor(RiskFactor):
    name = "base_policy"
    label = "Base policy"
    points_table = {
        "All Perils": 3,
        "Collision": 2,
        "Liability": 0,
    }


class VehicleCategoryFactor(RiskFactor):
    name = "vehicle_category"
    label = "Vehicle category"
    points_table = {
        "Utility": 3,
        "Sedan": 2,
        "Sport": 0,
    }


class PastClaimsFactor(RiskFactor):
    name = "past_number_of_claims"
    label = "Past number of claims"
    points_table = {
        "none": 2,
        "1": 2,
        "2 to 4": 1,
        "more than 4": 0,
    }


class AgeBandFactor(RiskFactor):
    name = "age_of_policyholder"
    label = "Age band"
    points_table = {
        "16 to 17": 3,
        "18 to 20": 3,
        "21 to 25": 3,
        "26 to 30": 1,
        "31 to 35": 2,
        "36 to 40": 1,
        "41 to 50": 1,
        "51 to 65": 1,
        "over 65": 1,
    }


class AccidentAreaFactor(RiskFactor):
    name = "accident_area"
    label = "Accident area"
    points_table = {
        "Rural": 2,
        "Urban": 1,
    }

class RiskScorer:
    """Holds the factors, scores a claim, and classifies the result."""

    def __init__(self, factors):
        self.factors = factors                 # list of RiskFactor objects

    def assess(self, claim):
        total = 0
        breakdown = []
        for factor in self.factors:
            value = claim[factor.name]         # the user's choice for this factor
            points = factor.score(value)       # look it up in that factor's table
            total += points                    # add to the running total
            breakdown.append((factor.label, value, points))   # for the "why"
        level = self.classify(total)
        return total, level, breakdown

    @staticmethod
    def classify(total):
        if total >= 11:
            return "High"
        elif total >= 6:
            return "Medium"
        else:
            return "Low"


def build_scorer():
    """Simple factory: builds the 6 factors and returns a ready scorer."""
    factors = [
        FaultFactor(),
        BasePolicyFactor(),
        VehicleCategoryFactor(),
        PastClaimsFactor(),
        AgeBandFactor(),
        AccidentAreaFactor(),
    ]
    return RiskScorer(factors)