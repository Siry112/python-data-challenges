customers = [
    {"id": "C1", "name": "Peter", "country": "SK"},
    {"id": "C2", "name": "Marek", "country": "CZ"},
    {"id": "C3", "name": "Anna",  "country": "SK"},
]

products = [
    {"id": "P1", "name": "Protein",   "category": "supps", "price": 29.90},
    {"id": "P2", "name": "Creatine",  "category": "supps", "price": 19.90},
    {"id": "P3", "name": "Shaker",    "category": "gear",  "price": 9.90},
    {"id": "P4", "name": "Towel",     "category": "gear",  "price": 14.90},
    {"id": "P5", "name": "Preworkout","category": "supps", "price": 34.90},
]

orders = [
    {
        "id": "O1001",
        "customer_id": "C1",
        "day": "2026-02-10",
        "status": "completed",
        "items": [{"product_id": "P1", "qty": 1}, {"product_id": "P3", "qty": 2}],
        "refund": None
    },
    {
        "id": "O1002",
        "customer_id": "C2",
        "day": "2026-02-10",
        "status": "cancelled",
        "items": [{"product_id": "P2", "qty": 1}],
        "refund": None
    },
    {
        "id": "O1003",
        "customer_id": "C9",
        "day": "2026-02-11",
        "status": "completed",
        "items": [{"product_id": "P2", "qty": 3}],
        "refund": None
    },
    {
        "id": "O1004",
        "customer_id": "C3",
        "day": "2026-02-11",
        "status": "completed",
        "items": [{"product_id": "P5", "qty": 1}, {"product_id": "P404", "qty": 1}],
        "refund": {"amount": 34.90, "reason": "damaged"}
    },
    {
        "id": "O1005",
        "customer_id": "C1",
        "day": "2026-02-12",
        "status": "refunded",
        "items": [{"product_id": "P1", "qty": 1}],
        "refund": {"amount": 29.90, "reason": "late_delivery"}
    },
    {
        "id": "O1006",
        "customer_id": None,
        "day": "2026-02-12",
        "status": "completed",
        "items": [{"product_id": "P4", "qty": 1}],
        "refund": None
    },
    {
        "id": "O1007",
        "customer_id": "C2",
        "day": "2026-02-12",
        "status": "completed",
        "items": None,
        "refund": None
    },
]

def safe_div(numerator, denominator):
    if denominator == 0:
        return 0
    return numerator / denominator

def sorted_days(value_per_day):
    days = []
    for d in value_per_day:
        days.append(d)
    days.sort()
    return days

def compare_values(prev_value, current_value, percent_base_value=None):
    delta = current_value - prev_value
    if current_value > prev_value:
        trend = "up"
    elif current_value < prev_value:
        trend = "down"
    else:
        trend = "flat"
    result = {
        "delta": delta,
        "trend": trend
    }
    if percent_base_value is not None:
        pct = round(safe_div(delta, percent_base_value) * 100, 2)
        result["percent"] = pct
    return result

def day_to_day_progress(value_per_day):
    days = sorted_days(value_per_day)
    result = {}
    if len(days) < 2:
        return result
    for i in range(1, len(days)):
        current_day = days[i]
        prev_day = days[i - 1]
        current_value = value_per_day[current_day]
        prev_value = value_per_day[prev_day]
        pct = round(safe_div(current_value - prev_value, prev_value) * 100, 2)  
        result[current_day] = pct
    return result

result = {
    "total_revenue": 0.0,

    "revenue_per_customer": {},
    "revenue_per_category": {},
    "revenue_per_day": {},

    "top_customer": {"name": None, "revenue": 0.0},

    "cancelled_percent": 0.0,

    "refund_total": 0.0,
    "refund_percent_of_completed_revenue": 0.0,

    "day_to_day_growth_percent": {},

    "unknown_customer_ids": [],
    "unknown_product_ids": [],
    "ignored_orders_missing_customer": [],
    "ignored_orders_missing_items": []
}

customer_by_id = {}
for customer in customers:
    customer_by_id[customer["id"]] = customer

product_by_id = {}
for product in products:
    product_by_id[product["id"]] = product

cancelled_orders = 0
total_orders = 0

for order in orders:
    order_id = order["id"]
    total_orders += 1

    if order["status"] == "cancelled":
        cancelled_orders += 1
        continue

    if order["refund"] is not None:
        result["refund_total"] += order["refund"]["amount"]

    if order["status"] == "refunded":
        continue
    
    customer_id = order.get("customer_id")
    if customer_id is None:
        result["ignored_orders_missing_customer"].append(order_id)
        continue

    if customer_id not in customer_by_id:
        if customer_id not in result["unknown_customer_ids"]:
            result["unknown_customer_ids"].append(customer_id)
        customer_name = "UNKNOWN_CUSTOMER"
    else:   
        customer_name = customer_by_id[customer_id]["name"]

    result["revenue_per_customer"].setdefault(customer_name, 0)

    day = order["day"]
    result["revenue_per_day"].setdefault(day, 0)

    if order["items"] is None:
        result["ignored_orders_missing_items"].append(order_id)
        continue

    for item in order["items"]: 

        product_id = item["product_id"]
        if product_id not in product_by_id:
            if product_id not in result["unknown_product_ids"]:
                result["unknown_product_ids"].append(product_id)
            continue
        product = product_by_id[product_id]
        product_name = product["name"]

        value = product["price"] * item["qty"]

        category = product["category"]
        result["revenue_per_category"].setdefault(category, 0)

        result["total_revenue"] += value
        result["revenue_per_customer"][customer_name] += value
        result["revenue_per_category"][category] += value
        result["revenue_per_day"][day] += value


result["cancelled_percent"] = round(safe_div(cancelled_orders, total_orders) * 100, 2)
result["refund_percent_of_completed_revenue"] = round(safe_div(result["refund_total"], result["total_revenue"])* 100, 2)
result["day_to_day_growth_percent"] = day_to_day_progress(result["revenue_per_day"])

result["total_revenue"] = round(result["total_revenue"], 2)
for k in result["revenue_per_customer"]:
    result["revenue_per_customer"][k] = round(result["revenue_per_customer"][k], 2)
for k in result["revenue_per_category"]:
    result["revenue_per_category"][k] = round(result["revenue_per_category"][k], 2)
for k in result["revenue_per_day"]:
    result["revenue_per_day"][k] = round(result["revenue_per_day"][k], 2)

for customer, revenue in result["revenue_per_customer"].items():
    if revenue > result["top_customer"]["revenue"]:
        result["top_customer"]["revenue"] = revenue
        result["top_customer"]["name"] = customer

print(result)