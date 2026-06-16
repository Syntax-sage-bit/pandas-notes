import pandas as pd

data = {
    'Name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve'],
    'Age': [25, 30, 35, 40, 45],
    'salary': [50000, 60000, 70000, 80000, 90000],
    'performance score': [3, 4, 5, 2, 1]
}
df = pd.DataFrame(data)
print(df)

#adding a new column to the dataframe
df['bonus'] = df['salary'] * 0.1 # adding a new column 'bonus' which is 10% of the salary
print(df)

# using insert method to add a new column at a specific position
df.insert(0, "employee id", [101, 102, 103, 104, 105]) # adding a new column 'employee id' at the first position
print(df)