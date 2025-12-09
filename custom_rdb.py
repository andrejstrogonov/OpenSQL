import re
import json
import os
import uuid
from datetime import datetime

class CustomRDB:
    def __init__(self, db_path):
        self.db_path = db_path
        self.current_db = None
    
    def create_database(self, db_name):
        self.current_db = os.path.join(self.db_path, db_name)
        os.makedirs(self.current_db, exist_ok=True)
        return self.current_db
    
    def use_database(self, db_name):
        self.current_db = os.path.join(self.db_path, db_name)
    
    def create_table(self, sql):
        match = re.match(r'CREATE TABLE (\w+)\s*\((.*)\)', sql, re.IGNORECASE | re.DOTALL)
        table_name = match.group(1)
        columns_str = match.group(2)
        
        columns = []
        indexes = []
        
        for part in re.split(r',(?![^()]*\))', columns_str):
            part = part.strip()
            if part.upper().startswith('INDEX'):
                idx_match = re.match(r'INDEX (\w+)\s*\((\w+)\)', part, re.IGNORECASE)
                if idx_match:
                    indexes.append({'name': idx_match.group(1), 'column': idx_match.group(2)})
            else:
                col_match = re.match(r'(\w+)\s+([A-Z0-9()]+)', part, re.IGNORECASE)
                if col_match:
                    columns.append({'name': col_match.group(1), 'type': col_match.group(2), 'constraints': part})
        
        table_file = os.path.join(self.current_db, f"{table_name}.json")
        with open(table_file, 'w') as f:
            json.dump({'columns': columns, 'indexes': indexes, 'rows': []}, f)
    
    def uuidv7(self):
        timestamp = int(datetime.now().timestamp() * 1000)
        return str(uuid.UUID(bytes=timestamp.to_bytes(6, 'big') + uuid.uuid4().bytes[6:]))
    
    def insert(self, table_name, values):
        table_file = os.path.join(self.current_db, f"{table_name}.json")
        with open(table_file, 'r') as f:
            table = json.load(f)
        
        row = {}
        for i, col in enumerate(table['columns']):
            if i < len(values):
                row[col['name']] = values[i]
            elif 'DEFAULT' in col['constraints']:
                row[col['name']] = self.uuidv7() if 'UUID' in col['constraints'] else None
        
        table['rows'].append(row)
        with open(table_file, 'w') as f:
            json.dump(table, f)
    
    def select(self, table_name, columns='*', where=None, alias=None):
        table_file = os.path.join(self.current_db, f"{table_name}.json")
        with open(table_file, 'r') as f:
            table = json.load(f)
        
        rows = table['rows']
        if where:
            rows = [r for r in rows if self._eval_where(r, where)]
        
        if columns == '*':
            return rows
        
        result = []
        for row in rows:
            new_row = {}
            for col in columns:
                if isinstance(col, tuple):
                    new_row[col[1]] = row.get(col[0])
                else:
                    new_row[col] = row.get(col)
            result.append(new_row)
        return result
    
    def left_join(self, table1, table2, on_col1, on_col2, select_cols='*'):
        t1_file = os.path.join(self.current_db, f"{table1}.json")
        t2_file = os.path.join(self.current_db, f"{table2}.json")
        
        with open(t1_file, 'r') as f:
            t1_data = json.load(f)
        with open(t2_file, 'r') as f:
            t2_data = json.load(f)
        
        result = []
        for row1 in t1_data['rows']:
            matched = False
            for row2 in t2_data['rows']:
                if row1.get(on_col1) == row2.get(on_col2):
                    result.append({**row1, **row2})
                    matched = True
            if not matched:
                result.append({**row1})
        return result
    
    def right_join(self, table1, table2, on_col1, on_col2):
        t1_file = os.path.join(self.current_db, f"{table1}.json")
        t2_file = os.path.join(self.current_db, f"{table2}.json")
        
        with open(t1_file, 'r') as f:
            t1_data = json.load(f)
        with open(t2_file, 'r') as f:
            t2_data = json.load(f)
        
        result = []
        for row2 in t2_data['rows']:
            matched = False
            for row1 in t1_data['rows']:
                if row1.get(on_col1) == row2.get(on_col2):
                    result.append({**row1, **row2})
                    matched = True
            if not matched:
                result.append({**row2})
        return result
    
    def _eval_where(self, row, condition):
        return True

# Example usage
if __name__ == "__main__":
    db = CustomRDB("./data")
    db.create_database("demo_db")
    db.use_database("demo_db")
    
    db.create_table("CREATE TABLE users (id BINARY(16) PRIMARY KEY DEFAULT (UUID_TO_BIN(UUID())), name VARCHAR(100))")
    db.create_table("CREATE TABLE orders (id BINARY(16) PRIMARY KEY, user_id BINARY(16), amount DECIMAL(10,2), INDEX idx_user_id (user_id))")
    
    db.insert("users", [db.uuidv7(), "Alice"])
    db.insert("users", [db.uuidv7(), "Bob"])
    
    print("SELECT:", db.select("users"))
    print("LEFT JOIN:", db.left_join("users", "orders", "id", "user_id"))
