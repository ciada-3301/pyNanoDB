# NanoDB 🗄️

A lightweight, zero-dependency CSV-based database library for Python. Perfect for small projects, prototyping, or when you need a simple embedded database without the overhead of a full database system.

## Features ✨

- **Simple API**: Intuitive methods for CRUD operations
- **Zero Dependencies**: Pure Python, no external packages required (except standard library)
- **Lightweight**: CSV-backed storage, human-readable and portable
- **Flexible Queries**: Support for filtering, sorting, limiting, and field projection
- **Aggregations**: Built-in count, sum, avg, min, max functions
- **Schema Management**: Add, remove, and rename columns on the fly
- **Joins**: Combine multiple databases
- **Method Chaining**: Fluent API for cleaner code

## Installation 📦

### Option 1: Copy the file
Simply copy `nanodb.py` into your project directory and import it:

```python
from nanodb import NanoDB
```

### Option 2: Install as a package
```bash
pip install -e .
```

## Quick Start 🚀

```python
from nanodb import NanoDB

# Create a new database
db = NanoDB("users.csv", fields=["name", "age", "city"])

# Add records
db.add({"name": "Alice", "age": "30", "city": "NYC"})
db.add([
    {"name": "Bob", "age": "25", "city": "LA"},
    {"name": "Charlie", "age": "35", "city": "NYC"}
])

# Query records
nyc_users = db.get({"city": "NYC"})
# [{'name': 'Alice', 'age': '30', 'city': 'NYC'}, 
#  {'name': 'Charlie', 'age': '35', 'city': 'NYC'}]

# Update records
db.change({"age": "31"}, where={"name": "Alice"})

# Delete records
db.delete({"city": "LA"})

# Count and aggregate
total_users = db.count()
avg_age = db.aggregate("age", "avg")
```

## API Reference 📖

### Creating/Opening Databases

#### `NanoDB(filepath, fields=None, auto_create=True)`

Create or open a database.

**Parameters:**
- `filepath` (str): Path to the CSV file (`.csv` extension auto-added)
- `fields` (List[str], optional): Column names (required for new databases)
- `auto_create` (bool): Create file if it doesn't exist (default: True)

**Examples:**
```python
# Create new database
db = NanoDB("products.csv", fields=["id", "name", "price"])

# Open existing database
db = NanoDB("products.csv")

# Open without auto-create
db = NanoDB("products.csv", auto_create=False)  # Raises error if not found
```

### Adding Data

#### `add(records)`

Add one or more records.

**Parameters:**
- `records` (dict or List[dict]): Record(s) to add

**Returns:** self (for chaining)

**Examples:**
```python
# Single record
db.add({"name": "Widget", "price": "19.99"})

# Multiple records
db.add([
    {"name": "Gadget", "price": "29.99"},
    {"name": "Doohickey", "price": "9.99"}
])

# Method chaining
db.add({"name": "Thing"}).add({"name": "Stuff"})
```

### Querying Data

#### `get(where=None, fields=None, sort=None, limit=None, reverse=False)`

Query records with optional filtering, sorting, and projection.

**Parameters:**
- `where` (dict, optional): Filtering conditions
- `fields` (List[str], optional): Specific fields to return
- `sort` (str, optional): Field to sort by
- `limit` (int, optional): Maximum results
- `reverse` (bool): Reverse sort order

**Returns:** List[dict] - Matching records

**Examples:**
```python
# Get all records
all_records = db.get()

# Filter by exact match
active_users = db.get({"status": "active"})

# Multiple conditions (AND logic)
results = db.get({"city": "NYC", "age": "30"})

# Not equal
not_nyc = db.get({"city": ("!=", "NYC")})

# Contains (case-insensitive)
has_smith = db.get({"name": ("~", "smith")})

# Get specific fields only
names = db.get(fields=["name"])

# Sort results
by_age = db.get(sort="age")
by_age_desc = db.get(sort="age", reverse=True)

# Limit results
top_10 = db.get(limit=10)

# Combine everything
results = db.get(
    where={"city": "NYC"},
    fields=["name", "age"],
    sort="age",
    limit=5
)
```

#### `get_one(where=None)`

Get a single record.

**Parameters:**
- `where` (dict, optional): Filtering conditions

**Returns:** dict or None

**Examples:**
```python
user = db.get_one({"id": "123"})
if user:
    print(f"Found: {user['name']}")
```

#### `all()`

Get all records.

**Returns:** List[dict]

```python
all_records = db.all()
```

### Updating Data

#### `change(updates, where)`

Update records matching conditions.

**Parameters:**
- `updates` (dict): Field-value pairs to update
- `where` (dict): Conditions to match records

**Returns:** int - Number of updated records

**Examples:**
```python
# Update single field
updated = db.change({"status": "inactive"}, where={"id": "123"})

# Update multiple fields
db.change(
    updates={"status": "premium", "tier": "gold"},
    where={"email": ("~", "@vip.com")}
)
```

### Deleting Data

#### `delete(where)`

Delete records matching conditions.

**Parameters:**
- `where` (dict): Conditions to match records

**Returns:** int - Number of deleted records

**Examples:**
```python
# Delete specific record
deleted = db.delete({"id": "123"})

# Delete with condition
db.delete({"status": "inactive"})
```

#### `clear()`

Remove all records (keeps schema).

**Returns:** self

```python
db.clear()
```

### Schema Management

#### `add_column(column_name, default_value="")`

Add a new column.

**Parameters:**
- `column_name` (str): Name of the new column
- `default_value` (str): Default value for existing rows

**Returns:** self

```python
db.add_column("email", default_value="")
```

#### `remove_column(column_name)`

Remove a column.

**Parameters:**
- `column_name` (str): Column to remove

**Returns:** self

```python
db.remove_column("deprecated_field")
```

#### `rename_column(old_name, new_name)`

Rename a column.

**Parameters:**
- `old_name` (str): Current column name
- `new_name` (str): New column name

**Returns:** self

```python
db.rename_column("username", "user_name")
```

### Aggregations

#### `count(where=None)`

Count records.

**Parameters:**
- `where` (dict, optional): Conditions to filter

**Returns:** int

```python
total = db.count()
active = db.count({"status": "active"})
```

#### `aggregate(field, func, where=None)`

Perform aggregation on a field.

**Parameters:**
- `field` (str): Field to aggregate
- `func` (str): Function - 'sum', 'avg', 'min', 'max', 'count'
- `where` (dict, optional): Conditions to filter

**Returns:** float or None

**Examples:**
```python
total_sales = db.aggregate("price", "sum")
avg_price = db.aggregate("price", "avg")
min_price = db.aggregate("price", "min")
max_price = db.aggregate("price", "max")

# With conditions
avg_nyc_price = db.aggregate("price", "avg", where={"city": "NYC"})
```

### Utility Functions

#### `join(left_db, right_db, left_field, right_field, output_path)`

Join two databases.

**Parameters:**
- `left_db` (NanoDB): First database
- `right_db` (NanoDB): Second database
- `left_field` (str): Join field in left database
- `right_field` (str): Join field in right database
- `output_path` (str): Path for new database

**Returns:** NanoDB - New joined database

```python
from nanodb import join

users = NanoDB("users.csv")
orders = NanoDB("orders.csv")

user_orders = join(
    left_db=users,
    right_db=orders,
    left_field="user_id",
    right_field="user_id",
    output_path="user_orders.csv"
)
```

#### `copy_database(source_path, dest_path)`

Copy a database.

**Parameters:**
- `source_path` (str): Source database
- `dest_path` (str): Destination database

**Returns:** NanoDB - New database instance

```python
from nanodb import copy_database

backup = copy_database("users.csv", "users_backup.csv")
```

#### `list_databases(directory=".")`

List all CSV databases in a directory.

**Parameters:**
- `directory` (str): Directory path (default: current)

**Returns:** List[str] - Database names

```python
from nanodb import list_databases

dbs = list_databases()  # ['users', 'products', 'orders']
```

### Special Methods

#### `__len__()`

Get record count.

```python
count = len(db)
```

#### `__iter__()`

Iterate over records.

```python
for record in db:
    print(record)
```

#### `__repr__()`

String representation.

```python
print(db)  # NanoDB('users.csv', fields=['name', 'age'], records=42)
```

## Query Operators 🔍

| Operator | Syntax | Description |
|----------|--------|-------------|
| Exact match | `{"field": "value"}` | Field equals value |
| Not equal | `{"field": ("!=", "value")}` | Field does not equal value |
| Contains | `{"field": ("~", "substring")}` | Case-insensitive substring match |

**Examples:**
```python
# Exact match
db.get({"status": "active"})

# Not equal
db.get({"status": ("!=", "deleted")})

# Contains
db.get({"email": ("~", "gmail.com")})

# Multiple conditions (AND)
db.get({"city": "NYC", "status": "active"})
```

## Best Practices 💡

1. **Field Types**: All values are stored as strings. Handle type conversion in your application:
   ```python
   results = db.get({"age": "30"})  # Not {"age": 30}
   age = int(results[0]["age"])     # Convert when reading
   ```

2. **Method Chaining**: Use for cleaner code:
   ```python
   db = (NanoDB("temp.csv", fields=["id", "value"])
         .add({"id": "1", "value": "100"})
         .add_column("status", "active")
         .change({"status": "inactive"}, where={"id": "1"}))
   ```

3. **Backups**: Always backup before bulk operations:
   ```python
   from nanodb import copy_database
   copy_database("important.csv", "important_backup.csv")
   # Now safe to modify
   ```

4. **Performance**: For large datasets (>10,000 rows), consider a real database. NanoDB is optimized for simplicity, not performance.

## Limitations ⚠️

- All data stored as strings
- No transaction support
- No indexes (linear search)
- No concurrent write protection
- Limited to available memory

## Use Cases 💼

NanoDB is perfect for:
- Prototyping and MVPs
- Configuration management
- Small data storage (contacts, bookmarks, etc.)
- Testing and development
- Educational projects
- Scripts and automation
- Embedded applications

## License 📄

MIT License - Feel free to use in your projects!

## Contributing 🤝

Contributions welcome! Feel free to submit issues and pull requests.

---

Built with ❤️ by Arkadyuti
