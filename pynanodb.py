"""
NanoDB - A lightweight CSV-based database library for Python

Usage:
    from nanodb import NanoDB
    
    # Create/open a database
    db = NanoDB("employees.csv")
    
    # Add records
    db.add({"name": "Alice", "age": "30", "city": "NYC"})
    db.add([
        {"name": "Bob", "age": "25", "city": "LA"},
        {"name": "Charlie", "age": "35", "city": "NYC"}
    ])
    
    # Query records
    results = db.get({"name": "Alice"})
    results = db.get({"city": "NYC"}, sort="age", limit=10)
    
    # Update records
    db.change({"age": "31"}, where={"name": "Alice"})
    
    # Delete records
    db.delete(where={"city": "LA"})
"""

import re
import csv
import pathlib
from typing import List, Dict, Union, Optional, Callable, Any


class NanoDB:
    """A lightweight CSV-based database with simple query capabilities."""
    
    def __init__(self, filepath: str, fields: Optional[List[str]] = None, auto_create: bool = True):
        """
        Initialize a NanoDB instance.
        
        Args:
            filepath: Path to the CSV database file
            fields: Column names (only used when creating new database)
            auto_create: If True, create the file if it doesn't exist
        """
        self.filepath = filepath
        
        # Ensure .csv extension
        if not self.filepath.endswith('.csv'):
            self.filepath += '.csv'
        
        path = pathlib.Path(self.filepath)
        
        if path.exists():
            # Load existing database
            self.fields, self.rows = self._read()
        elif auto_create and fields:
            # Create new database with provided fields
            self.fields = fields
            self.rows = []
            self._write()
        elif auto_create:
            raise ValueError("fields parameter required when creating new database")
        else:
            raise FileNotFoundError(f"Database '{self.filepath}' not found")
    
    def _read(self) -> tuple[List[str], List[Dict[str, str]]]:
        """Read the CSV file and return (fields, rows)."""
        with open(self.filepath, newline="") as f:
            reader = csv.DictReader(f)
            fields = list(reader.fieldnames) if reader.fieldnames else []
            rows = [dict(r) for r in reader]
        return fields, rows
    
    def _write(self) -> None:
        """Write current data to the CSV file."""
        with open(self.filepath, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.fields)
            writer.writeheader()
            writer.writerows(self.rows)
    
    def _reload(self) -> None:
        """Reload data from disk."""
        self.fields, self.rows = self._read()
    
    def _match_row(self, row: Dict[str, str], conditions: Dict[str, Any]) -> bool:
        """
        Check if a row matches the given conditions.
        
        Supports:
            - Exact match: {"field": "value"}
            - Not equal: {"field": ("!=", "value")}
            - Contains: {"field": ("~", "substring")}
            - Multiple conditions (AND logic)
        """
        for field, condition in conditions.items():
            if field not in row:
                return False
            
            value = row[field]
            
            # Handle different condition types
            if isinstance(condition, tuple):
                op, target = condition
                if op == "!=":
                    if value == str(target):
                        return False
                elif op == "~":
                    if str(target).lower() not in value.lower():
                        return False
                else:
                    raise ValueError(f"Unknown operator: {op}")
            else:
                # Exact match
                if value != str(condition):
                    return False
        
        return True
    
    def add(self, records: Union[Dict[str, str], List[Dict[str, str]]]) -> 'NanoDB':
        """
        Add one or more records to the database.
        
        Args:
            records: A single dict or list of dicts to add
            
        Returns:
            self (for method chaining)
        """
        if isinstance(records, dict):
            records = [records]
        
        for record in records:
            # Ensure all fields are present
            row = {field: record.get(field, "") for field in self.fields}
            self.rows.append(row)
        
        self._write()
        return self
    
    def get(self, 
            where: Optional[Dict[str, Any]] = None,
            fields: Optional[List[str]] = None,
            sort: Optional[str] = None,
            limit: Optional[int] = None,
            reverse: bool = False) -> List[Dict[str, str]]:
        """
        Query records from the database.
        
        Args:
            where: Conditions to filter by (dict of field: value pairs)
            fields: Specific fields to return (None = all fields)
            sort: Field name to sort by
            limit: Maximum number of results to return
            reverse: If True, sort in descending order
            
        Returns:
            List of matching records as dicts
        """
        results = self.rows
        
        # Filter by conditions
        if where:
            results = [r for r in results if self._match_row(r, where)]
        
        # Sort if requested
        if sort:
            if sort not in self.fields:
                raise ValueError(f"Cannot sort by unknown field '{sort}'")
            results = sorted(results, key=lambda r: r.get(sort, ""), reverse=reverse)
        
        # Limit results
        if limit:
            results = results[:limit]
        
        # Project specific fields
        if fields:
            results = [{f: r.get(f, "") for f in fields} for r in results]
        
        return results
    
    def get_one(self, where: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, str]]:
        """
        Get a single record matching the conditions.
        
        Args:
            where: Conditions to filter by
            
        Returns:
            The first matching record, or None if no match
        """
        results = self.get(where=where, limit=1)
        return results[0] if results else None
    
    def change(self, updates: Dict[str, str], where: Dict[str, Any]) -> int:
        """
        Update records matching the given conditions.
        
        Args:
            updates: Dict of field: new_value pairs
            where: Conditions to match records
            
        Returns:
            Number of records updated
        """
        count = 0
        for row in self.rows:
            if self._match_row(row, where):
                for field, value in updates.items():
                    if field in self.fields:
                        row[field] = str(value)
                count += 1
        
        if count > 0:
            self._write()
        
        return count
    
    def delete(self, where: Dict[str, Any]) -> int:
        """
        Delete records matching the given conditions.
        
        Args:
            where: Conditions to match records for deletion
            
        Returns:
            Number of records deleted
        """
        original_count = len(self.rows)
        self.rows = [r for r in self.rows if not self._match_row(r, where)]
        deleted = original_count - len(self.rows)
        
        if deleted > 0:
            self._write()
        
        return deleted
    
    def add_column(self, column_name: str, default_value: str = "") -> 'NanoDB':
        """
        Add a new column to the database.
        
        Args:
            column_name: Name of the new column
            default_value: Default value for existing rows
            
        Returns:
            self (for method chaining)
        """
        if column_name in self.fields:
            raise ValueError(f"Column '{column_name}' already exists")
        
        self.fields.append(column_name)
        for row in self.rows:
            row[column_name] = default_value
        
        self._write()
        return self
    
    def remove_column(self, column_name: str) -> 'NanoDB':
        """
        Remove a column from the database.
        
        Args:
            column_name: Name of the column to remove
            
        Returns:
            self (for method chaining)
        """
        if column_name not in self.fields:
            raise ValueError(f"Column '{column_name}' does not exist")
        
        self.fields.remove(column_name)
        for row in self.rows:
            row.pop(column_name, None)
        
        self._write()
        return self
    
    def rename_column(self, old_name: str, new_name: str) -> 'NanoDB':
        """
        Rename a column in the database.
        
        Args:
            old_name: Current column name
            new_name: New column name
            
        Returns:
            self (for method chaining)
        """
        if old_name not in self.fields:
            raise ValueError(f"Column '{old_name}' does not exist")
        if new_name in self.fields:
            raise ValueError(f"Column '{new_name}' already exists")
        
        # Update fields list
        idx = self.fields.index(old_name)
        self.fields[idx] = new_name
        
        # Update all rows
        for row in self.rows:
            if old_name in row:
                row[new_name] = row.pop(old_name)
        
        self._write()
        return self
    
    def count(self, where: Optional[Dict[str, Any]] = None) -> int:
        """
        Count records matching the given conditions.
        
        Args:
            where: Conditions to filter by (None = count all)
            
        Returns:
            Number of matching records
        """
        if where is None:
            return len(self.rows)
        return len(self.get(where=where))
    
    def aggregate(self, 
                  field: str, 
                  func: str,
                  where: Optional[Dict[str, Any]] = None) -> Optional[float]:
        """
        Perform aggregation on a field.
        
        Args:
            field: Field to aggregate
            func: Aggregation function ('sum', 'avg', 'min', 'max', 'count')
            where: Optional conditions to filter by
            
        Returns:
            Aggregated value
        """
        rows = self.get(where=where) if where else self.rows
        
        if not rows:
            return None
        
        if func == 'count':
            return len(rows)
        
        # Get values, filter out empty/non-numeric
        values = []
        for row in rows:
            val = row.get(field, "")
            if val:
                try:
                    values.append(float(val))
                except ValueError:
                    pass
        
        if not values:
            return None
        
        if func == 'sum':
            return sum(values)
        elif func == 'avg':
            return sum(values) / len(values)
        elif func == 'min':
            return min(values)
        elif func == 'max':
            return max(values)
        else:
            raise ValueError(f"Unknown aggregation function: {func}")
    
    def clear(self) -> 'NanoDB':
        """
        Remove all records from the database (keeps schema).
        
        Returns:
            self (for method chaining)
        """
        self.rows = []
        self._write()
        return self
    
    def all(self) -> List[Dict[str, str]]:
        """
        Get all records in the database.
        
        Returns:
            List of all records
        """
        return self.rows.copy()
    
    def __len__(self) -> int:
        """Return the number of records in the database."""
        return len(self.rows)
    
    def __repr__(self) -> str:
        """String representation of the database."""
        return f"NanoDB('{self.filepath}', fields={self.fields}, records={len(self.rows)})"
    
    def __iter__(self):
        """Iterate over all records."""
        return iter(self.rows)


# Utility functions for working with multiple databases

def join(left_db: NanoDB, right_db: NanoDB, 
         left_field: str, right_field: str,
         output_path: str) -> NanoDB:
    """
    Join two databases on matching fields and create a new database.
    
    Args:
        left_db: First database
        right_db: Second database
        left_field: Field name in left database
        right_field: Field name in right database
        output_path: Path for the new joined database
        
    Returns:
        New NanoDB instance with joined data
    """
    joined_rows = []
    
    for left_row in left_db.rows:
        for right_row in right_db.rows:
            if left_row.get(left_field) == right_row.get(right_field):
                # Merge rows, right side overwrites left on conflicts
                joined_rows.append({**left_row, **right_row})
    
    if not joined_rows:
        raise ValueError("Join produced no matching rows")
    
    # Extract field names from first row
    fields = list(joined_rows[0].keys())
    
    # Create new database
    new_db = NanoDB(output_path, fields=fields)
    new_db.rows = joined_rows
    new_db._write()
    
    return new_db


def copy_database(source_path: str, dest_path: str) -> NanoDB:
    """
    Copy a database to a new file.
    
    Args:
        source_path: Source database path
        dest_path: Destination database path
        
    Returns:
        New NanoDB instance pointing to the copy
    """
    import shutil
    
    source = source_path if source_path.endswith('.csv') else source_path + '.csv'
    dest = dest_path if dest_path.endswith('.csv') else dest_path + '.csv'
    
    shutil.copy(source, dest)
    return NanoDB(dest)


def list_databases(directory: str = ".") -> List[str]:
    """
    List all CSV databases in a directory.
    
    Args:
        directory: Directory to search (default: current directory)
        
    Returns:
        List of database names (without .csv extension)
    """
    path = pathlib.Path(directory)
    return [f.stem for f in path.glob("*.csv")]