. "$EVAL_LIB/repo.sh"
billing
mkdir -p crm docs
cat > crm/convert.py <<'P'
from dataclasses import dataclass


@dataclass
class Subsidy:
    base_rate: float | None = None
    income_bonus: float | None = None
    speed_bonus: float | None = None
    efficiency_bonus: float | None = None
    max_cost: int | None = None
    units: int | None = None
    owner_occupied: bool | None = None
    approved_on: str | None = None


def to_subsidy(record):
    return Subsidy(
        base_rate=record.get("Base_Rate__c"),
        speed_bonus=record.get("Speed_Bonus__c"),
        efficiency_bonus=record.get("Efficency_Bonus__c"),
        max_cost=record.get("Max_Cost__c"),
        owner_occupied=record.get("Owner_Occupied__c") or None,
    )
P
cat > docs/crm-subsidy.json <<'P'
{
  "Base_Rate__c": 30.0,
  "Income_Bonus__c": 30.0,
  "Climate_Speed_Bonus__c": 20.0,
  "Efficiency_Bonus__c": 5.0,
  "Max_Cost__c": 30000,
  "Housing_Units__c": 1,
  "Owner_Occupied__c": false
}
P
cat > tests/test_crm.py <<'P'
import unittest

from crm.convert import to_subsidy


class SubsidyTest(unittest.TestCase):
    def test_base_rate(self):
        self.assertEqual(to_subsidy({"Base_Rate__c": 30.0}).base_rate, 30.0)
P
printf '\nThe CRM payload of a subsidy: `docs/crm-subsidy.json` (a real record, taken 2026-12-20).\n' >> README.md
save "Read subsidies from the crm"
