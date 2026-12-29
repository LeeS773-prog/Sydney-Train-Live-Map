import unittest

from app_js import NODE, fleets


def untimetabled(run, train=""):
    return {"run": run, "tripId": f"NonTimetabled.{run}", "group": "Other", "train": train}


@unittest.skipUnless(NODE, "needs Node.js")
class FreightFilterTests(unittest.TestCase):
    def check(self, expected, *vehicles):
        self.assertEqual(fleets(vehicles), [expected] * len(vehicles))

    def test_freight_type_wins_over_the_passenger_group(self):
        self.check("freight", *(
            {"run": "1151", "group": group, "line": line, "train": train}
            for group, line in (("Sydney Trains", "T1"), ("Intercity", "BMT"), ("Regional", "REG"), ("Other", ""))
            for train in ("Freight", "Fast freight")))

    def test_freight_run_numbers(self):
        self.check("freight", *map(untimetabled, ("5BW7", "5MB4", "9227", "T233", "MC54", "LS06")))
        self.check("freight", untimetabled("9227", "Other"))

    def test_other_run_numbers_are_not_freight(self):
        # Stabled sets, signal places and an interstate passenger train.
        for run in ("*735", "284K", "STBL", "U001", "P452", "4CAR", "2SA8"):
            self.assertNotEqual(fleets([untimetabled(run)]), ["freight"], run)

    def test_known_type_wins_over_a_freight_run_number(self):
        self.check("other", untimetabled("1234", "Track machine"), untimetabled("T233", "Light locomotive"),
                   untimetabled("9227", "Track inspection"), untimetabled("1234", "Waratah"))

    def test_timetabled_run_number_alone_is_not_freight(self):
        self.check("unknown", {"run": "1234", "tripId": "1234.2034.100.8.A.8.1", "group": "Other", "train": "Waratah"})

    def test_passengers_and_coaches_keep_their_group(self):
        self.check("working", {"run": "851E", "group": "Sydney Trains", "line": "T1", "train": "Waratah"})
        self.check("intercity", {"run": "W631", "group": "Intercity", "train": "Mariyung"})
        self.check("other", {"run": "9227", "routeId": "4T.C.1", "train": "Freight"})


if __name__ == "__main__":
    unittest.main()
