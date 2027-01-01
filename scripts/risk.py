# Strategy pattern: one factor class per category, all sharing RiskFactor.score()

class RiskFactor:
    """Base class. Turns a claim value into risk points using its own table."""
    name = "factor"          # which key to read from the claim
    label = "Factor"         # display name on front end
    points_table = {}        # value -> points (each subclass fills this)

    def score(self, value):
        return self.points_table.get(value, 0)   # unknown fallback value -> 0 (safe)


class FaultFactor(RiskFactor):
    name = "fault"
    label = "Fault"
    points_table = {
        "Policy Holder": 1,
        "Third Party": 0,
    }


class BasePolicyFactor(RiskFactor):
    name = "base_policy"
    label = "Base policy"
    points_table = {
        "All Perils": 2,
        "Collision": 1,
        "Liability": 0,
    }


class VehicleCategoryFactor(RiskFactor):
    name = "vehicle_category"
    label = "Vehicle category"
    points_table = {
        "Utility": 2,
        "Sedan": 1,
        "Sport": 0,
    }


class PastClaimsFactor(RiskFactor):
    name = "past_number_of_claims"
    label = "Past number of claims"
    points_table = {
        "none": 1,
        "1": 1,
        "2 to 4": 0,
        "more than 4": 0,
    }


class AgeBandFactor(RiskFactor):
    name = "age_of_policyholder"
    label = "Age band"
    points_table = {
        "16 to 17": 2,
        "18 to 20": 2,
        "21 to 25": 2,
        "26 to 30": 0,
        "31 to 35": 1,
        "36 to 40": 0,
        "41 to 50": 0,
        "51 to 65": 0,
        "over 65": 0,
    }


class AccidentAreaFactor(RiskFactor):
    name = "accident_area"
    label = "Accident area"
    points_table = {
        "Rural": 1,
        "Urban": 0,
    }

class RiskScorer:
    """Holds the factors, scores a claim, and classifies the result."""

    def __init__(self, factors):
        self.factors = factors                 # list of RiskFactor objects

    def assess(self, claimSelected):
        total = 0
        breakdown = []
        for factor in self.factors:
            valueSelected = claimSelected[factor.name]         # the user's choice for this factor
            points = factor.score(valueSelected)       # look it up in that factor's table
            total += points                    # add to the running total
            breakdown.append((factor.label, valueSelected, points))   # for the "why"
        level = self.classify(total)
        return total, level, breakdown

    @staticmethod
    def classify(total):
        if total >= 6:
            return "High"
        elif total >= 4:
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