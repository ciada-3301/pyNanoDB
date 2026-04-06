from pynanodb import NanoDB as nanodb

products = nanodb("products.csv")

# Retrieve all products

name = products.get(fields=["name"])
price = products.get(fields=["price"])

name_price_list = [[i["name"], j["price"]] for i,j in zip(name, price)]
print(name_price_list)