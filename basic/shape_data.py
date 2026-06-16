# 1- how big is your dataset
# 2- what are the names of columns
# shape - returns a tuple representing the dimensions of the dataframe
# columns - returns the column names of the dataframe
import pandas as pd

data = {
    'Name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve', 'Frank', 'Grace', 'Heidi', 'Ivan', 'Judy'],
    'Age': [25, 30, 35, 40, 45, 50, 55, 60, 65, 70],
    'salary': [50000, 60000, 70000, 80000, 90000, 100000, 110000, 120000, 130000, 140000],
    'performance score': [3, 4, 5, 2, 1, 5, 4, 3, 2, 1]
}

df = pd.DataFrame(data)
print(f"shape of the dataframe: {df.shape}") # returns a tuple representing the dimensions of the dataframe
print(f"column names of the dataframe: {df.columns}") # returns the column names of the dataframe
    