from backend.app.db import execute, get_db, rows


def test_price_consent_and_specification(allocation):
    a = allocation
    with get_db():
        execute(
            "UPDATE listings SET price=60000 WHERE id IN (SELECT listing_id FROM listing_specifications) AND category='product'"
        )
        execute(
            "UPDATE providers SET consent_status='withdrawn' WHERE display_name='Kitchen A'"
        )
    a.action("approve", 409)
    a.action("recalculate")
    assert a.data["plan"]["items"][1]["missing"] == 20
    assert a.data["plan"]["items"][0]["missing"] == 12
    assert not rows("SELECT * FROM reservations")
    assert any(x["reason"] == "price" for x in a.data["plan"]["items"][1]["excluded"])


def test_diet(order):
    from test_allocation import Allocation

    order.draft["diet"] = "different meal"
    a = Allocation(order)
    assert a.data["plan"]["items"][0]["missing"] == 20


def test_indivisible_guide_quantity(order):
    from test_allocation import Allocation

    order.draft["items"][2]["quantity"] = 2
    order.draft["budget"] = 3000000
    a = Allocation(order)
    assert a.data["plan"]["items"][2]["missing"] == 2
    a.action("approve", 409)


def test_common_serving_time(allocation):
    a = allocation

    def move(start):
        with get_db():
            execute(
                """UPDATE availability_rules SET start_min=?,end_min=?
                WHERE listing_id IN (SELECT l.id FROM publication_permissions l JOIN providers p
                    ON p.id=l.provider_id WHERE p.display_name='Kitchen B')""",
                start,
                start + 60,
            )
        a.action("recalculate")

    move(740)
    assert [x["start"] for x in a.data["plan"]["lines"] if x["position"] == 0] == [
        740,
        740,
    ]
    move(850)
    assert a.data["plan"]["items"][0]["missing"] == 8
    a.action("approve", 409)
