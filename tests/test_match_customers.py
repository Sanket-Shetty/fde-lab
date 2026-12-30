from fde_lab.match_customers import Person, clean_name, clean_phone, match

POOJA = Person.read("C017", "Pooja Patil", "9000001017", None, "Pune")
SACHIN = Person.read("C018", "Sachin Patil", "9000001017", None, "Pune")  # same family phone
RAHUL_PUNE = Person.read("C003", "Rahul Verma", "9000001003", None, "Pune")
RAHUL_DELHI = Person.read("C009", "Rahul Verma", "9000001009", None, "Delhi")
SUNITA = Person.read("C033", "Sunita Kumari", "9999999999", None, "Delhi")
EVERYONE = [POOJA, SACHIN, RAHUL_PUNE, RAHUL_DELHI, SUNITA]


def find(name, phone="", city=""):
    return match(Person.read("A-1", name, phone, "", city), EVERYONE)


def test_names_and_phones_are_cleaned():
    assert clean_name("Ms. D'SOUZA, Zoya (new)") == "dsouza zoya"
    assert clean_phone("+91 90000 01017") == clean_phone("090000-01017") == "9000001017"


def test_shared_phone_the_name_decides():
    assert find("Patil Sachin", "090000-01017", "Pune").customer_id == "C018"


def test_a_made_up_phone_is_ignored():
    assert find("Manish Agrawal", "9999999999", "Pune").customer_id is None


def test_two_people_with_one_name_go_to_a_person():
    assert find("Rahul Verma").status == "review"


def test_the_city_can_settle_it():
    result = find("Verma, Rahul", city="New Delhi")
    assert (result.customer_id, result.status) == ("C009", "auto")
