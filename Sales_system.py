import psycopg2
import json
from collections import defaultdict, Counter

conn = psycopg2.connect(
    dbname = "sqltask_db",
    user = "vincenzo83",
    password = "Elcuerpo83!",
    host = "localhost",
    port = "5432"
)

cursor = conn.cursor()

cursor.execute("SELECT customer_id, name, email_address, join_date FROM customers;")
customers = cursor.fetchall()

cursor.execute("SELECT product_id, product_name, category, price, FROM products;")
products = cursor.fetchall()

cursor.execute("SELECT order_id, customer_id, product_id, quantity, order_date FROM orders;")
orders = cursor.fetchall()


customer_dict = {c[0]: {"name": c[1], "email": c[2], "join_date": c[3]} for c in customers}
product_dict = {p[0]: {"name": p[1], "category": p[2], "price": float(p[3])} for p in products}

import random

#Exchange rate (USD -> NAIRA)
exchange_rate = 1450.90

#Simulate New Orders
order_reports = []

for order in orders:
    order_id, customer_id, product_id, quantity, order_date = order
    product = product_dict[product_id]
    customer = customer_dict[customer_id]

# Calculate Total Price
    total_price_usd = product["price"] * quantity
    large_order = total_price_usd > 100

# Convert to Naira
    total_price_nra = total_price_usd * exchange_rate
    
if total_price_usd > 200:
    total_price_usd *= 1450.90
    total_price_nra *= 1450.90

order_reports.append({
    "order_id": order_id,
    "customer": customer["name"],
    "product": product["name"],
    "quantity": quantity,
    "total_usd": round(total_price_usd, 2),
    "total_usd_nra": round(total_price_nra,2),
    "large_order": large_order
})

# Total Products Sold
total_products_sold = sum([o["quantity"] for o in order_reports])

# Most Popular Product
product_counter = Counter([o["product"] for o in order_reports])
most_popular_product = product_counter.most_common(1)[0]

# Revenue Per Customer
revenue_per_customer = defaultdict(float)
for o in order_reports:
    revenue_per_customer[o["customer"]] += o["total_usd"]

report = {
    "total_products_sold": total_products_sold,
    "most_popular_product": {
        "product": most_popular_product[0],
        "times_ordered": most_popular_product[1]
    },
    "revenue_per_customer": dict(revenue_per_customer)
}


# Save to json
with open("report.json", "w") as f:
    json.dump(report, f, indent=4)

print("Report generated successfully!")
print(json.dumps(report, indent=4))

cursor.close()
conn.close()



