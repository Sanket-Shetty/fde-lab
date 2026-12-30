from fde_lab.quality import check_contract, check_stores, compare

NORMAL = [30, 31, 29, 33, 3]  # one strange day: the median ignores it


def test_a_normal_day_passes():
    assert compare("orders", 32, NORMAL, warn=0.4, error=0.8).status == "PASS"


def test_paise_instead_of_rupees_fails():
    assert compare("avg_amount", 77_000, [770, 760, 790], warn=0.4, error=0.8).status == "FAIL"


def test_zero_always_fails_even_without_history():
    assert compare("orders", 0, [], warn=0.4, error=0.8).status == "FAIL"


def test_first_day_ever_only_warns():
    assert compare("orders", 30, [], warn=0.4, error=0.8).status == "WARN"


def test_missing_store_is_named():
    result = check_stores({"FC-01", "FC-03"}, {"FC-01"})
    assert (result.status, result.detail) == ("FAIL", "no orders from FC-03")


def test_contract_finds_a_changed_type_and_a_new_column():
    promised = {"amount": {"type": "numeric", "required": False}}
    actual = {"amount": ("text", False), "coupon_code": ("text", False)}
    assert [r.status for r in check_contract(promised, actual)] == ["FAIL", "WARN"]
