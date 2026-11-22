
from database import get_connection
import pandas as pd

connection = get_connection()

query = """
    SELECT
        l.neighborhood,
        COUNT(f.sale_id) AS number_of_sales,
        ROUND(AVG(f.sale_price), 2) AS average_sale_price
    FROM fact_home_sale f
    JOIN dim_location l
        ON f.location_id = l.location_id
    GROUP BY l.neighborhood
    ORDER BY average_sale_price DESC;
"""

try:
    df = pd.read_sql_query(query, connection)
    print(df.to_string(index=False))
finally:
    connection.close()
