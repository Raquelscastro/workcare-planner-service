PUBLIC_COLUMNS = ["id", "clinic_id", "name", "email","role", "is_active"]
PUBLIC_SQL = ", ".join(PUBLIC_COLUMNS)
AUTH_COLUMNS = f"{PUBLIC_COLUMNS}, password_hash"


class EmployeeRepository:
    def __init__(self, conn):
        self.conn = conn    

    def get_by_email(self, email: str) -> dict | None:
        sql = f"""
                SELECT {AUTH_COLUMNS} 
                FROM employees 
                WHERE email = %s"
        """
        with self.conn.cursor() as cur:
            cur.execute(sql, (email,))
            return cur.fetchone()

    def get_by_id(self, employee_id: int) -> dict | None:
        sql = f"""
                SELECT {PUBLIC_COLUMNS} 
                FROM employees 
                WHERE id = %s"
        """
        with self.conn.cursor() as cur:
            cur.execute(sql, (employee_id,))
            return cur.fetchone()
