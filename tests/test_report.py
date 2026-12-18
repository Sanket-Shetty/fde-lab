from fde_lab.report import top_city


def test_top_city_picks_highest_revenue():
    assert top_city({"Pune": 15374.49, "Delhi": 19296.2, "Mumbai": 11660.72}) == "Delhi"
