"""
NanoDB Usage Examples
"""

from pynanodb import NanoDB, join, copy_database, list_databases

# ══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 1: Creating a new database
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 60)
print("EXAMPLE 1: Creating a new database")
print("=" * 60)

# Create a new database with specified fields
employees = NanoDB("employees.csv", fields=["name", "age", "city", "salary"])

# Add a single record
employees.add({"name": "Alice", "age": "30", "city": "NYC", "salary": "75000"})

# Add multiple records at once
employees.add([
    {"name": "Bob", "age": "25", "city": "LA", "salary": "65000"},
    {"name": "Charlie", "age": "35", "city": "NYC", "salary": "85000"},
    {"name": "Diana", "age": "28", "city": "Chicago", "salary": "70000"},
    {"name": "Eve", "age": "32", "city": "NYC", "salary": "80000"},
])

print(f"Created database with {len(employees)} employees")
print(f"Fields: {employees.fields}")
print()

# ══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 2: Querying data
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 60)
print("EXAMPLE 2: Querying data")
print("=" * 60)

# Get all records
all_employees = employees.all()
print(f"All employees ({len(all_employees)}):")
for emp in all_employees:
    print(f"  {emp}")
print()

# Get records matching exact condition
nyc_employees = employees.get({"city": "NYC"})
print(f"Employees in NYC ({len(nyc_employees)}):")
for emp in nyc_employees:
    print(f"  {emp['name']} - ${emp['salary']}")
print()

# Get a single record
alice = employees.get_one({"name": "Alice"})
print(f"Found Alice: {alice}")
print()

# Get with sorting
sorted_by_age = employees.get(sort="age")
print("Employees sorted by age:")
for emp in sorted_by_age:
    print(f"  {emp['name']}: {emp['age']} years old")
print()

# Get with limit
top_3 = employees.get(sort="salary", reverse=True, limit=3)
print("Top 3 highest salaries:")
for emp in top_3:
    print(f"  {emp['name']}: ${emp['salary']}")
print()

# Get specific fields only
names_and_cities = employees.get(fields=["name", "city"])
print("Names and cities only:")
for emp in names_and_cities:
    print(f"  {emp}")
print()

# ══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 3: Advanced filtering
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 60)
print("EXAMPLE 3: Advanced filtering")
print("=" * 60)

# Not equal operator
not_nyc = employees.get({"city": ("!=", "NYC")})
print(f"Employees NOT in NYC ({len(not_nyc)}):")
for emp in not_nyc:
    print(f"  {emp['name']} - {emp['city']}")
print()

# Contains operator (case-insensitive)
has_i_in_name = employees.get({"name": ("~", "i")})
print(f"Employees with 'i' in their name ({len(has_i_in_name)}):")
for emp in has_i_in_name:
    print(f"  {emp['name']}")
print()

# ══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 4: Updating records
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 60)
print("EXAMPLE 4: Updating records")
print("=" * 60)

# Update a specific record
updated = employees.change(
    updates={"salary": "78000"},
    where={"name": "Alice"}
)
print(f"Updated {updated} record(s)")
alice_updated = employees.get_one({"name": "Alice"})
print(f"Alice's new salary: ${alice_updated['salary']}")
print()

# Update multiple records
updated = employees.change(
    updates={"city": "New York City"},
    where={"city": "NYC"}
)
print(f"Renamed NYC to New York City for {updated} employee(s)")
print()

# ══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 5: Aggregations
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 60)
print("EXAMPLE 5: Aggregations")
print("=" * 60)

# Count all employees
total = employees.count()
print(f"Total employees: {total}")

# Count with condition
nyc_count = employees.count({"city": "New York City"})
print(f"Employees in NYC: {nyc_count}")

# Sum
total_salary = employees.aggregate("salary", "sum")
print(f"Total salary expense: ${total_salary:,.0f}")

# Average
avg_salary = employees.aggregate("salary", "avg")
print(f"Average salary: ${avg_salary:,.2f}")

# Min/Max
min_salary = employees.aggregate("salary", "min")
max_salary = employees.aggregate("salary", "max")
print(f"Salary range: ${min_salary:,.0f} - ${max_salary:,.0f}")

# Conditional aggregation
nyc_avg = employees.aggregate("salary", "avg", where={"city": "New York City"})
print(f"Average NYC salary: ${nyc_avg:,.2f}")
print()

# ══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 6: Schema modifications
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 60)
print("EXAMPLE 6: Schema modifications")
print("=" * 60)

# Add a new column
employees.add_column("department", default_value="Engineering")
print(f"Added 'department' column. Fields: {employees.fields}")

# Rename a column
employees.rename_column("department", "dept")
print(f"Renamed column. Fields: {employees.fields}")

# Remove a column
employees.remove_column("dept")
print(f"Removed column. Fields: {employees.fields}")
print()

# ══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 7: Deleting records
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 60)
print("EXAMPLE 7: Deleting records")
print("=" * 60)

# Delete records matching condition
deleted = employees.delete({"city": "LA"})
print(f"Deleted {deleted} employee(s) from LA")
print(f"Remaining employees: {len(employees)}")
print()

# ══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 8: Working with existing databases
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 60)
print("EXAMPLE 8: Opening existing databases")
print("=" * 60)

# Open an existing database (auto-loads data)
existing_db = NanoDB("employees.csv")
print(f"Loaded existing database: {existing_db}")
print()

# ══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 9: Joining databases
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 60)
print("EXAMPLE 9: Joining databases")
print("=" * 60)

# Create a departments database
departments = NanoDB("departments.csv", fields=["dept_name", "manager"])
departments.add([
    {"dept_name": "Engineering", "manager": "Alice"},
    {"dept_name": "Sales", "manager": "Charlie"},
])

# Create employee-department mapping
emp_depts = NanoDB("emp_departments.csv", fields=["name", "dept_name"])
emp_depts.add([
    {"name": "Alice", "dept_name": "Engineering"},
    {"name": "Bob", "dept_name": "Sales"},
    {"name": "Charlie", "dept_name": "Sales"},
    {"name": "Diana", "dept_name": "Engineering"},
])

# Join the databases
joined = join(
    left_db=emp_depts,
    right_db=departments,
    left_field="dept_name",
    right_field="dept_name",
    output_path="emp_with_managers.csv"
)
print(f"Created joined database: {joined}")
print("Joined data:")
for row in joined.all():
    print(f"  {row}")
print()

# ══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 10: Utility functions
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 60)
print("EXAMPLE 10: Utility functions")
print("=" * 60)

# List all databases in current directory
databases = list_databases()
print(f"Databases in current directory: {databases}")

# Copy a database
copy_database("employees.csv", "employees_backup.csv")
print("Created backup of employees database")

# Method chaining
db = (NanoDB("test.csv", fields=["id", "value"])
      .add({"id": "1", "value": "100"})
      .add({"id": "2", "value": "200"})
      .add_column("status", "active"))
print(f"Created test database with chaining: {db}")
print()

# ══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 11: Iteration
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 60)
print("EXAMPLE 11: Iteration")
print("=" * 60)

# Iterate over database
print("Iterating over employees:")
for employee in existing_db:
    print(f"  {employee['name']}: {employee['age']} years old")
print()

print("✅ All examples completed!")