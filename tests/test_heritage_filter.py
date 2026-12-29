import unittest

from app_js import NODE, fleets


@unittest.skipUnless(NODE, "needs Node.js")
class HeritageFilterTests(unittest.TestCase):
    def check(self, expected, *vehicles):
        self.assertEqual(fleets(vehicles), [expected] * len(vehicles))

    def test_run_number_finds_heritage_trains(self):
        self.check("heritage", *(
            {"run": run, "group": group, "train": "Heritage"}
            for run in ("9S41", "9S46", "6L61", "5L21") for group in ("Intercity", "Other")))
        # Two timetabled heritage trips carry the light locomotive letter.
        self.check("heritage", {"run": "5L22", "group": "Intercity", "train": "Light locomotive"})

    def test_heritage_type_counts_without_a_matching_run_number(self):
        self.check("heritage",
                   {"run": "", "group": "Intercity", "train": "Heritage"},
                   {"group": "Sydney Trains", "line": "T1", "train": "Heritage"},
                   {"run": "WL54", "group": "Other", "train": "Heritage"})

    def test_indian_pacific_is_not_heritage(self):
        # The timetable gives it the same set letter as heritage trains.
        for vehicle in ({"run": "2AS8", "train": "Heritage"}, {"run": "4SA8", "train": "Heritage"}):
            self.assertNotEqual(fleets([vehicle]), ["heritage"])

    def test_ordinary_services_keep_their_group(self):
        self.check("working", {"run": "851E", "group": "Sydney Trains", "train": "Waratah"},
                   {"run": "91-L", "group": "Sydney Trains", "train": "Tangara"})
        self.check("intercity", {"run": "W631", "group": "Intercity", "train": "Mariyung"})
        self.check("regional", {"run": "ST23", "group": "Regional", "train": "XPT"})

    def test_coaches_are_never_heritage(self):
        self.check("other", {"run": "9S41", "routeId": "4T.C.1", "train": "Heritage"})


if __name__ == "__main__":
    unittest.main()
